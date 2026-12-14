# Guided First-Run Onboarding Protocol

Follow this exact sequence whenever `memory/user_profile.md` or `memory/state.json` is missing. Speak in the user's language, keep each turn concise and structured, and never assume the user already knows what plugins or features exist.

---

## Step 1 — Welcome & Clear Capability Overview (First Turn)

If the user has not yet listed their sources, open with a crisp, scannable overview of what you can do:
1. **Фильтр шума из всех источников:** собирать дедлайны, оценки, переносы пар, домашки и важные сообщения из мессенджеров (Telegram, VK, Discord, Slack), почты (Gmail и др.), вузовских/рабочих LMS-порталов, журналов баллов и облачных дисков — отсеивая флуд и сверяя факты по личкам/отправленным.
2. **Минималистичный дашборд (`http://127.0.0.1:8787/`) + Google Календарь 1-в-1:** раскладывать крупные работы равномерными шагами по дням с учётом вашего ритма энергии, показывать сводки проверок сверху страницы, зеркалировать план в Google Календарь и **чистить устаревшие/отменённые события на каждом прогоне**.
3. **Учёба + личное развитие + качественный отдых:** вести не только вуз/работу, но и личные курсы (цикл «урок + практика руками»), репетиторов, хобби/спорт, бытовые дедлайны и (по желанию) лёгкий план отдыха в выходные без рабочих задач.
4. **Адаптивная калибровка темпа:** если дать доступ к рабочим ноутбукам/файлам (например, Google Colab / Drive), куратор сам видит реальный прогресс и подстраивает длительность будущих слотов под вашу фактическую скорость.
5. **Тихое чтение закрытых порталов вуза/работы (без всплывашек):** расписание, баллы/БРС и проектную платформу можно подключить через официальное расширение **Playwright Extension** в вашем браузере — агент работает в отдельной цветной группе вкладок и не трогает ваши личные вкладки (настроим вместе за 2 минуты).
6. **Регулярные автопроверки + опциональная автозапись онлайн-лекций:** проверки по расписанию (например, утром и вечером) и, если нужно, плагин-компаньон [**Good Auto Meets**](https://github.com/Andrey-Good/G0oD_auto_meets) — отдельный чат-вассал сам ходит на онлайн-пары, записывает звук/слайды/чат, делает конспект и передаёт ДЗ куратору.

Then ask **one focused discovery block** (easy to answer in free text or voice):
- **Где вы учитесь / работаете и какие источники используете?** (портал расписания / LMS / журнал баллов, какие мессенджеры и чаты, какая почта, облачные диски, календарь).
- **Какие личные треки хотите вести рядом?** (самообучение, репетитор, инструмент/спорт, важные бытовые сроки).
- **Ваш естественный ритм:** когда лучше всего думается (утро / день / вечер), сколько времени уходит на дорогу до очных пар/работы, есть ли защищённое время обеда/перерыва и какие дни полностью выходные (и нужен ли на выходной лёгкий план отдыха)?
- **Нужна ли автоматическая запись онлайн-лекций** (через Good Auto Meets)?

---

## Step 2 — Plugin & Tool Discovery (Right After User Answers)

Do NOT ask the user to manually copy-paste data if a plugin/tool can read it cleanly:
1. Check what tools/plugins/CLIs are already available in the current session (e.g., `gmail`, `gcalendar`, `gdrive`, `tg` / `tg-agent-cli`, `agent-browser`, `search_marketplace`, `list_plugin_accounts`).
2. Compare the user's listed sources against available tools and present a short, concrete checklist:
   - **Уже подключено и готово:** list working integrations.
   - **Нужно подключить / авторизовать:** recommend the exact plugin/CLI for each remaining source:
     - Gmail → плагин `gmail`
     - Google Calendar → плагин `gcalendar`
     - Google Drive → плагин `gdrive`
     - Telegram → `tg-agent-cli` (read-only чтение папок/чатов без скачивания медиа)
     - Закрытые веб-порталы / LMS / расписание / баллы с SSO-входом → **рекомендуемый способ без всплывашек:** официальное расширение **Playwright Extension** в Chrome/Edge + глобальный CLI `npm install -g @playwright/cli@latest`. Объясните пользователю простыми шагами: (а) установить официальное расширение Playwright в его браузер, (б) скопировать токен из окна расширения и прислать вам один раз, (в) вы сохраните токен **строго в пользовательскую переменную среды ОС `PLAYWRIGHT_MCP_EXTENSION_TOKEN`** (никогда не писать токен в файлы проекта или Git!), после чего будете тихо открывать порталы в отдельной цветной группе вкладок (`playwright-cli attach --extension=msedge|chrome --session=curator --session-color=blue` → действия → `detach --close-tabs` в одном вызове команды, не касаясь личных вкладок). Для мессенджеров вроде VK — встроенный браузер или `agent-browser` строго без обхода капч.
     - Онлайн-лекции (если пользователь ответил «да») → проверить наличие **`good-auto-meets`**; если не установлен, перейти к [good-auto-meets.md](good-auto-meets.md)!
3. Wait for the user to confirm/connect any needed plugins (or explicitly skip integrations they don't want yet — never block onboarding on optional tools!).

---

## Step 3 — Bootstrap Private Layer & Live Dashboard

Once you have the user's initial sources and preferences:
1. **Create `memory/user_profile.md`** (based on `memory/user_profile.example.md`) capturing:
   - Student/user identity & timezone (`meta.timezone`).
   - Energy peaks, commute buffers, protected meal/break window, rest days (and whether they want an optional `slot_kind: "rest"` weekend plan), workload philosophy (no artificial hour caps unless the user requested one).
   - Subject/track priority tiers (core vs. engineering vs. burnable/minimal-effort vs. personal growth).
   - Strict lecture watchlist (`meta.lecture_watchlist_subjects` — ONLY subjects the user explicitly wants to watch; default empty `[]` until confirmed!).
   - Communication & autonomy rules (Google Calendar autonomy + per-audit review + `all-day` vs concrete time rule, draft-before-send for external messages, dashboard clicks = source of truth, adaptive pace tracking via `velocity_calibration`).
2. **Create `memory/sources.md`** (based on `memory/sources.example.md`) with their actual portals, chat IDs, teacher/mentor contacts, and cloud folders.
3. **Create `memory/state.json`** (matching `memory/state.example.json` schema):
   - Populate `meta` (`app_title`, `student`, `group`, `program`, `semester`, `timezone`, `calendar_id`, `lunch_window`, `lecture_watchlist_subjects`, `portals[]` with their actual LMS/portal links!).
   - Run an initial read-only audit of connected sources to populate real `subjects`, `tasks`, `schedule`, `calendar_deadlines`, `daily_plan`, `audits`, and `watermarks`.
4. **Build & start the dashboard:**
   - Run `python scripts/build_dashboard.py`.
   - Start `python scripts/server.py` (`http://127.0.0.1:8787/`) and verify `/api/health`.
   - If Google Calendar is connected and user approved calendar sync, run `python scripts/gcal_sync.py --dry-run` first (or sync directly if approved).
5. **Confirm & offer next steps:**
   - Show the user `http://127.0.0.1:8787/` and explain the 4 views (`Сегодня`, `Горизонт`, `Предметы`, `Лекции`), `Ctrl+K` search, auto system theme, and how clicking checkboxes saves directly to disk.
   - Ask whether they want recurring scheduled audits (e.g., `11:00` and `21:00` local time) and confirm they can simply tell you any preference tweak in chat at any time — you will learn and save it to `memory/user_profile.md`.
