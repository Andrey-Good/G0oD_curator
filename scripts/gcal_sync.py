#!/usr/bin/env python3
"""Idempotent 1-to-1 sync of schedule, deadlines & daily_plan from memory/state.json to Google Calendar.

- Creates, updates, AND auto-deletes ONLY curator-owned events tracked in memory/calendar_sync_map.json.
- Never modifies or deletes user's external personal events.
- Always uses --send-updates none (zero external emails/guests).
- Reads target calendar ID from `meta.calendar_id` in state.json (or `--cal` CLI override).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "memory" / "state.json"
MAP_PATH = ROOT / "memory" / "calendar_sync_map.json"


def sanitize_win_arg(text: str, is_cmd: bool) -> str:
    text = text.replace("\r\n", " ").replace("\n", " | ")
    if is_cmd:
        text = text.replace("%", "%%").replace('"', "'")
        if any(ch in text for ch in "&|<>") and " " not in text:
            text = text + " "
    return text


def find_gcalendar() -> tuple[str, bool]:
    for cand in ("gcalendar", "gcalendar.exe", "gcalendar.cmd"):
        found = shutil.which(cand)
        if found:
            return found, found.lower().endswith((".cmd", ".bat"))
    raise FileNotFoundError("gcalendar CLI not found on PATH (install the Antigravity gcalendar plugin)")


def compute_hash(payload: dict) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def parse_create_output(stdout: str) -> tuple[str, str]:
    event_id = ""
    link = ""
    for line in stdout.splitlines():
        s = line.strip()
        m_id = re.search(r"(?:^ID:\s*|event\s+id:\s*)([A-Za-z0-9_-]+)", s, re.I)
        if m_id and not event_id:
            event_id = m_id.group(1)
        m_link = re.search(r"Link:\s*(https?://\S+)", s, re.I)
        if m_link:
            link = m_link.group(1)
    if not event_id:
        try:
            obj = json.loads(stdout)
            if isinstance(obj, dict):
                event_id = obj.get("id", "")
                link = obj.get("htmlLink", link)
        except Exception:
            pass
    return event_id, link


def build_desired_events(state: dict) -> list[dict]:
    cal_tag = str((state.get("meta") or {}).get("calendar_tag") or "GoodCurator")
    items: list[dict] = []
    for ev in state.get("schedule") or []:
        if ev.get("sync_to_gcal") is False:
            continue
        kind = ev.get("kind", "in_person")
        is_exempt = bool(re.search(r"освобождён|optional|exempt", (ev.get("title", "") + " " + ev.get("notes", "")), re.I))
        if ev.get("color"):
            color = str(ev["color"])
        elif is_exempt:
            color = "8"  # graphite — optional/exempt
        elif kind == "personal":
            color = "3"  # grape — personal lesson/tutor
        elif kind == "online":
            color = "7"  # peacock — online class
        else:
            color = "9"  # blueberry — in-person class
        desc_parts = []
        if ev.get("notes"):
            desc_parts.append(ev["notes"])
        if ev.get("location") and ev["location"].startswith("http"):
            desc_parts.append(f"Ссылка: {ev['location']}")
        desc_parts.append(f"[{cal_tag} sync_key={ev['sync_key']}]")
        items.append(
            {
                "sync_key": ev["sync_key"],
                "summary": ev["title"],
                "start": ev["start"],
                "end": ev["end"],
                "all_day": False,
                "location": ev.get("location", ""),
                "description": " | ".join(desc_parts),
                "color": color,
            }
        )

    for dl in state.get("calendar_deadlines") or []:
        desc = dl.get("description", "")
        desc = (desc + f" | [{cal_tag} sync_key={dl['sync_key']}]").strip(" |")
        items.append(
            {
                "sync_key": dl["sync_key"],
                "summary": dl["title"],
                "start": dl["start"],
                "end": dl["end"],
                "all_day": bool(dl.get("all_day", False)),
                "location": "",
                "description": desc,
                "color": str(dl.get("color", "11")),
            }
        )

    slot_colors = {
        "deep": "1",      # Lavender — Deep Work
        "english": "3",   # Grape — Language / Tutor
        "piano": "4",     # Flamingo — Serious motor-cognitive hobby/practice
        "practice": "4",
        "habit": "4",
        "admin": "2",     # Sage — Light routine/admin
        "proctor": "2",
        "rest": "5",      # Banana — Intentional rest-day restoration (reading, games, film)
    }
    subj_map = {s["id"]: s.get("short_title", s["id"]) for s in (state.get("subjects") or [])}
    for day in state.get("daily_plan") or []:
        for it in day.get("items") or []:
            if not it.get("start") or not it.get("end") or it.get("sync_to_gcal") is False:
                continue
            sk = f"plan:{it['id']}"
            prefix = "✓ " if it.get("done") else ""
            slot_kind = it.get("slot_kind", "deep")
            color = str(it.get("color") or slot_colors.get(slot_kind, "1"))
            subj_name = "Отдых" if slot_kind == "rest" else subj_map.get(it.get("subject_id", ""), "")
            desc_parts = []
            if subj_name:
                desc_parts.append(f"Трек: {subj_name}")
            if it.get("step_badge"):
                desc_parts.append(f"Этап: {it['step_badge']}")
            if it.get("notes"):
                desc_parts.append(it["notes"])
            if it.get("url"):
                desc_parts.append(f"Ссылка: {it['url']}")
            desc_parts.append(f"[{cal_tag} sync_key={sk}]")
            items.append(
                {
                    "sync_key": sk,
                    "summary": f"{prefix}{it['title']}",
                    "start": it["start"],
                    "end": it["end"],
                    "all_day": False,
                    "location": it.get("location") or it.get("url", ""),
                    "description": " | ".join(desc_parts),
                    "color": color,
                }
            )
    return items


def run_gcal(exe: str, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [exe, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=45,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--cal", default="", help="Google Calendar ID (defaults to meta.calendar_id or primary)")
    parser.add_argument("--no-validate", action="store_true", help="Skip strict validate_state gate")
    args = parser.parse_args()

    if not STATE_PATH.exists():
        print(f"Missing {STATE_PATH}. Complete onboarding first.", file=sys.stderr)
        return 1

    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    if not args.no_validate:
        import validate_state
        vres = validate_state.validate(state, is_demo=False)
        for w in vres["warnings"]:
            print(f"[VALIDATE WARN] {w['code']} ({w['path']}): {w['msg']}", file=sys.stderr)
        if not vres["ok"]:
            for e in vres["errors"]:
                print(f"[VALIDATE ERROR] {e['code']} ({e['path']}): {e['msg']}", file=sys.stderr)
            print("Aborting gcal_sync due to validate_state errors (pass --no-validate to override).", file=sys.stderr)
            return 1
    cal_id = args.cal or state.get("meta", {}).get("calendar_id") or "primary"

    sync_map: dict[str, dict] = {}
    if MAP_PATH.exists():
        sync_map = json.loads(MAP_PATH.read_text(encoding="utf-8"))

    exe, is_cmd = find_gcalendar()
    desired = build_desired_events(state)
    desired_keys = {item["sync_key"] for item in desired}
    created, updated, deleted, skipped, failed = 0, 0, 0, 0, 0

    for stale_key in list(sync_map.keys()):
        if stale_key in desired_keys:
            continue
        ev_info = sync_map.get(stale_key) or {}
        ev_id = ev_info.get("event_id", "")
        if not ev_id:
            if not args.dry_run:
                sync_map.pop(stale_key, None)
            continue
        if args.dry_run:
            print(f"[DRY DELETE] {stale_key} -> {ev_id} ({ev_info.get('summary', '')})")
            deleted += 1
            continue
        proc = run_gcal(exe, ["mutate", "delete", ev_id, "--cal", cal_id, "--send-updates", "none"])
        if proc.returncode == 0 or "410" in (proc.stderr or "") or "not found" in (proc.stderr or "").lower():
            sync_map.pop(stale_key, None)
            deleted += 1
            print(f"[DELETED] {stale_key} -> {ev_id}")
        else:
            failed += 1
            print(f"[FAIL DELETE] {stale_key}: {proc.stderr or proc.stdout}", file=sys.stderr)

    for item in desired:
        key = item["sync_key"]
        h = compute_hash(item)
        existing = sync_map.get(key)
        if existing and existing.get("hash") == h:
            skipped += 1
            continue

        if existing and existing.get("event_id") and not item["all_day"] and not existing.get("all_day", False):
            cmd = [
                "mutate", "update", existing["event_id"],
                "--cal", cal_id,
                "--summary", sanitize_win_arg(item["summary"], is_cmd),
                "--start", item["start"],
                "--end", item["end"],
                "--description", sanitize_win_arg(item["description"], is_cmd),
                "--color", item["color"],
                "--send-updates", "none",
            ]
            if item["location"]:
                cmd += ["--location", sanitize_win_arg(item["location"], is_cmd)]
            if args.dry_run:
                print(f"[DRY UPDATE] {key}: {item['summary']}")
                updated += 1
                continue
            proc = run_gcal(exe, cmd)
            if proc.returncode == 0:
                existing["hash"] = h
                existing["summary"] = item["summary"]
                existing["all_day"] = False
                updated += 1
                print(f"[UPDATED] {key} -> {existing['event_id']}")
            else:
                failed += 1
                print(f"[FAIL UPDATE] {key}: {proc.stderr or proc.stdout}", file=sys.stderr)
            continue

        # Delete previous event before recreating all_day / changed-type events (prevents orphan duplicates)
        if existing and existing.get("event_id"):
            old_id = existing["event_id"]
            if args.dry_run:
                print(f"[DRY RECREATE-DELETE] {key} -> {old_id}")
            else:
                dproc = run_gcal(exe, ["mutate", "delete", old_id, "--cal", cal_id, "--send-updates", "none"])
                if dproc.returncode == 0 or "410" in (dproc.stderr or "") or "not found" in (dproc.stderr or "").lower():
                    print(f"[RECREATE-DELETED] {key} -> {old_id}")
                else:
                    print(f"[WARN RECREATE-DELETE] {key}: {dproc.stderr or dproc.stdout}", file=sys.stderr)

        cmd = [
            "mutate", "create",
            "--cal", cal_id,
            "--summary", sanitize_win_arg(item["summary"], is_cmd),
            "--start", item["start"],
            "--end", item["end"],
            "--description", sanitize_win_arg(item["description"], is_cmd),
            "--color", item["color"],
            "--send-updates", "none",
            "--json",
        ]
        if item["all_day"]:
            cmd.append("--all-day")
        if item["location"]:
            cmd += ["--location", sanitize_win_arg(item["location"], is_cmd)]
        if args.dry_run:
            print(f"[DRY CREATE] {key}: {item['summary']} ({item['start']}..{item['end']})")
            created += 1
            continue
        proc = run_gcal(exe, cmd)
        if proc.returncode == 0:
            ev_id, link = parse_create_output(proc.stdout)
            sync_map[key] = {
                "event_id": ev_id,
                "link": link,
                "hash": h,
                "summary": item["summary"],
                "start": item["start"],
                "all_day": item["all_day"],
            }
            created += 1
            print(f"[CREATED] {key} -> id={ev_id} link={link}")
        else:
            failed += 1
            print(f"[FAIL CREATE] {key}: {proc.stderr or proc.stdout}", file=sys.stderr)

    if not args.dry_run:
        MAP_PATH.write_text(json.dumps(sync_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Summary: created={created}, updated={updated}, deleted={deleted}, skipped={skipped}, failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
