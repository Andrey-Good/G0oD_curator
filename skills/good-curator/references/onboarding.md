# Guided First-Run Onboarding Protocol

Run whenever `memory/user_profile.md` or `memory/state.json` is missing. Speak in the user's language, stay concise, and never assume the user already knows what plugins or features exist.

---

## Step 1 — Capabilities & Light Discovery (First Turn)

Open with a crisp overview of what you can do:
1. **Фильтр шума:** сбор дедлайнов, оценок, переносов и домашек из чатов, почты, LMS, журналов баллов и дисков — с отсевом флуда и перекрёстной сверкой.
2. **Дашборд (`http://127.0.0.1:8787/`) + Google Календарь 1-в-1:** равномерный план дня с учётом энергии, сводки аудитов сверху страницы, 1-клик доступ к черновикам (`/draft/`) и рабочим папкам, автоудаление устаревших событий.
3. **Работа / учёба + личное развитие + отдых:** рабочие проекты, учёба, курсы самообучения, репетиторы, хобби, бытовые сроки и опциональный каркас отдыха в выходные.
4. **Адаптивная калибровка темпа:** замер реального прогресса в рабочих файлах/ноутбуках (`velocity_calibration`) и пересчёт длительности будущих слотов.
5. **Тихий доступ к закрытым SSO-порталам:** через официальное расширение **Playwright Extension** — в отдельном пустом окне браузера, не мешая вашим открытым вкладкам.
6. **Автопроверки + автозапись онлайн-лекций (опционально):** регулярные аудиты и компаньон [**Good Auto Meets**](https://github.com/Andrey-Good/G0oD_auto_meets) (отдельный чат-вассал записывает лекции и передаёт ДЗ куратору).

Then ask **one compact discovery block**:
- **Учёба/работа и источники:** LMS/расписание/журнал баллов, мессенджеры, почта, облачные диски, календарь.
- **Личные треки и долгосрочные цели:** самообучение, языки/репетиторы, хобби, главные карьерные/учебные цели и слабые места.
- **Ритм:** пиковые часы Deep Work, дорога на очные дни, обед/перерыв, полностью выходные дни.
- **Нужна ли автозапись онлайн-лекций** через Good Auto Meets?

---

## Step 2 — Plugin & Tool Check (Right After User Answers)

1. Inspect currently available tools/plugins (`gmail`, `gcalendar`, `gdrive`, any Telegram MCP/CLI, `playwright-cli`, `agent-browser`, `search_marketplace`, `list_plugin_accounts`).
2. Show **«Уже готово»** vs. **«Что подключить»** strictly matching their sources:
   - **Gmail / Google Calendar / Google Drive:** соответствующие плагины (`gmail`, `gcalendar`, `gdrive`).
   - **Telegram (отдельный кросс-агентный плагин [`tg-agent-cli`](https://github.com/Andrey-Good/tg-agent-cli)):** проверьте, установлен ли `tg` в PATH. Если нет и пользователю нужно чтение Telegram — порекомендуйте установить [**`tg-agent-cli`**](https://github.com/Andrey-Good/tg-agent-cli) (единый Go-CLI и плагин под **Antigravity, Claude Code и OpenAI Codex**: read-only по умолчанию, 0 байт автозагрузки медиа, точные запросы по минутам, безопасная отправка через черновики и ревью) через `scripts/install.ps1 -Target all`, либо пропустить канал.
   - **Закрытые SSO-порталы (расписание, LMS, журнал баллов):** **Playwright Extension** (Chrome/Edge) + `npm install -g @playwright/cli@latest`. Токен расширения сохранить **только в пользовательскую переменную среды ОС `PLAYWRIGHT_MCP_EXTENSION_TOKEN`** (никогда в Git!). Перед каждым `attach` открывать **отдельное пустое окно браузера** (`--new-window about:blank`) и закрывать его после `detach --close-tabs`, чтобы не мешать пользователю.
   - **Онлайн-лекции (если нужно):** проверить `good-auto-meets`; если нет — перейти к [good-auto-meets.md](good-auto-meets.md).
3. Never block onboarding on optional integrations the user skips.

---

## Step 3 — Bootstrap Private Layer & Launch

1. Create **`memory/user_profile.md`** (from `memory/user_profile.example.md`): identity, timezone, rhythm, commute/lunch, rest days, priorities, long-term generalized skills/blockers, strict `lecture_watchlist_subjects` (default `[]` until confirmed), autonomy boundaries.
2. Create **`memory/sources.md`** (from `memory/sources.example.md`) with real portals, chat IDs, contacts, folders.
3. Create **`memory/state.json`** (from `memory/state.example.json` schema), populate `meta` (including `portals[]`), and run an initial read-only audit of connected sources.
4. Run `python scripts/validate_state.py --strict`, `python scripts/build_dashboard.py`, start `python scripts/server.py` (`http://127.0.0.1:8787/`, verify `/api/health`), and if Calendar sync is approved, run `python scripts/gcal_sync.py`.
5. Briefly introduce the 4 views (`Сегодня`, `Горизонт`, `Предметы`, `Лекции`), `Ctrl+K` search, auto system theme, and offer recurring audit times (e.g., `11:00` & `21:00`).
