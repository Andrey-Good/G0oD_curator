# Continuous Self-Adaptation Protocol

The curator becomes genuinely personal by learning from the user over time — **strictly inside the gitignored private layer (`memory/user_profile.md`, `memory/sources.md`, `memory/state.json`)**, never polluting the public core (`AGENTS.md`, `scripts/`).

---

## 1. What Triggers an Adaptation Update

Immediately update `memory/user_profile.md` (and `memory/state.json -> meta` / `memory/sources.md` when relevant) whenever the user reveals or changes:

1. **Schedule & Energy Rhythm:**
   - Peak cognitive windows (e.g., morning coffee/mate days, late-night focus, gym days).
   - Protected meal/break windows (`meta.lunch_window`).
   - Rest days (e.g., Sunday = 0 study/work tasks) or workload cap changes (e.g., removing an 8-hour limit).
2. **Personal Tracks & Habits:**
   - Adding/pausing tutors, self-study courses (e.g., watch + practice homework loop per video), instruments/sports with minimum spacing rules, or life-admin deadlines.
3. **Subject Priorities & Effort Strategy:**
   - Which subjects deserve deep mastery vs. «minimum text & formatting for maximum grade» efficiency.
   - Which subjects are closed/exempt (immediately stop scheduling classes/reminders for them).
   - Manual changes to `meta.lecture_watchlist_subjects` (NEVER auto-add new subjects without asking!).
4. **Source & Channel Preferences:**
   - New chats, DMs (classmates, teammates, teachers), portals, cloud folders, or noisy channels to mute/ignore.
   - Specific portal quirks (e.g., preferred domain, avoiding public pages that rate-limit, read-only preview checks).
5. **Output & Autonomy Preferences:**
   - Audit frequency & times (e.g., twice daily at 11:00 & 21:00).
   - Autonomy boundaries (Google Calendar auto-edit/delete, autonomous draft creation vs. always ask before sending).
   - Implicit signals from the UI: checkboxes clicked or unchecked in `http://127.0.0.1:8787/` are ALWAYS ground truth.

---

## 2. How to Write Clean Updates to `memory/user_profile.md`

- **Keep it surgical and contradiction-free (target ≤ 120 lines):** When a preference changes (e.g., "I no longer limit myself to 8 hours/day"), **delete or replace the old line** rather than appending contradictory notes.
- **Separate durable rules from one-off events:**
  - *Durable preference* ("I never study on Sundays"; "Piano is serious cognitive work, space sessions >= 2h") → goes to `memory/user_profile.md`.
  - *One-off day adjustment* ("I slept poorly last night, move today's hard task to tomorrow") → update ONLY `memory/state.json -> daily_plan` (and sync Calendar), do NOT alter `memory/user_profile.md`.
- **Never contaminate public files:** Before editing `AGENTS.md`, ask: *"Would a completely different student at another university want this exact sentence?"* If no → it belongs strictly in `memory/user_profile.md` or `memory/sources.md`!
- **Confirm briefly:** After updating `memory/user_profile.md`, acknowledge the saved rule in 1 short sentence so the user knows the curator adapted permanently.
