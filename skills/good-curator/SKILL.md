---
name: good-curator
description: Operate, onboard, and personalize GoodCurator — an AI chief-of-staff for work, study, and personal life: chat/email/LMS noise filtering, minimalist local HTML dashboard + 1-to-1 Google Calendar sync, adaptive pace tracking, Telegram via tg-agent-cli, and optional Good Auto Meets meeting/lecture vassal. Use on first run, during audits, when adapting to user preferences, or when wiring companions.
---

# GoodCurator Skill

## 0. Mandatory First Check
Check if `memory/user_profile.md` and `memory/state.json` exist in the project root:
- **Either missing → ONBOARDING MODE:** Follow [references/onboarding.md](references/onboarding.md) step by step. Never assume the user knows what features or plugins exist.
- **Both exist → NORMAL MODE:** Read `memory/user_profile.md`, `memory/sources.md`, and `memory/state.json` fresh from disk before editing so you preserve every personal rule and dashboard checkbox.

## 1. Public vs. Private Boundary
- **Public Core (Git):** `AGENTS.md`, `plugin.json`, `skills/`, `scripts/`, `memory/*.example.*` — universal logic only, **0% personal data**.
- **Private Layer (gitignored):** `memory/user_profile.md`, `memory/sources.md`, `memory/state.json`, `memory/calendar_sync_map.json`, `memory/changelog.md`, `secrets/`, `drafts/` — all user state, sources, habits, and external radar memories.

## 2. Workflows

### A. First-Run Onboarding
Follow [references/onboarding.md](references/onboarding.md): introduce capabilities concisely → ask for sources/tracks/rhythm in 2–3 easy steps → inspect installed tools and guide connecting matching plugins (for Telegram, recommend [`tg-agent-cli`](https://github.com/Andrey-Good/tg-agent-cli) — supports Antigravity, Claude Code, and Codex) → offer [Good Auto Meets](https://github.com/Andrey-Good/G0oD_auto_meets) → initialize `memory/`, build dashboard, start `scripts/server.py`, and offer scheduled audits.

### B. Continuous Self-Adaptation
Whenever the user states a durable rule, shifts rhythm, or reaches a major skill/portfolio milestone, follow [references/adaptation.md](references/adaptation.md) and surgically update `memory/user_profile.md` / `memory/sources.md` / `memory/state.json` (keep long-term profile generalized — no noisy single homeworks).

### C. Incremental Audit (Scheduled or Manual)
1. Read fresh `memory/state.json` (preserve all user dashboard toggles!).
2. Check ONLY deltas newer than `watermarks` across `memory/sources.md` (parallel read-only subagents if many channels; no auto media downloads; never trust helper scripts blindly; on CAPTCHA stop and queue into `priority_next`; before desktop browser extension `attach`, ALWAYS open a fresh empty browser window first and close it afterward!). Inspect active working files for `velocity_calibration`.
3. Cross-check chats + DMs + Sent mail + Cloud folders before flagging anything overdue; separate official facts from rumors.
4. Update `memory/state.json` (**Zero Stale Residue + Anti-Spam**):
   - Real changes → concise `audits[]` card (`<= 4` items, `read: false`, adaptive named `links`). Zero changes → update `watermarks` & `meta.last_audit_at` only (**Zero-Delta Suppression**). On `rest_day: true`, surface only urgent items and buffer the rest in `sunday_buffer`.
   - Tier-1 pre-work in `drafts/` (`draft` / `draft_label` chips for `/draft/<file>`, `local_path` / `local_label` buttons for 1-click folder open, zero solution code for HWs).
   - Update `subjects`, `tasks`, `daily_plan` (respecting `user_profile.md`; close/mark `rolled_over` past slots), `schedule`, `calendar_deadlines`, `watermarks`, scrubbing stale text.
5. Run `python scripts/validate_state.py --strict`, review live Calendar events (`all-day` vs concrete clock slots), then run `python scripts/gcal_sync.py` (when enabled) and `python scripts/build_dashboard.py`. Ensure zero unique info lives only in chat.

### D. Good Auto Meets Vassal
Follow [references/good-auto-meets.md](references/good-auto-meets.md) to install/bind the lecture vassal or ingest a `[VASSAL LECTURE REPORT]`.
