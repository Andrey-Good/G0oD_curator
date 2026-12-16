<a id="en"></a>
<p align="right"><kbd><strong>EN</strong></kbd> &nbsp;·&nbsp; <a href="#ru"><kbd>RU</kbd></a></p>

# GoodCurator

**Personal AI curator for work, study, and life** — a calm minimalist local HTML dashboard (`http://127.0.0.1:8787/`) + 1-to-1 Google Calendar time-blocking + signal-vs-noise filter across chats, email, trackers, and LMS + self-adapting private user profile.

Built as a **public core** (`AGENTS.md`, `skills/`, `scripts/`) plus a **gitignored private layer** (`memory/`, `drafts/`, `secrets/`): you can safely upgrade via `python scripts/upgrade.py` without ever overwriting personal settings, checkboxes, or secrets.

---

## Features

- **Signal vs. Noise Filter:** incrementally audits chats, email, LMS/issue trackers, and cloud folders using `watermarks`, separating confirmed deadlines, tasks, and schedule changes from chatter.
- **Minimalist Dashboard (`Warm Editorial Graphite & Archival Paper`):**
  - Automatic OS theme sync (`Auto → Dark → Light`), global search (`/` or `Ctrl+K`), customizable primary track label (`meta.primary_track_label`: "Work", "Study", "Tasks").
  - **`Сегодня` (Today):** chronological daily spine (planned time-blocks + fixed meetings/classes + dynamic lunch break), unread audit summaries pinned at the top with named links → move to an archive below tasks once marked `✓ Read`.
  - **1-Click Slot Actions:** named links (`url_label`, `links`), local draft/cheat-sheet viewer (`GET /draft/<file>`), and a safe button to open local working folders (`POST /api/open-local`, strictly `localhost` + allowlisted paths from `state.json`).
  - **`Горизонт` (Horizon)**, **`Предметы` (Tracks/Subjects)**, **`Лекции` (Recordings)** (manual watchlist + auto-archive), and instant checkbox persistence to `memory/state.json` (with offline queue and `file:///` support).
- **1-to-1 Google Calendar Sync (`scripts/gcal_sync.py`):** idempotent create/update, mandatory per-audit staleness review, and auto-deletion of closed curator events (never touches external personal events).
- **Quiet SSO Portal Access:** `@playwright/cli` + official **Playwright Extension** (Chrome/Edge) with a strict **isolated new empty browser window** rule so automation never disrupts your active tabs.
- **Strict Validator & Anti-Spam (`scripts/validate_state.py`):** catches meeting/lunch overlaps, rest-day work leaks, and broken timestamps before publishing; `Zero-Delta Suppression` and rest-day critical-only filter (`sunday_buffer`).
- **Adaptive Velocity & Long-Term Profile:** recalibrates future slot durations from real progress in working files (`velocity_calibration`), maintains a generalized long-term skills/blockers profile in `memory/user_profile.md`, and separates reusable procedural skills from changing memory.

---

## Quick Start (10-Second Demo)

Requires only Python 3.10+ (no heavy frontend frameworks for the dashboard):

```bash
git clone https://github.com/Andrey-Good/G0oD_curator.git
cd G0oD_curator
python scripts/server.py --demo
```

Open `http://127.0.0.1:8787/` to launch the live dashboard on demo data (`memory/state.example.json`).

---

## Setup & Companion Plugins

1. Open `G0oD_curator` as a workspace in Antigravity (or copy it to `~/.gemini/config/plugins/good-curator/`).
2. Say **"Hi, let's set up GoodCurator"**: on first run the agent introduces its capabilities, asks for your sources (work, study, personal tracks) and energy rhythm, guides connecting matching plugins, and bootstraps your private `memory/` layer.
3. **Companion Plugins & Integrations:**
   - **Telegram:** [**`tg-agent-cli`**](https://github.com/Andrey-Good/tg-agent-cli) — standalone cross-agent plugin (**Antigravity, Claude Code, OpenAI Codex**) for zero-media-bloat read-only Telegram auditing and write-safe draft workflows.
   - **Automatic Online Lecture & Meeting Capture:** [**`Good Auto Meets`**](https://github.com/Andrey-Good/G0oD_auto_meets) — dedicated vassal chat that joins calls, records audio/slides/chat, transcribes, and passes extracted tasks/deadlines back to the curator.
   - **Gmail / Google Calendar / Google Drive:** standard Antigravity plugins (`gmail`, `gcalendar`, `gdrive`).
   - **Authenticated SSO Portals:** **Playwright Extension** + `npm install -g @playwright/cli@latest` (store the token strictly in OS env var `PLAYWRIGHT_MCP_EXTENSION_TOKEN`).

---

## Safe Upgrade

Upgrade to the latest version without risking personal data:

```bash
python scripts/upgrade.py
```

The script automatically backs up `memory/` into `memory/_backups/`, verifies tracked files are clean, runs `git pull --ff-only`, applies additive schema migration to `memory/state.json` (never deleting user fields or checkboxes), runs `validate_state.py --strict`, and rebuilds the dashboard. For a separate private instance layered on top of upstream, run `python scripts/upgrade.py --from-upstream <path_to_G0oD_curator>`.

---

## Repository Structure

```text
G0oD_curator/
├── plugin.json                     # Antigravity plugin manifest
├── AGENTS.md                       # Public core constitution (0% personal data)
├── skills/good-curator/
│   ├── SKILL.md                    # Onboarding, audit, and adaptation skill
│   └── references/
│       ├── onboarding.md           # Guided first-run setup wizard
│       ├── adaptation.md           # Self-adaptation and profile protocol
│       └── good-auto-meets.md      # Good Auto Meets vassal integration
├── scripts/
│   ├── upgrade.py                  # Safe non-destructive upgrader + backup + migration
│   ├── validate_state.py           # Strict state.json validator
│   ├── build_dashboard.py          # Minimalist HTML dashboard generator
│   ├── server.py                   # Local server + toggle API + /draft/ + /api/open-local
│   ├── gcal_sync.py                # Idempotent Google Calendar 1-to-1 sync
│   └── sync_vassal_bridge.py       # Good Auto Meets report ingestion
└── memory/
    ├── state.example.json          # Demo data and schema reference (tracked)
    ├── user_profile.example.md     # Private profile template (tracked)
    ├── sources.example.md          # Sources & channels template (tracked)
    └── state.json / user_profile.md / sources.md / _backups/  # [gitignored]
```

## License

MIT

---

<a id="ru"></a>
<p align="right"><a href="#en"><kbd>EN</kbd></a> &nbsp;·&nbsp; <kbd><strong>RU</strong></kbd></p>

# GoodCurator

**Личный AI-куратор для работы, учёбы и жизни** — минималистичный локальный дашборд (`http://127.0.0.1:8787/`) + 1-в-1 тайм-блокинг в Google Календаре + фильтр шума из чатов/почты/трекеров/LMS + самообучаемый профиль пользователя.

Архитектура разделена на **публичное ядро** (`AGENTS.md`, `skills/`, `scripts/`) и **приватный слой в `.gitignore`** (`memory/`, `drafts/`, `secrets/`): репозиторий безопасно обновлять через `python scripts/upgrade.py` — личные настройки, галочки и секреты не затираются никогда.

---

## Возможности

- **Фильтр «Сигнал против шума»:** инкрементально проверяет чаты, почту, LMS/трекеры и облачные папки по `watermarks`, отделяя подтверждённые задачи, дедлайны и переносы от флуда.
- **Минималистичный дашборд (`Warm Editorial Graphite & Archival Paper`):**
  - Автотема по системе (`Авто → Тёмн. → Светл.`), глобальный поиск (`/` или `Ctrl+K`), настраиваемый основной трек (`meta.primary_track_label`: «Работа», «Учёба», «Дела»).
  - **`Сегодня`:** хронологическая ось дня (слоты плана + фиксированные встречи/пары + динамический обед), сводки аудитов сверху с именованными ссылками → после `✓ Прочитано` уходят в архив под задачами.
  - **1-клик действия в слотах:** именованные ссылки (`url_label`, `links`), просмотрщик черновиков/памяток (`GET /draft/<file>`) и безопасная кнопка открытия локальной рабочей папки (`POST /api/open-local`, строго `localhost` + allowlist из `state.json`).
  - **`Горизонт`**, **`Предметы` / направления**, **`Лекции` / записи** (ручной белый список + автоархив) и мгновенное сохранение галочек в `memory/state.json` (с офлайн-очередью и поддержкой `file:///`).
- **Google Календарь 1-в-1 (`scripts/gcal_sync.py`):** идемпотентное создание, обновление, обязательная ревизия актуальности и автоудаление закрытых кураторских событий (сторонние личные события не трогает).
- **Тихая работа с закрытыми SSO-порталами:** связка `@playwright/cli` + официальное расширение **Playwright Extension** (Chrome/Edge) с обязательным открытием **отдельного пустого окна браузера**, чтобы никогда не перебивать активные вкладки пользователя.
- **Строгий валидатор и анти-спам (`scripts/validate_state.py`):** ловит наложения с встречами/обедом, утечки рабочих задач в выходной и битые даты до публикации; `Zero-Delta Suppression` и критический фильтр выходного (`sunday_buffer`).
- **Адаптивный темп и долгосрочный профиль:** пересчёт длительности слотов по реальному прогрессу в файлах (`velocity_calibration`) + обобщённый профиль навыков/стопперов в `memory/user_profile.md` + отделение процедурных скиллов от живой памяти.

---

## Быстрый старт (демо за 10 секунд)

Нужен только Python 3.10+ (никаких тяжёлых фреймворков для дашборда):

```bash
git clone https://github.com/Andrey-Good/G0oD_curator.git
cd G0oD_curator
python scripts/server.py --demo
```

Откройте `http://127.0.0.1:8787/` — запустится живой дашборд на демо-данных (`memory/state.example.json`).

---

## Подключение и компаньоны

1. Откройте папку `G0oD_curator` как workspace в Antigravity (или скопируйте в `~/.gemini/config/plugins/good-curator/`).
2. Напишите агенту **«Привет, давай настроим GoodCurator»**: на первом запуске он сам расскажет о возможностях, соберёт список ваших источников (работа, учёба, личные треки) и ритм дня, подскажет нужные плагины и создаст приватный слой в `memory/`.
3. **Компаньон-плагины и интеграции:**
   - **Telegram:** [**`tg-agent-cli`**](https://github.com/Andrey-Good/tg-agent-cli) — отдельный кросс-агентный плагин (**Antigravity, Claude Code, OpenAI Codex**) для read-only чтения папок и чатов без автозагрузки медиа и безопасной отправки через черновики.
   - **Автозапись онлайн-лекций и созвонов:** [**`Good Auto Meets`**](https://github.com/Andrey-Good/G0oD_auto_meets) — отдельный чат-вассал сам заходит на встречи, пишет звук/слайды/чат, делает конспект и передаёт задачи куратору.
   - **Gmail / Google Calendar / Google Drive:** стандартные плагины Antigravity (`gmail`, `gcalendar`, `gdrive`).
   - **Закрытые SSO-порталы:** **Playwright Extension** + `npm install -g @playwright/cli@latest` (токен хранится только в переменной среды ОС `PLAYWRIGHT_MCP_EXTENSION_TOKEN`).

---

## Безопасное обновление (Upgrade)

Чтобы обновиться до свежей версии без риска сломать личные данные:

```bash
python scripts/upgrade.py
```

Скрипт автоматически делает резервную копию `memory/` в `memory/_backups/`, проверяет чистоту отслеживаемых файлов, выполняет `git pull --ff-only`, мягко мигрирует схему `memory/state.json` (не удаляя ни одного поля или галочки), прогоняет `validate_state.py --strict` и пересобирает дашборд. Для приватного экземпляра в отдельной папке поддерживается `python scripts/upgrade.py --from-upstream <путь_к_G0oD_curator>`.

---

## Структура репозитория

```text
G0oD_curator/
├── plugin.json                     # Манифест плагина Antigravity
├── AGENTS.md                       # Публичный устав (0% личных данных)
├── skills/good-curator/
│   ├── SKILL.md                    # Скилл онбординга, аудитов и адаптации
│   └── references/
│       ├── onboarding.md           # Мастер первичной настройки
│       ├── adaptation.md           # Протокол самоадаптации и профиля
│       └── good-auto-meets.md      # Интеграция с вассалом записей
├── scripts/
│   ├── upgrade.py                  # Безопасное обновление + бэкап + миграция схемы
│   ├── validate_state.py           # Строгий валидатор state.json
│   ├── build_dashboard.py          # Генератор HTML-дашборда
│   ├── server.py                   # Локальный сервер + API галочек + /draft/ + /api/open-local
│   ├── gcal_sync.py                # Идемпотентная синхронизация с Google Календарём
│   └── sync_vassal_bridge.py       # Приём рапортов Good Auto Meets
└── memory/
    ├── state.example.json          # Демо-данные и эталон схемы (в Git)
    ├── user_profile.example.md     # Шаблон личного профиля (в Git)
    ├── sources.example.md          # Шаблон источников (в Git)
    └── state.json / user_profile.md / sources.md / _backups/  # [в .gitignore]
```

## Лицензия

MIT
