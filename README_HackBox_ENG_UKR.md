# HackBox

**HackBox** is a desktop application built with Python and PySide6 that provides a unified graphical interface for working with locally installed cybersecurity and network-analysis tools. Instead of switching between separate terminals, users can select a tool, choose one of its available methods, configure the target and options, and launch the command from a single interface.

The project currently brings together tools such as **Nmap, tcpdump, Hydra, Crunch, Hashcat, and Nuclei**. Most tools use a shared interface for selecting methods and building commands, while Nuclei has a dedicated scanning page with scan profiles, severity filters, live findings, and persistent scan history.

HackBox is designed as a local utility launcher and workflow interface. It does not replace the underlying tools, bypass their restrictions, or provide its own scanning engine: it runs utilities already installed on the host system and presents their output in a more convenient way.

> **Authorized use only:** Use HackBox only in a controlled laboratory environment or when you have explicit written permission to test the target. You are responsible for ensuring that every scan and command is authorized.

## Features

- **Unified tool interface** for launching supported network and security utilities.
- **Method-based controls** that display the available actions for the selected tool.
- **Command preview** so users can review and copy the generated command before running it.
- **Target and privilege options**, including sudo where required.
- **Process management** through a shared `QProcess` wrapper, with stdout/stderr handling and process status signals.
- **Dedicated Nuclei page** with target selection, scan profiles, severity filters, Start/Stop controls, counters, and finding cards.
- **Live Nuclei output parsing** from JSONL, with findings displayed as they arrive.
- **SQLite storage** for scan records and findings.
- **Saved scan logs** for later review.
- **Dark Qt stylesheet** for a consistent application interface.

## Project structure

```text
HackBox/
│
├── main.py                  # Entry point: configuration, database, theme, window
│
├── ui/
│   ├── main_window.py       # Left navigation + generic nmap/hydra/... tool panel
│   ├── nuclei_page.py       # Dedicated Nuclei page (target/profile/severity/cards)
│   └── styles.py            # Global dark QSS theme
│
├── core/
│   ├── process_manager.py   # Shared QProcess wrapper for all utilities
│   └── nuclei_controller.py # Nuclei execution, live JSONL parsing, persistence
│
├── modules/
│   ├── common/
│   │   └── tools_data.py    # Definitions for nmap/tcpdump/hydra/crunch/hashcat and methods
│   └── nuclei/
│       ├── scanner.py       # Nuclei command construction
│       ├── parser.py        # JSONL output parsing (-jsonl)
│       └── profiles.py      # Predefined scan profiles
│
├── database/
│   ├── database.py          # SQLite: scans / findings
│   └── models.py            # Dataclass models: ScanResult / Finding
│
├── results/
│   ├── nuclei/              # Raw JSONL output from each Nuclei scan
│   └── logs/                # Text logs for nmap/hydra/crunch/hashcat/tcpdump
│
└── config/
    └── settings.json        # Binaries, default profile, database/results paths
```

## Requirements and installation

Create and activate a virtual environment, then install the Python dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The following system utilities must be installed separately using your distribution's package manager:

- `nmap`
- `tcpdump`
- `hydra`
- `crunch`
- `hashcat`
- [Nuclei](https://github.com/projectdiscovery/nuclei)

If an executable cannot be found in `PATH`, the application warns the user when the corresponding tool is selected instead of failing silently.

## Run

```bash
python main.py
```

## Architecture and implementation notes

- **`ui/main_window.py` → `FlowLayout`** — a layout that automatically wraps method buttons onto a new row when they no longer fit horizontally. This behaves similarly to CSS `flex-wrap`. It is useful because different tools expose different numbers of methods.
- **`ui/main_window.py` → generic right-hand panel** — generated dynamically from `modules/common/tools_data.TOOLS_DATA`. The selected tool determines which method buttons are displayed, whether a target field is needed, whether a sudo option is available, and which command is shown for copying. Mutually exclusive methods are defined through `conflicts` in `TOOLS_DATA` and automatically disable one another.
- **`core/process_manager.py` → `ProcessManager`** — a shared wrapper around `QProcess`, used by both the generic tool panel and Nuclei. It handles process startup (including `pkexec` when elevated privileges are required), decodes stdout/stderr, and emits `output_received`, `error_received`, and `finished` signals.
- **`database/database.py`** — each database operation opens and closes its own SQLite connection rather than keeping one shared connection alive. For a desktop application with relatively infrequent queries, this keeps the implementation straightforward and avoids sharing a connection across Qt signals.
- **`modules/nuclei/scanner.py` → `-jsonl -silent`** — these options produce structured JSON output, one finding per line, without the banner and progress bar. This format is suitable for incremental parsing.
- **`modules/nuclei/parser.py` → `parse_line`** — returns `None` for empty or unrecognized lines, such as informational messages that may appear in Nuclei's stdout. The controller sends those lines to the page log instead of treating them as findings.
- **`core/nuclei_controller.py`** — buffers process output and splits it into complete lines because `QProcess` may deliver data in chunks that end in the middle of a line. Each complete line is parsed, stored in the database, and emitted to the UI immediately. Any remaining buffer is processed when the process finishes, and the complete JSONL log is saved under `results/nuclei/`.
- **`config/settings.json` + `main.py` → `load_settings()`** — configuration paths are relative. `main.py` resolves them against the application's own location so the program behaves consistently regardless of the working directory from which it is launched.

## Nuclei workflow

1. `ui/nuclei_page.py` provides the form: target, profile, severity chips, Start/Stop controls, counters, and finding cards.
2. When **Start scan** is pressed, the page calls `core/nuclei_controller.NucleiController.start_scan(...)`.
3. The controller builds the command through `modules/nuclei/scanner.build_command` (for example, `nuclei -target ... -tags ... -severity ... -jsonl -silent`) and starts it through `core/process_manager.ProcessManager`.
4. Nuclei output is parsed line by line by `modules/nuclei/parser.parse_line`. Each JSONL line represents one JSON object. Every finding is immediately:
   - saved to SQLite in the `findings` table;
   - added to the page as a finding card;
   - reflected in the Findings, High, and Critical counters.
5. When the process finishes, the full JSONL log is saved as `results/nuclei/scan_<id>_<timestamp>.jsonl`, and the scan is marked as completed in the `scans` table.

## Nuclei scan profiles

The predefined profiles are located in `modules/nuclei/profiles.py`.

| Profile | Template tags | Typical use |
|---|---|---|
| Basic Web Audit | cve, exposure, misconfiguration, tech | Quick assessment of a web target |
| Full CVE Scan | cve | Broader scan for known CVEs |
| Exposed Panels & Secrets | panel, default-login, exposure, token | Finding exposed panels and potential secret disclosures |
| Custom | — | Custom templates configured through `templates_dir` in `config/settings.json` |

A new profile can be added as an entry in the `PROFILES` dictionary. The UI and controller pick it up automatically.

---

# HackBox


> Використовувати лише в лабораторному середовищі / з письмовим дозволом
> на тестування цілі. Інструмент лише запускає вже встановлені на
> системі утиліти — нічого не обходить і не підмінює.

## Про проєкт

**HackBox** — це настільний застосунок на Python і PySide6, який об'єднує графічний інтерфейс для роботи з локально встановленими інструментами кібербезпеки та аналізу мережі. Замість постійного перемикання між окремими терміналами користувач може вибрати інструмент, потрібний метод, налаштувати ціль і параметри та запустити команду з єдиного інтерфейсу.

Проєкт об'єднує такі інструменти, як **Nmap, tcpdump, Hydra, Crunch, Hashcat і Nuclei**. Для більшості утиліт використовується спільна панель вибору методів і формування команд. Nuclei має окрему сторінку зі профілями сканування, фільтрами рівня критичності, відображенням знахідок у реальному часі та збереженням історії сканувань.

HackBox задуманий як локальний запускатор утиліт та інтерфейс для зручнішої роботи з ними. Він не замінює оригінальні інструменти, не обходить їхні обмеження й не має власного рушія сканування: застосунок запускає утиліти, вже встановлені в системі, та зручніше відображає їхній вивід.

> **Використання лише з дозволом:** запускайте HackBox тільки в контрольованому лабораторному середовищі або за наявності явного письмового дозволу на тестування цілі. Користувач сам відповідає за законність і авторизованість кожного сканування та команди.

## Можливості

- **Єдиний інтерфейс** для запуску підтримуваних мережевих і безпекових утиліт.
- **Керування через методи** — для вибраного інструмента відображаються доступні дії.
- **Попередній перегляд команд** із можливістю перевірити та скопіювати сформовану команду.
- **Налаштування цілі та привілеїв**, зокрема sudo за потреби.
- **Керування процесами** через спільну обгортку `QProcess` з обробкою stdout/stderr і сигналами стану процесу.
- **Окрема сторінка Nuclei** з вибором цілі, профілями сканування, фільтрами severity, кнопками Start/Stop, лічильниками та картками знахідок.
- **Обробка результатів Nuclei у реальному часі** з JSONL та поступовим відображенням знахідок.
- **Збереження в SQLite** записів про сканування та знайдені проблеми.
- **Збереження логів** для подальшого перегляду.
- **Темна Qt-тема** для цілісного інтерфейсу застосунку.

## Структура

```
HackBox/
│
├── main.py                  # точка входу: конфіг, БД, тема, вікно
│
├── ui/
│   ├── main_window.py       # ліва панель + генерична панель nmap/hydra/...
│   ├── nuclei_page.py       # окрема сторінка Nuclei (ціль/профіль/severity/картки)
│   └── styles.py            # глобальна темна QSS-тема
│
├── core/
│   ├── process_manager.py   # обгортка над QProcess, спільна для всіх утиліт
│   └── nuclei_controller.py # запуск nuclei, парсинг JSONL наживо, збереження
│
├── modules/
│   ├── common/
│   │   └── tools_data.py    # опис nmap/tcpdump/hydra/crunch/hashcat і їх методів
│   └── nuclei/
│       ├── scanner.py       # побудова команди nuclei
│       ├── parser.py        # парсинг JSONL-виводу (-jsonl)
│       └── profiles.py      # готові профілі сканування (Basic Web Audit тощо)
│
├── database/
│   ├── database.py          # SQLite: scans / findings
│   └── models.py            # dataclass-моделі ScanResult / Finding
│
├── results/
│   ├── nuclei/               # сирі *.jsonl кожного скану Nuclei
│   └── logs/                 # текстові логи nmap/hydra/crunch/hashcat/tcpdump
│
└── config/
    └── settings.json         # бінарники, профіль за замовчуванням, шляхи до БД/результатів
```

## Встановлення

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Потрібні системні утиліти (встановлюються окремо, через пакетний
менеджер дистрибутива): `nmap`, `tcpdump`, `hydra`, `crunch`, `hashcat`,
[`nuclei`](https://github.com/projectdiscovery/nuclei). Якщо бінарника
нема в `PATH`, застосунок про це попередить при виборі інструмента, а
не впаде мовчки.

## Запуск

```bash
python main.py
```

## Як влаштований код (без коментарів у файлах — усі пояснення тут)

- **`ui/main_window.py` → `FlowLayout`** — layout, що сам переносить
  кнопки-методи на новий рядок, коли вони не влазять по ширині (аналог
  flex-wrap в CSS). Потрібен, бо кількість кнопок-методів у різних
  інструментів різна, і звичайний `QHBoxLayout` просто вилазив би за
  межі вікна замість переносу.
- **`ui/main_window.py` → генерична права панель** — будується динамічно
  з `modules/common/tools_data.TOOLS_DATA`: для обраного інструмента
  рендериться свій набір кнопок-методів, поле цілі (якщо потрібне),
  прапорець sudo і готова команда для копіювання. Несумісні методи
  (`conflicts` у `TOOLS_DATA`) автоматично блокують одне одного.
- **`core/process_manager.py` → `ProcessManager`** — єдина обгортка над
  `QProcess`, спільна і для генеричної панелі, і для Nuclei: запуск
  (у т.ч. через `pkexec`, якщо потрібен sudo), декодування
  stdout/stderr у текст, сигнали `output_received` / `error_received` /
  `finished`. Без неї кожна сторінка дублювала б однакову логіку.
- **`database/database.py`** — кожна операція відкриває й закриває своє
  SQLite-з'єднання (а не тримає одне спільне): для настільного
  застосунку з нечастими запитами це простіше й безпечніше для потоків,
  ніж ризикувати спільним з'єднанням між сигналами Qt.
- **`modules/nuclei/scanner.py` → прапорці `-jsonl -silent`** — дають
  структурований JSON-вивід по одному рядку на знахідку, без банера й
  прогрес-бару, що й потрібно для парсингу наживо, рядок за рядком.
- **`modules/nuclei/parser.py` → `parse_line`** — повертає `None` для
  порожніх/нерозпізнаних рядків (наприклад, службових повідомлень
  nuclei, які іноді потрапляють у stdout); такі рядки `NucleiController`
  показує в журналі сторінки, а не рахує як знахідку.
- **`core/nuclei_controller.py`** — буферизує вивід процесу і ділить
  його на рядки (`_on_output`), бо `QProcess` може віддати дані шматками
  посеред рядка; кожен повний рядок одразу парситься, зберігається в
  БД і піднімається сигналом у UI. Після завершення процесу залишок
  буфера дообробляється, а повний JSONL-лог зберігається в
  `results/nuclei/`.
- **`config/settings.json` + `main.py` → `load_settings()`** — шляхи в
  конфігу відносні, а `main.py` перетворює їх на абсолютні від
  розташування самого файлу, щоб застосунок однаково працював
  незалежно від робочої директорії запуску.

## Nuclei: як це влаштовано

1. `ui/nuclei_page.py` — форма (ціль, профіль, чіпи severity, Start/Stop,
   лічильники, список карток-знахідок).
2. При натисканні **Start scan** сторінка кличе
   `core/nuclei_controller.NucleiController.start_scan(...)`.
3. Контролер будує команду через `modules/nuclei/scanner.build_command`
   (`nuclei -target ... -tags ... -severity ... -jsonl -silent`) і
   запускає її через `core/process_manager.ProcessManager`.
4. Вивід nuclei парситься рядок за рядком через
   `modules/nuclei/parser.parse_line` (кожен рядок — один JSON-об'єкт
   завдяки `-jsonl`). Кожна знахідка одразу:
   - зберігається в SQLite (`database/database.py`, таблиця `findings`);
   - додається карткою на сторінку (`FindingCard`);
   - оновлює лічильники Findings/High/Critical.
5. Після завершення процесу повний JSONL-лог зберігається у
   `results/nuclei/scan_<id>_<час>.jsonl`, а сам скан позначається
   завершеним у таблиці `scans`.

## Профілі сканування (`modules/nuclei/profiles.py`)

| Профіль | Теги шаблонів | Типове використання |
|---|---|---|
| Basic Web Audit | cve, exposure, misconfiguration, tech | швидка перевірка веб-цілі |
| Full CVE Scan | cve | повний прогін по відомих CVE |
| Exposed Panels & Secrets | panel, default-login, exposure, token | пошук відкритих панелей і витоків |
| Custom | — | власні шаблони через `templates_dir` у `config/settings.json` |

Новий профіль додається одним записом у словнику `PROFILES` — UI і
контролер підхоплюють його автоматично.
