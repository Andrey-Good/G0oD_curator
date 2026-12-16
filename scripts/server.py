#!/usr/bin/env python3
"""Lightweight local web server for Good Study Curator Dashboard.

- Serves dashboard/index.html on http://127.0.0.1:8787 (or --host 0.0.0.0 for LAN/Tailscale).
- Persists watched-lecture, completed-task, plan-item, and read-audit toggles directly to
  memory/state.json and rebuilds dashboard/index.html automatically.
- Use --demo to preview using memory/state.example.json without creating private state.json.
- Safely serves allowlisted local lecture report.html / frames / transcript.md files over HTTP.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import build_dashboard

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "memory" / "state.json"
EXAMPLE_STATE_PATH = ROOT / "memory" / "state.example.json"
DASHBOARD_HTML = ROOT / "dashboard" / "index.html"
DRAFTS_DIR = (ROOT / "drafts").resolve()
DRAFT_EXTS = {".md", ".txt", ".html", ".json", ".py", ".ipynb", ".pdf", ".docx", ".csv"}
DRAFT_TEXT_EXTS = {".md", ".txt", ".json", ".py", ".csv"}
STATE_LOCK = threading.Lock()
DEMO_MODE = False
DEMO_STATE: dict | None = None


def active_state_path() -> Path:
    if DEMO_MODE or not STATE_PATH.exists():
        return EXAMPLE_STATE_PATH
    return STATE_PATH


def load_state() -> dict:
    global DEMO_STATE
    if DEMO_MODE or not STATE_PATH.exists():
        if DEMO_STATE is None:
            DEMO_STATE = json.loads(EXAMPLE_STATE_PATH.read_text(encoding="utf-8"))
        return DEMO_STATE
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    global DEMO_STATE
    if DEMO_MODE or not STATE_PATH.exists():
        DEMO_STATE = state
        return
    tmp = STATE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(STATE_PATH)
    try:
        build_dashboard.build(STATE_PATH, strict=False)
    except Exception:
        pass


def resolve_draft_file(rel_path: str) -> tuple[Path | None, int]:
    raw = unquote(rel_path).lstrip("/")
    if not raw or ".." in Path(raw).parts or any(p.startswith(".") for p in Path(raw).parts):
        return None, HTTPStatus.FORBIDDEN
    DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    candidate = (DRAFTS_DIR / raw).resolve()
    try:
        candidate.relative_to(DRAFTS_DIR)
    except ValueError:
        return None, HTTPStatus.FORBIDDEN
    if candidate.suffix.lower() not in DRAFT_EXTS:
        return None, HTTPStatus.FORBIDDEN
    if not candidate.exists() or not candidate.is_file():
        return None, HTTPStatus.NOT_FOUND
    return candidate, HTTPStatus.OK


def render_draft_viewer(target: Path, text: str) -> bytes:
    safe_name = html_lib.escape(target.name)
    safe_text = html_lib.escape(text)
    js_text = json.dumps(text, ensure_ascii=False).replace("</", "<\\/")
    page = (
        "<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{safe_name}</title>"
        "<style>"
        "body{background:#121210;color:#ece9e1;font:14px/1.65 ui-monospace,Consolas,monospace;max-width:920px;margin:28px auto;padding:0 20px}"
        ".bar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-bottom:14px;border-bottom:1px solid #2b2a26;margin-bottom:18px;flex-wrap:wrap}"
        "a{color:#98b4d0;text-decoration:none}a:hover{text-decoration:underline}"
        "button{background:#23221e;color:#ece9e1;border:1px solid #3c3a34;border-radius:8px;padding:7px 14px;font:600 13px system-ui,sans-serif;cursor:pointer}"
        "button:hover{background:#2d2c26}pre{white-space:pre-wrap;word-wrap:break-word;margin:0}"
        "</style></head><body>"
        f"<div class='bar'><div><a href='/'>← Назад в дашборд</a> · <strong>{safe_name}</strong></div>"
        "<button id='copyBtn' type='button'>Копировать текст</button></div>"
        f"<pre>{safe_text}</pre>"
        f"<script>const RAW={js_text};const b=document.getElementById('copyBtn');"
        "b.onclick=async()=>{try{await navigator.clipboard.writeText(RAW);b.textContent='Скопировано ✓';setTimeout(()=>b.textContent='Копировать текст',1800);}catch{b.textContent='Выделите вручную';}};</script>"
        "</body></html>"
    )
    return page.encode("utf-8")


def resolve_lecture_link(lecture_id: str, idx: int) -> Path | None:
    state = load_state()
    for lec in state.get("lectures", []):
        if lec.get("id") == lecture_id:
            links = lec.get("links", [])
            if 0 <= idx < len(links):
                p = links[idx].get("path")
                if p:
                    target = Path(p).resolve()
                    if target.exists() and target.is_file():
                        return target
    return None


def resolve_allowlisted_local_path(raw_path: str) -> Path | None:
    if not raw_path or DEMO_MODE or not STATE_PATH.exists():
        return None
    try:
        req = Path(raw_path).resolve()
    except OSError:
        return None
    state = load_state()
    allowed: set[Path] = set()
    for day in state.get("daily_plan", []):
        for it in day.get("items", []):
            if it.get("local_path"):
                try:
                    allowed.add(Path(it["local_path"]).resolve())
                except OSError:
                    pass
            for lk in it.get("links", []) or []:
                if isinstance(lk, dict) and lk.get("path"):
                    try:
                        allowed.add(Path(lk["path"]).resolve())
                    except OSError:
                        pass
    for t in state.get("tasks", []):
        if t.get("local_path"):
            try:
                allowed.add(Path(t["local_path"]).resolve())
            except OSError:
                pass
    for s in state.get("subjects", []):
        if s.get("local_path"):
            try:
                allowed.add(Path(s["local_path"]).resolve())
            except OSError:
                pass
    if req in allowed and req.exists():
        return req
    return None


def open_in_file_manager(target: Path) -> None:
    if sys.platform.startswith("win"):
        os.startfile(str(target))  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(target)])
    else:
        subprocess.Popen(["xdg-open", str(target)])


def resolve_session_asset(lecture_id: str, idx: int, rel_path: str) -> Path | None:
    base_file = resolve_lecture_link(lecture_id, idx)
    if not base_file:
        return None
    session_dir = base_file.parent.resolve()
    candidate = (session_dir / unquote(rel_path).lstrip("/")).resolve()
    try:
        candidate.relative_to(session_dir)
    except ValueError:
        return None
    return candidate if candidate.exists() and candidate.is_file() else None


class CuratorHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        pass

    def send_json(self, obj: dict, status: int = 200) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def send_bytes(self, data: bytes, ctype: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            if not DASHBOARD_HTML.exists():
                build_dashboard.build(active_state_path(), strict=False)
            self.send_bytes(DASHBOARD_HTML.read_bytes(), "text/html; charset=utf-8")
            return

        if path == "/api/state":
            with STATE_LOCK:
                self.send_json(load_state())
            return

        if path == "/api/health":
            self.send_json({"ok": True, "demo": DEMO_MODE or not STATE_PATH.exists()})
            return

        if path.startswith("/draft/"):
            target, status = resolve_draft_file(path[len("/draft/"):])
            if not target:
                self.send_error(status, "Draft not found" if status == HTTPStatus.NOT_FOUND else "Forbidden")
                return
            if target.suffix.lower() in DRAFT_TEXT_EXTS:
                text = target.read_text(encoding="utf-8", errors="replace")
                self.send_bytes(render_draft_viewer(target, text), "text/html; charset=utf-8")
                return
            ctype, _ = mimetypes.guess_type(str(target))
            self.send_bytes(target.read_bytes(), ctype or "application/octet-stream")
            return

        if path.startswith("/artifact/"):
            parts = path.split("/", 4)
            if len(parts) < 4:
                self.send_error(HTTPStatus.BAD_REQUEST)
                return
            lec_id = unquote(parts[2])
            try:
                idx = int(parts[3])
            except ValueError:
                self.send_error(HTTPStatus.BAD_REQUEST)
                return

            if len(parts) == 4 or not parts[4]:
                target = resolve_lecture_link(lec_id, idx)
                if not target:
                    self.send_error(HTTPStatus.NOT_FOUND, "Artifact not found")
                    return
                if target.suffix.lower() in (".md", ".txt", ".jsonl"):
                    text = target.read_text(encoding="utf-8", errors="replace")
                    page = (
                        "<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
                        f"<title>{html_lib.escape(target.name)}</title>"
                        "<style>body{background:#121210;color:#ece9e1;font:14px/1.6 ui-monospace,Consolas,monospace;"
                        "max-width:980px;margin:28px auto;padding:0 20px;white-space:pre-wrap;word-wrap:break-word}"
                        "a{color:#98b4d0}</style></head><body>"
                        f"<p><a href='/'>← Назад в дашборд</a> · <strong>{html_lib.escape(target.name)}</strong></p><hr>"
                        f"{html_lib.escape(text)}</body></html>"
                    )
                    self.send_bytes(page.encode("utf-8"), "text/html; charset=utf-8")
                    return
                if target.suffix.lower() == ".html":
                    raw_html = target.read_text(encoding="utf-8", errors="replace")
                    base_tag = f'<base href="/artifact/{lec_id}/{idx}/">'
                    if "<head>" in raw_html.lower():
                        raw_html = re.sub(r"(?i)<head>", f"<head>{base_tag}", raw_html, count=1)
                    else:
                        raw_html = base_tag + raw_html
                    self.send_bytes(raw_html.encode("utf-8"), "text/html; charset=utf-8")
                    return
                ctype, _ = mimetypes.guess_type(str(target))
                self.send_bytes(target.read_bytes(), ctype or "application/octet-stream")
                return
            else:
                asset = resolve_session_asset(lec_id, idx, parts[4])
                if not asset:
                    self.send_error(HTTPStatus.NOT_FOUND)
                    return
                ctype, _ = mimetypes.guess_type(str(asset))
                self.send_bytes(asset.read_bytes(), ctype or "application/octet-stream")
                return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

        if parsed.path == "/api/open-local":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                self.send_json({"ok": False, "error": "localhost only"}, status=403)
                return
            target = resolve_allowlisted_local_path(str(body.get("path") or ""))
            if not target:
                self.send_json({"ok": False, "error": "path not allowlisted or missing"}, status=404)
                return
            try:
                open_in_file_manager(target)
            except OSError as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=500)
                return
            self.send_json({"ok": True, "opened": str(target)})
            return

        with STATE_LOCK:
            state = load_state()
            changed = False

            if parsed.path == "/api/toggle-lecture":
                lid = body.get("id")
                for lec in state.get("lectures", []):
                    if lec.get("id") == lid:
                        lec["watched"] = bool(body.get("watched", not lec.get("watched", False)))
                        changed = True
                        break

            elif parsed.path == "/api/toggle-task":
                tid = body.get("id")
                for t in state.get("tasks", []):
                    if t.get("id") == tid:
                        t["done"] = bool(body.get("done", not t.get("done", False)))
                        changed = True
                        break

            elif parsed.path == "/api/toggle-plan-item":
                pid = body.get("id")
                for day in state.get("daily_plan", []):
                    for item in day.get("items", []):
                        if item.get("id") == pid:
                            item["done"] = bool(body.get("done", not item.get("done", False)))
                            changed = True
                            break
                    if changed:
                        break

            elif parsed.path == "/api/toggle-audit":
                aid = body.get("id")
                for a in state.get("audits", []):
                    if a.get("id") == aid:
                        a["read"] = bool(body.get("read", not a.get("read", False)))
                        changed = True
                        break

            else:
                self.send_json({"ok": False, "error": "unknown endpoint"}, status=404)
                return

            if changed:
                save_state(state)

        self.send_json({"ok": True, "changed": changed})


def main() -> int:
    global DEMO_MODE
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--demo", action="store_true", help="Serve demo data from memory/state.example.json")
    args = parser.parse_args()
    DEMO_MODE = args.demo

    src = active_state_path()
    build_dashboard.build(src, strict=False)
    mode_tag = " [DEMO]" if (DEMO_MODE or not STATE_PATH.exists()) else ""
    srv = ThreadingHTTPServer((args.host, args.port), CuratorHandler)
    print(f"Good Study Curator Dashboard{mode_tag} running at http://{args.host}:{args.port}/", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
