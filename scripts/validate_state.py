#!/usr/bin/env python3
"""Deterministic state & calendar invariant validator for Study Curator.

Runs as a build/sync gate before overwriting dashboard/index.html or pushing to Google Calendar.
NOTE: This script checks structural/schedule invariants only — it NEVER replaces live LLM verification
of chats, emails, cloud drives, or web portals.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STATE = ROOT / "memory" / "state.json"
EXAMPLE_STATE = ROOT / "memory" / "state.example.json"

HABIT_KINDS = {"piano", "practice", "habit"}
NON_CARRYOVER_KINDS = HABIT_KINDS | {"rest"}
FILLER_AUDIT_RE = re.compile(r"остальн\w+\s+\d+\s+чат\w*[:\s—-]*тихо|в остальных каналах без срочных", re.I)


def parse_iso(val: str) -> dt.datetime | None:
    if not val or not isinstance(val, str):
        return None
    s = val.strip()
    try:
        if len(s) == 10 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return dt.datetime.fromisoformat(s + "T23:59:00+00:00")
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def parse_date_only(val: str) -> dt.date | None:
    if not val or not isinstance(val, str):
        return None
    try:
        return dt.date.fromisoformat(val[:10])
    except ValueError:
        return None


def parse_hm(hm: str) -> int | None:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", hm.strip())
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2))


def validate(state: dict, now: dt.datetime | None = None, is_demo: bool = False) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []

    def err(code: str, path: str, msg: str) -> None:
        errors.append({"code": code, "path": path, "msg": msg})

    def warn(code: str, path: str, msg: str) -> None:
        warnings.append({"code": code, "path": path, "msg": msg})

    meta = state.get("meta") or {}
    if now is None:
        if is_demo and meta.get("updated_at"):
            now = parse_iso(meta["updated_at"]) or dt.datetime.now().astimezone()
        else:
            now = dt.datetime.now().astimezone()
    if now.tzinfo is None:
        now = now.astimezone()
    today = now.date()
    today_iso = today.isoformat()

    subjects = state.get("subjects") or []
    subj_map = {s["id"]: s for s in subjects if isinstance(s, dict) and s.get("id")}
    closed_subjs = {sid for sid, s in subj_map.items() if s.get("closed") is True}

    tasks = state.get("tasks") or []
    task_map: dict[str, dict] = {}
    for idx, t in enumerate(tasks):
        tid = t.get("id", f"tasks[{idx}]")
        if tid in task_map:
            err("E02_DUP_ID", f"tasks[{idx}]", f"Duplicate task id: {tid}")
        task_map[tid] = t
        if "due" in t:
            err("E01_LEGACY_DUE", f"tasks.{tid}", "Legacy 'due' key present; use ISO 'deadline' instead.")
        if t.get("deadline") and parse_iso(t["deadline"]) is None:
            err("E01_BAD_ISO", f"tasks.{tid}.deadline", f"Invalid ISO deadline: {t.get('deadline')}")
        sid = t.get("subject_id")
        if sid and sid not in subj_map:
            err("E02_UNKNOWN_SUBJECT", f"tasks.{tid}", f"Unknown subject_id: {sid}")
        if not t.get("done") and int(t.get("rollover_count") or 0) >= 2:
            if not t.get("frozen") and not t.get("micro_step"):
                err("E10_ROLLOVER_BREAKER", f"tasks.{tid}", "rollover_count >= 2 requires micro_step or frozen=true.")

    for t in tasks:
        tid = t.get("id", "")
        b_list = t.get("blocked_by") or []
        if not isinstance(b_list, list):
            err("E02_BROKEN_REF", f"tasks.{tid}.blocked_by", "blocked_by must be a list.")
            continue
        t_dl = parse_iso(t.get("deadline", ""))
        for up_id in b_list:
            if up_id not in task_map:
                err("E02_BROKEN_REF", f"tasks.{tid}.blocked_by", f"Unknown blocked_by task: {up_id}")
                continue
            up = task_map[up_id]
            if not t.get("done") and not up.get("done"):
                up_dl = parse_iso(up.get("deadline", ""))
                if up_dl and t_dl and up_dl > t_dl:
                    err("E07_BLOCKED_BY_INVERSION", f"tasks.{tid}", f"Upstream {up_id} deadline ({up.get('deadline')}) is after {tid} ({t.get('deadline')}).")

    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> None:
        if node in visited:
            return
        if node in visiting:
            err("E07_BLOCKED_BY_CYCLE", f"tasks.{node}", f"Cycle detected in blocked_by involving {node}.")
            return
        visiting.add(node)
        for nxt in (task_map.get(node, {}).get("blocked_by") or []):
            if nxt in task_map:
                dfs(nxt)
        visiting.remove(node)
        visited.add(node)

    for tid in task_map:
        dfs(tid)

    sched_by_date: dict[str, list[tuple[dt.datetime, dt.datetime, dict]]] = {}
    seen_sync_keys: set[str] = set()
    for idx, ev in enumerate(state.get("schedule") or []):
        sk = ev.get("sync_key", f"schedule[{idx}]")
        if sk in seen_sync_keys:
            err("E02_DUP_SYNC_KEY", f"schedule[{idx}]", f"Duplicate sync_key: {sk}")
        seen_sync_keys.add(sk)
        st = parse_iso(ev.get("start", ""))
        en = parse_iso(ev.get("end", ""))
        if not st or not en:
            err("E01_BAD_ISO", f"schedule.{sk}", "Invalid or missing start/end ISO timestamp.")
            continue
        if st >= en:
            err("E05_START_GE_END", f"schedule.{sk}", f"start >= end ({ev.get('start')} >= {ev.get('end')}).")
        sid = ev.get("subject_id", "")
        if sid and sid not in subj_map:
            err("E02_UNKNOWN_SUBJECT", f"schedule.{sk}", f"Unknown subject_id: {sid}")
        ev_date = ev.get("date") or st.date().isoformat()
        if ev_date >= today_iso and sid in closed_subjs and ev.get("sync_to_gcal") is not False:
            err("E08_CLOSED_SUBJECT_SYNC", f"schedule.{sk}", f"Future synced schedule event for closed subject '{sid}'.")
        sched_by_date.setdefault(ev_date, []).append((st, en, ev))

    for idx, dl in enumerate(state.get("calendar_deadlines") or []):
        sk = dl.get("sync_key", f"calendar_deadlines[{idx}]")
        if sk in seen_sync_keys:
            err("E02_DUP_SYNC_KEY", f"calendar_deadlines[{idx}]", f"Duplicate sync_key: {sk}")
        seen_sync_keys.add(sk)
        if dl.get("all_day") and not dl.get("allow_multiday"):
            d1 = parse_date_only(dl.get("start", ""))
            d2 = parse_date_only(dl.get("end", ""))
            if d1 and d2 and (d2 - d1).days > 1:
                err("E08_MULTIDAY_WALLPAPER", f"calendar_deadlines.{sk}", f"Multi-day all_day banner ({d1}..{d2}) without allow_multiday=true.")

    lunch_start_m, lunch_end_m = None, None
    lw = str(meta.get("lunch_window") or "").replace("–", "-")
    if "-" in lw:
        parts = lw.split("-", 1)
        lunch_start_m = parse_hm(parts[0])
        lunch_end_m = parse_hm(parts[1])

    seen_plan_ids: set[str] = set()
    plan_dates: set[str] = set()
    planned_minutes_by_subj: dict[str, int] = {}
    planned_minutes_by_task: dict[str, int] = {}
    rest_dates: set[str] = set()

    for day in state.get("daily_plan") or []:
        d_str = day.get("date", "")
        d_obj = parse_date_only(d_str)
        if not d_obj:
            err("E01_BAD_ISO", "daily_plan", f"Invalid day date: {d_str}")
            continue
        plan_dates.add(d_str)
        is_rest = bool(day.get("rest_day"))
        if is_rest:
            rest_dates.add(d_str)

        day_intervals: list[tuple[dt.datetime, dt.datetime, dict]] = []
        habit_by_subj: dict[str, list[tuple[dt.datetime, dt.datetime, str]]] = {}

        lunch_occupied_by_sched = False
        if lunch_start_m is not None and lunch_end_m is not None:
            for sst, sen, sev in sched_by_date.get(d_str, []):
                if sev.get("sync_to_gcal") is False:
                    continue
                sm = sst.hour * 60 + sst.minute
                em = sen.hour * 60 + sen.minute
                if sm < lunch_end_m and em > lunch_start_m:
                    lunch_occupied_by_sched = True

        for it in day.get("items") or []:
            pid = it.get("id", "unknown")
            if pid in seen_plan_ids:
                err("E02_DUP_ID", f"daily_plan.{d_str}.{pid}", f"Duplicate plan item id: {pid}")
            seen_plan_ids.add(pid)

            skind = it.get("slot_kind") or "deep"
            sid = it.get("subject_id") or ""
            if sid and skind != "rest" and sid not in subj_map:
                err("E02_UNKNOWN_SUBJECT", f"daily_plan.{d_str}.{pid}", f"Unknown subject_id: {sid}")
            ltid = it.get("linked_task_id")
            if ltid and ltid not in task_map:
                err("E02_BROKEN_REF", f"daily_plan.{d_str}.{pid}", f"Unknown linked_task_id: {ltid}")

            if is_rest and skind != "rest":
                err("E04_REST_DAY_IMPURITY", f"daily_plan.{d_str}.{pid}", f"Non-rest slot_kind='{skind}' inside rest_day=true.")
            if d_str < today_iso and not it.get("done") and not it.get("skipped") and not it.get("rolled_over") and skind not in NON_CARRYOVER_KINDS:
                err("E03_PAST_GHOST_SLOT", f"daily_plan.{d_str}.{pid}", f"Unclosed past plan item '{it.get('title', pid)}' (mark done, skipped, or rolled_over).")
            if d_str >= today_iso and sid in closed_subjs and skind != "rest" and not it.get("done"):
                err("E08_CLOSED_SUBJECT_PLAN", f"daily_plan.{d_str}.{pid}", f"Future plan item for closed subject '{sid}'.")
            if int(it.get("rollover_count") or 0) >= 2 and not it.get("done") and not it.get("frozen") and not it.get("micro_step"):
                mins = int(it.get("minutes") or 999)
                if mins > 20:
                    err("E10_ROLLOVER_BREAKER", f"daily_plan.{d_str}.{pid}", f"rollover_count >= 2 requires <=20m micro-step or frozen=true (got {mins}m).")

            st = parse_iso(it.get("start", ""))
            en = parse_iso(it.get("end", ""))
            if not st or not en:
                err("E01_BAD_ISO", f"daily_plan.{d_str}.{pid}", "Invalid or missing start/end ISO timestamp.")
                continue
            if st >= en:
                err("E05_START_GE_END", f"daily_plan.{d_str}.{pid}", f"start >= end ({it.get('start')} >= {it.get('end')}).")
                continue

            if not it.get("skipped") and not it.get("rolled_over"):
                day_intervals.append((st, en, it))
                if skind in HABIT_KINDS:
                    habit_by_subj.setdefault(sid or skind, []).append((st, en, pid))
                if d_str >= today_iso and not it.get("done"):
                    dur = int(it.get("minutes") or round((en - st).total_seconds() / 60))
                    if sid:
                        planned_minutes_by_subj[sid] = planned_minutes_by_subj.get(sid, 0) + dur
                    if ltid:
                        planned_minutes_by_task[ltid] = planned_minutes_by_task.get(ltid, 0) + dur

                if d_str >= today_iso and not is_rest and not lunch_occupied_by_sched and not it.get("allow_lunch_shift"):
                    if lunch_start_m is not None and lunch_end_m is not None:
                        im1 = st.hour * 60 + st.minute
                        im2 = en.hour * 60 + en.minute
                        if im1 < lunch_end_m and im2 > lunch_start_m:
                            err("E05_LUNCH_CLASH", f"daily_plan.{d_str}.{pid}", f"Slot {it.get('start')[11:16]}-{it.get('end')[11:16]} overlaps lunch_window {lw}.")

        if d_str >= today_iso:
            day_intervals.sort(key=lambda x: x[0])
            for i in range(1, len(day_intervals)):
                prev_st, prev_en, prev_it = day_intervals[i - 1]
                cur_st, cur_en, cur_it = day_intervals[i]
                if cur_st < prev_en:
                    err("E05_TIME_OVERLAP", f"daily_plan.{d_str}", f"Overlap between {prev_it.get('id')} and {cur_it.get('id')}.")

            for sst, sen, sev in sched_by_date.get(d_str, []):
                if sev.get("sync_to_gcal") is False:
                    continue
                is_exempt = bool(re.search(r"освобождён|optional|exempt|не идти|пропустить", (sev.get("title", "") + " " + sev.get("notes", "")), re.I))
                if is_exempt:
                    continue
                for pst, pen, pit in day_intervals:
                    if pst < sen and pen > sst and not pit.get("allow_overlap"):
                        err("E05_SCHEDULE_OVERLAP", f"daily_plan.{d_str}.{pit.get('id')}", f"Slot overlaps fixed class '{sev.get('title')}'.")

            for hkey, hlist in habit_by_subj.items():
                hlist.sort(key=lambda x: x[0])
                for i in range(1, len(hlist)):
                    gap_min = (hlist[i][0] - hlist[i - 1][1]).total_seconds() / 60.0
                    if gap_min < 120:
                        err("E06_PRACTICE_GAP_LT_120M", f"daily_plan.{d_str}.{hlist[i][2]}", f"Gap between '{hkey}' sessions is {int(gap_min)}m (< 120m).")

    if not is_demo:
        missing_7d = [(today + dt.timedelta(days=i)).isoformat() for i in range(7) if (today + dt.timedelta(days=i)).isoformat() not in plan_dates]
        if missing_7d:
            err("E09_HORIZON_LT_7D", "daily_plan", f"daily_plan missing upcoming dates within 7d: {', '.join(missing_7d)}")
        missing_14d = [(today + dt.timedelta(days=i)).isoformat() for i in range(14) if (today + dt.timedelta(days=i)).isoformat() not in plan_dates]
        if missing_14d and not missing_7d:
            warn("W05_HORIZON_LT_14D", "daily_plan", f"daily_plan covers <14d (missing: {', '.join(missing_14d[:4])}...)")

    for t in tasks:
        if t.get("done") or t.get("can_curator_draft") or t.get("no_slot_needed"):
            continue
        dl = parse_iso(t.get("deadline", ""))
        if not dl:
            continue
        hrs = (dl - now).total_seconds() / 3600.0
        est = int(t.get("estimated_min") or 0)
        if 0 < hrs <= 48 and est > 0:
            tid = t.get("id", "")
            avail = planned_minutes_by_task.get(tid) or planned_minutes_by_subj.get(t.get("subject_id", ""), 0)
            if avail < est:
                warn("W01_48H_BUDGET_DEFICIT", f"tasks.{tid}", f"Deadline in {hrs:.1f}h: estimated {est}m but only {avail}m planned.")

    if not is_demo:
        for k, v in meta.items():
            if not re.fullmatch(r"last_.+_sync", k) or not isinstance(v, str):
                continue
            ts = parse_iso(v)
            if not ts:
                continue
            age_h = (now - ts).total_seconds() / 3600.0
            limit_h = 24.0 if any(x in k for x in ("telegram", "gmail")) else 72.0
            if age_h > limit_h:
                warn("W02_STALE_WATERMARK", f"meta.{k}", f"{k} is {age_h:.1f}h old (> {int(limit_h)}h).")

    audits_per_date: dict[str, int] = {}
    for a in state.get("audits") or []:
        ad = a.get("date", "")
        aid = a.get("id", "audit")
        if ad:
            audits_per_date[ad] = audits_per_date.get(ad, 0) + 1
        items = a.get("items") or []
        if ad >= today_iso and len(items) > 4:
            warn("W03_AUDIT_TOO_LONG", f"audits.{aid}", f"Audit has {len(items)} items (recommended <= 4).")
        for it in items:
            if FILLER_AUDIT_RE.search(it.get("text", "")):
                warn("W03_AUDIT_FILLER", f"audits.{aid}", "Filler 'quiet chats' phrase found in audit item.")
        if ad in rest_dates and not a.get("read") and a.get("severity") != "critical":
            warn("W03_REST_DAY_AUDIT", f"audits.{aid}", f"Unread non-critical audit on rest_day {ad}.")
    for ad, cnt in audits_per_date.items():
        if ad >= today_iso and cnt > 2:
            warn("W03_AUDIT_COUNT", f"audits.{ad}", f"{cnt} audit cards on {ad} (> 2/day budget).")

    imminent_subjs = set()
    for t in tasks:
        if t.get("done"):
            continue
        dl = parse_iso(t.get("deadline", ""))
        if dl and 0 < (dl - now).total_seconds() <= 7 * 86400:
            imminent_subjs.add(t.get("subject_id", ""))
    for sid in imminent_subjs:
        s = subj_map.get(sid)
        if s and (s.get("unknowns") or []):
            warn("W04_PENDING_UNKNOWNS", f"subjects.{sid}.unknowns", f"{len(s['unknowns'])} unresolved unknowns with deadline < 7d.")

    return {
        "ok": len(errors) == 0,
        "advisory_note": "Валидатор проверяет только структурные инварианты state.json — он не заменяет живой аудит чатов, почты и порталов.",
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Study Curator state.json invariants.")
    parser.add_argument("--state", default="", help="Path to state.json (defaults to memory/state.json or state.example.json)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any ERROR is found")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    parser.add_argument("--now", default="", help="Override reference ISO timestamp")
    args = parser.parse_args()

    path = Path(args.state) if args.state else (DEFAULT_STATE if DEFAULT_STATE.exists() else EXAMPLE_STATE)
    is_demo = path.name.endswith(".example.json")
    state = json.loads(path.read_text(encoding="utf-8"))
    ref_now = parse_iso(args.now) if args.now else None
    res = validate(state, now=ref_now, is_demo=is_demo)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"validate_state ({path.name}): ok={res['ok']} errors={len(res['errors'])} warnings={len(res['warnings'])}")
        for e in res["errors"]:
            print(f"  [ERROR] {e['code']} ({e['path']}): {e['msg']}")
        for w in res["warnings"]:
            print(f"  [WARN]  {w['code']} ({w['path']}): {w['msg']}")

    return 1 if (args.strict and not res["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
