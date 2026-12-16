# Good Auto Meets Integration (Lecture-Recording Vassal)

**Companion Plugin Repository:** `https://github.com/Andrey-Good/G0oD_auto_meets`

Good Auto Meets turns a separate dedicated chat into a **Lecture Vassal** that joins online classes (BBB, SaluteJazz, Jitsi, Telemost, Zoom/Web, etc.), records audio + slides + chat, transcribes, builds summaries/practice notebooks, and reports back to the Study Curator.

## 1. Detection & Setup
1. Check if `good-auto-meets` is installed (`~/.gemini/config/plugins/good-auto-meets/` or active skills).
2. If NOT installed, guide the user to clone `https://github.com/Andrey-Good/G0oD_auto_meets` and follow its `README.md` / `docs/USAGE.md` setup, then proceed to Step 2.

## 2. Binding the Lecture Vassal
Keep lecture capture in a separate conversation so monitoring logs never bloat the Curator's context:
1. Create or choose a dedicated **Lecture Vassal** conversation in the same project/workspace.
2. Save `meta.curator_conversation_id`, `meta.vassal_conversation_id`, and (optionally) `meta.vassal_sessions_dir` in `memory/state.json`.
3. Establish hierarchy: the **Curator** owns the master schedule, meeting-link overrides, and vassal wake schedule; the **Vassal** joins muted, records, and reports back via:
   `[VASSAL LECTURE REPORT] date=... | subject=... | title=... | duration_min=... | quality=... | report=... | transcript=... | extra_links=... | homework_and_deadlines=...`
4. Record in `memory/user_profile.md` which online classes to record vs. skip, and which belong in `meta.lecture_watchlist_subjects`.

## 3. Ingesting `[VASSAL LECTURE REPORT]`
1. Run `python scripts/sync_vassal_bridge.py` with metadata/paths/links (strictly respects `meta.lecture_watchlist_subjects`).
2. Extract every homework, deadline, grading rule, link, or practice notebook — even for archived (`watch_relevant: false`) subjects.
3. Update `subjects`, `tasks`, `daily_plan` (schedule watched-subject practice notebooks into Deep Work slots), `calendar_deadlines`, then run `python scripts/build_dashboard.py` and `python scripts/gcal_sync.py`.
