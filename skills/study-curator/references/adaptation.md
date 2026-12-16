# Continuous Self-Adaptation Protocol

Persist all personal adaptations **strictly inside gitignored `memory/`** (`user_profile.md`, `sources.md`, `state.json`) — never contaminate public `AGENTS.md` or `scripts/`.

## 1. What to Persist Permanently
Update `memory/user_profile.md` (and `sources.md` / `state.json -> meta` when structural) whenever the user changes or reveals:
1. **Rhythm & Logistics:** peak focus windows, commute buffers, protected meal window (`meta.lunch_window`), rest days (`rest_day: true`, weekend habits/rest scaffold), workload cap changes, and travel rules (in-person vs. remote anchors).
2. **Personal Tracks & Measured Pace:** tutors, self-study loops (watch + hands-on practice), spaced habits, and empirical `velocity_calibration` updates from real files/notebooks.
3. **Generalized Long-Term Skills, Portfolio & Blockers:** keep a concise high-level snapshot of **major completed milestones** (finished courses, read papers, shipped projects, real experience) and **key bottlenecks/blockers** (e.g., speaking fluency, algorithms, missing portfolio pieces). **Do NOT log noisy day-to-day homework scores** here — transient tasks live only in `state.json`.
4. **Priorities & Sources:** GPA/ranking strategy (top-cohort vs. minimum-pass per subject), closed/exempt subjects, manual updates to `meta.lecture_watchlist_subjects`, new/muted chats, and portal quirks.
5. **Autonomy & External Skills:** audit cadence, Calendar rules, Tier-1 pre-work vs. Tier-2 send boundaries, and dashboard UI clicks (always ground truth). If the user integrates external recurring skills/radars (career, admissions, research), strip hardcoded facts out of the skill and store the changing knowledge/archives inside gitignored `memory/`.

## 2. Hygiene Rules
- **Surgical & contradiction-free (target ≤ 100 lines):** delete or replace superseded preferences instead of appending conflicting notes.
- **Durable rule vs. one-off tweak:** permanent preference → `memory/user_profile.md`; single-day shift ("slept poorly today") → `memory/state.json -> daily_plan` only.
- **Public-core test:** before editing `AGENTS.md`, ask *"Would an unrelated user at another university want this exact sentence?"* If no → put it in `memory/`.
- Acknowledge durable profile updates in 1 short sentence.
