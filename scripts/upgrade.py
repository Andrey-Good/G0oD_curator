#!/usr/bin/env python3
"""Safe, non-destructive upgrader for GoodCurator (and private instances layered on it).

Guarantees:
- Never overwrites private user data: memory/state.json, memory/user_profile.md, memory/sources.md,
  memory/calendar_sync_map.json, memory/changelog.md, secrets/, drafts/, or custom user scripts.
- Creates a timestamped backup of memory/ (and scripts/ in --from-upstream mode) before touching anything.
- Runs idempotent additive schema migration on memory/state.json (never deletes user fields or toggles).
- Verifies integrity via scripts/validate_state.py --strict and rebuilds dashboard/index.html.

Usage:
  python scripts/upgrade.py                         # Inside a git clone of GoodCurator (git pull --ff-only)
  python scripts/upgrade.py --from-upstream <dir>   # Sync universal core scripts into a separate private instance
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = ROOT / "memory"
STATE_PATH = MEMORY_DIR / "state.json"
SCRIPTS_DIR = ROOT / "scripts"

CORE_SCRIPTS = [
    "build_dashboard.py",
    "server.py",
    "validate_state.py",
    "gcal_sync.py",
    "sync_vassal_bridge.py",
    "upgrade.py",
]


def backup_paths(include_scripts: bool = False) -> Path:
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = MEMORY_DIR / "_backups" / ts
    dst.mkdir(parents=True, exist_ok=True)
    for fname in ("state.json", "user_profile.md", "sources.md", "calendar_sync_map.json"):
        src = MEMORY_DIR / fname
        if src.exists():
            shutil.copy2(src, dst / fname)
    if include_scripts and SCRIPTS_DIR.exists():
        s_dst = dst / "scripts"
        s_dst.mkdir(exist_ok=True)
        for sname in CORE_SCRIPTS:
            src = SCRIPTS_DIR / sname
            if src.exists():
                shutil.copy2(src, s_dst / sname)
    return dst


def migrate_state_schema(state_path: Path) -> list[str]:
    """Idempotent additive migration: ensures new optional top-level keys exist without altering user data."""
    if not state_path.exists():
        return []
    state = json.loads(state_path.read_text(encoding="utf-8"))
    changes: list[str] = []
    defaults: list[tuple[str, object]] = [
        ("audits", []),
        ("sunday_buffer", []),
        ("velocity_calibration", {}),
        ("calendar_deadlines", []),
    ]
    for key, val in defaults:
        if key not in state:
            state[key] = val
            changes.append(f"added state.{key}")
    meta = state.setdefault("meta", {})
    if "lecture_watchlist_subjects" not in meta:
        meta["lecture_watchlist_subjects"] = []
        changes.append("added meta.lecture_watchlist_subjects")
    if changes:
        tmp = state_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(state_path)
    return changes


def run_cmd(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description="Safe non-destructive upgrade for GoodCurator.")
    ap.add_argument("--from-upstream", default="", help="Path to local GoodCurator upstream clone to sync core scripts from")
    ap.add_argument("--dry-run", action="store_true", help="Show planned actions without modifying files")
    args = ap.parse_args()

    if args.from_upstream:
        upstream = Path(args.from_upstream).resolve()
        up_scripts = upstream / "scripts"
        if not up_scripts.exists():
            print(f"ERROR: upstream scripts dir not found: {up_scripts}", file=sys.stderr)
            return 2
        if upstream == ROOT.resolve():
            print("ERROR: --from-upstream points to the same directory.", file=sys.stderr)
            return 2

        changed_files = []
        for sname in CORE_SCRIPTS:
            src = up_scripts / sname
            dst = SCRIPTS_DIR / sname
            if not src.exists():
                continue
            if not dst.exists() or src.read_bytes() != dst.read_bytes():
                changed_files.append(sname)

        if args.dry_run:
            print(f"[DRY-RUN] Would backup memory/ + scripts/ and sync {len(changed_files)} core scripts: {changed_files}")
            return 0

        bdir = backup_paths(include_scripts=True)
        print(f"Backup created: {bdir}")
        for sname in changed_files:
            shutil.copy2(up_scripts / sname, SCRIPTS_DIR / sname)
            print(f"  [SYNCED] scripts/{sname}")
        if not changed_files:
            print("Core scripts already up to date.")
    else:
        # Standard git-clone upgrade
        st = run_cmd(["git", "status", "--porcelain", "--untracked-files=no"], ROOT)
        if st.returncode != 0:
            print(f"ERROR: git status failed: {st.stderr.strip()}", file=sys.stderr)
            return 2
        if st.stdout.strip():
            print("ABORT: tracked public-core files have local modifications:\n" + st.stdout.strip(), file=sys.stderr)
            print("Run 'git stash' first (private memory/ files are gitignored and safe).", file=sys.stderr)
            return 3
        if args.dry_run:
            print("[DRY-RUN] Working tree clean; would backup memory/, run 'git pull --ff-only', migrate, validate, and rebuild.")
            return 0
        bdir = backup_paths(include_scripts=False)
        print(f"Backup created: {bdir}")
        pull = run_cmd(["git", "pull", "--ff-only"], ROOT)
        if pull.returncode != 0:
            print(f"ERROR: git pull --ff-only failed:\n{pull.stderr.strip()}", file=sys.stderr)
            return 4
        print(pull.stdout.strip() or "Already up to date.")

    mig = migrate_state_schema(STATE_PATH)
    if mig:
        print("Schema migration:", ", ".join(mig))

    if STATE_PATH.exists():
        val = run_cmd([sys.executable, str(SCRIPTS_DIR / "validate_state.py"), "--strict"], ROOT)
        print(val.stdout.strip())
        if val.returncode != 0:
            print(val.stderr.strip(), file=sys.stderr)
            print(f"WARNING: validation failed after upgrade! Restore backup from: {bdir}", file=sys.stderr)
            return 5
        bld = run_cmd([sys.executable, str(SCRIPTS_DIR / "build_dashboard.py")], ROOT)
        print(bld.stdout.strip())
        if bld.returncode != 0:
            print(bld.stderr.strip(), file=sys.stderr)
            return 6
    else:
        print("No private memory/state.json found yet (demo/fresh install); skipped live validation.")

    print("Upgrade completed cleanly (private user data untouched).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
