#!/usr/bin/env python3
"""Bridge for ingesting lecture recordings/reports from Good Auto Meets into memory/state.json.

Companion plugin: https://github.com/Andrey-Good/G0oD_auto_meets
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

import build_dashboard

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "memory" / "state.json"


def local_now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def add_lecture(
    lecture_id: str,
    subject_id: str,
    date_str: str,
    title: str,
    summary: str,
    quality: str = "good",
    duration_min: int = 0,
    report_path: str = "",
    transcript_path: str = "",
    extra_urls: list[tuple[str, str]] | None = None,
    add_audit: bool = True,
) -> None:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    lectures = state.setdefault("lectures", [])
    existing = next((l for l in lectures if l.get("id") == lecture_id), None)

    links = []
    for label, url in extra_urls or []:
        links.append({"label": label, "url": url, "kind": "external"})
    if report_path:
        links.append({"label": "HTML-отчёт лекции", "path": report_path, "kind": "local"})
    if transcript_path:
        links.append({"label": "Транскрипт", "path": transcript_path, "kind": "local"})

    watchlist = set(state.get("meta", {}).get("lecture_watchlist_subjects") or [])
    watch_relevant = subject_id in watchlist

    entry = {
        "id": lecture_id,
        "subject_id": subject_id,
        "date": date_str,
        "title": title,
        "source": "local_recording",
        "quality": quality,
        "duration_min": duration_min,
        "summary": summary,
        "links": links,
        "watch_relevant": existing.get("watch_relevant", watch_relevant) if existing else watch_relevant,
        "watched": existing.get("watched", False) if existing else False,
    }

    if existing:
        existing.update(entry)
    else:
        lectures.insert(0, entry)

    now_iso = local_now_iso()
    state.setdefault("meta", {})["updated_at"] = now_iso

    if add_audit and not existing:
        audit_id = f"audit-lec-{lecture_id}"
        audits = state.setdefault("audits", [])
        if not any(a.get("id") == audit_id for a in audits):
            audit_links = [{"label": lbl, "url": url} for lbl, url in (extra_urls or [])]
            audits.insert(
                0,
                {
                    "id": audit_id,
                    "date": date_str,
                    "slot": f"Рапорт вассала · {now_iso[11:16]}",
                    "severity": "info",
                    "title": f"Записана лекция ({date_str}): {title}",
                    "items": [{"text": summary, "links": audit_links}],
                    "action_url": "",
                    "created_at": now_iso,
                    "read": False,
                },
            )

    tmp = STATE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(STATE_PATH)
    build_dashboard.build(STATE_PATH)
    print(f"Ingested lecture '{lecture_id}' (watch_relevant={entry['watch_relevant']}) and rebuilt dashboard.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--quality", default="good")
    parser.add_argument("--duration", type=int, default=0)
    parser.add_argument("--report", default="")
    parser.add_argument("--transcript", default="")
    parser.add_argument("--link", action="append", default=[], help="Label=URL (repeatable)")
    parser.add_argument("--no-audit", action="store_true")
    args = parser.parse_args()

    extra: list[tuple[str, str]] = []
    for item in args.link:
        if "=" in item:
            lbl, url = item.split("=", 1)
            extra.append((lbl.strip(), url.strip()))

    add_lecture(
        lecture_id=args.id,
        subject_id=args.subject,
        date_str=args.date,
        title=args.title,
        summary=args.summary,
        quality=args.quality,
        duration_min=args.duration,
        report_path=args.report,
        transcript_path=args.transcript,
        extra_urls=extra,
        add_audit=not args.no_audit,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
