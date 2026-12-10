# Good Auto Meets Integration (Lecture-Recording Vassal)

**Companion Plugin Repository:** `https://github.com/Andrey-Good/G0oD_auto_meets`

Good Auto Meets turns a separate dedicated agent conversation into a **Lecture Vassal** that automatically joins online classes (BBB, SaluteJazz, Jitsi, Telemost, Zoom/Web, etc.), records audio + frames + chat, transcribes lectures, generates summaries/HTML reports/Colab practice notebooks, and reports back to the Study Curator.

---

## 1. Detection Check (Run During Onboarding or On Request)

Check whether Good Auto Meets is already installed on the user's machine:
1. Check if the `good-auto-meets` skill is listed in your active skills or if `~/.gemini/config/plugins/good-auto-meets/` (or a local clone of `G0oD_auto_meets`) exists.
2. **If NOT installed:**
   - Tell the user clearly that automatic lecture recording is powered by the companion plugin **Good Auto Meets**: `https://github.com/Andrey-Good/G0oD_auto_meets`.
   - Guide them through installing it (cloning the repo and following its `README.md` / `docs/USAGE.md` setup into `~/.gemini/config/plugins/good-auto-meets` or running its installer, and installing Python/ffmpeg/Whisper dependencies as documented in that repo).
   - Once installed, immediately proceed to Step 2 below to create and bind the Lecture Vassal!
3. **If ALREADY installed:** proceed directly to Step 2.

---

## 2. Creating & Binding the Lecture Vassal

Keep lecture capture isolated in its own dedicated conversation so long audio/frame monitoring logs never clutter the main Study Curator's context:
1. **Create or select a dedicated Lecture Vassal conversation** in the same Antigravity workspace/project as the Curator (using the `conversations` API or asking the user to open a second chat in the same project).
2. **Record both conversation IDs in `memory/state.json -> meta`:**
   - `meta.curator_conversation_id`
   - `meta.vassal_conversation_id`
   - `meta.vassal_sessions_dir` (optional local path where Good Auto Meets stores session folders)
3. **Send the Vassal Directive** to the vassal conversation establishing the hierarchy:
   - The **Curator** owns the master timetable, link overrides from chats/emails (e.g., when a class moves to a new meeting room), and the vassal's wake schedule.
   - The **Vassal** joins scheduled online lectures with camera & mic muted, monitors recording quality, builds `report.html` & `transcript.md` (and practice notebooks for watched subjects), and after each lecture sends a structured report back to `curator_conversation_id`:
     `[VASSAL LECTURE REPORT] date=... | subject=... | title=... | duration_min=... | quality=... | report=... | transcript=... | extra_links=... | homework_and_deadlines=...`
4. **Update `memory/user_profile.md`** with:
   - Which online subjects the vassal should record (and which exempt/closed classes to skip).
   - Which subjects belong in `meta.lecture_watchlist_subjects` (shown in «К просмотру») vs. auto-archived.

---

## 3. Ingesting a `[VASSAL LECTURE REPORT]` (Automatic Curator Handler)

Whenever a `[VASSAL LECTURE REPORT]` arrives from the vassal:
1. Run `python scripts/sync_vassal_bridge.py` with the lecture metadata, paths, and links (this respects `meta.lecture_watchlist_subjects` strictly, adds the lecture to `memory/state.json`, and appends an audit item with named links).
2. Read the report (and inspect `transcript.md` if details are ambiguous) to extract **every homework, deadline, grading rule, link, or interactive notebook** — even for archived (`watch_relevant: false`) subjects!
3. Update `subjects`, `tasks`, `daily_plan` (turning watched-subject Colab/practice notebooks into scheduled Morning Deep Work blocks!), and `calendar_deadlines`.
4. Run `python scripts/build_dashboard.py` and (if enabled) `python scripts/gcal_sync.py`.
