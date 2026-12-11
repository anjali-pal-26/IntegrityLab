<div align="center">

# 🛡️ IntegrityLab — File Integrity Checker

**A File Integrity Monitoring (FIM) tool that detects added, modified and deleted files using SHA-256 hashing, with real-time monitoring, severity-rated alerts and a web dashboard.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Watchdog](https://img.shields.io/badge/Watchdog-Real--time-orange)
![Pytest](https://img.shields.io/badge/Tests-4%20passed-brightgreen?logo=pytest&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![License](https://img.shields.io/badge/License-MIT-blue)

<img src="screenshots/dashboard.png" alt="IntegrityLab dashboard" width="900">

</div>

---

## 📑 Table of Contents

1. [About the Project](#-about-the-project)
2. [Why File Integrity Monitoring Matters](#-why-file-integrity-monitoring-matters)
3. [Features](#-features)
4. [Screenshots](#-screenshots)
5. [Tech Stack](#-tech-stack)
6. [How It Works](#-how-it-works)
7. [Project Structure](#-project-structure)
8. [Installation](#-installation)
9. [Usage](#-usage)
10. [Attack Simulation Demo](#-attack-simulation-demo)
11. [Folders Worth Monitoring](#-folders-worth-monitoring)
12. [Severity Rules](#-severity-rules)
13. [Database Design](#-database-design)
14. [Testing](#-testing)
15. [MITRE ATT&CK Mapping](#-mitre-attck-mapping)
16. [Troubleshooting](#-troubleshooting)
17. [Future Enhancements](#-future-enhancements)
18. [What I Learned](#-what-i-learned)
19. [Author](#-author)
20. [License](#-license)

---

## 📖 About the Project

**IntegrityLab** is a File Integrity Monitoring tool built from a **SOC (Security Operations Center) analyst's perspective**.

It works like a security guard who photographs a room and later compares a new photo with the old one:

| Idea | In IntegrityLab |
| --- | --- |
| 📸 First photo | **Baseline** — the SHA-256 fingerprint of every file in a trusted state |
| 📸 Second photo | **Scan** — the fingerprints taken again later |
| 🚨 Alarm | **Alert** — any file that was **ADDED**, **MODIFIED** or **DELETED** |

If even **one byte** of a file changes, its SHA-256 hash changes completely, so tampering cannot hide behind the same file name, size or date.

---

## 🔐 Why File Integrity Monitoring Matters

After attackers get into a system, they almost always **change files**:

- drop malware or scripts (`.exe`, `.bat`, `.ps1`)
- edit configuration files to weaken security
- modify the `hosts` file to redirect users to fake sites
- add programs to **Startup** folders for persistence
- delete logs and evidence

FIM is a core detection control used in real SOCs (**Wazuh / OSSEC syscheck, Tripwire, Sysmon**) and is required by compliance standards such as **PCI-DSS requirement 11.5**.

---

## ✨ Features

| # | Feature | Description |
| --- | --- | --- |
| 1 | **Baseline creation** | Hashes every file in any folder and saves the trusted state to `baseline.json` |
| 2 | **On-demand scanning** | Re-hashes the folder and compares it against the baseline |
| 3 | **Change detection** | Classifies each change as `ADDED`, `MODIFIED` or `DELETED` |
| 4 | **Severity rating** | `High` / `Medium` / `Low` based on file type and change type |
| 5 | **Real-time monitoring** | Detects changes within ~1 second using OS file-system events (`watchdog`) |
| 6 | **Alert history** | Every scan and alert is stored in a SQLite database |
| 7 | **Web dashboard** | Flask UI with alert counters, scan history, severity filters |
| 8 | **CSV export** | Download all alerts for reporting or SIEM import |
| 9 | **Command-line interface** | `baseline`, `scan` and `monitor` commands; `scan` returns exit code `1` when changes are found (script-friendly) |
| 10 | **Smart exclusions** | Ignores noisy files (`.tmp`, `.log`, `.swp`) and folders (`venv`, `.git`, `__pycache__`) |
| 11 | **Large-file safe** | Reads files in 64 KB chunks, so even multi-GB files never load fully into memory |
| 12 | **Locked-file safe** | Skips files that Windows has locked instead of crashing |
| 13 | **Unit tested** | Automated `pytest` tests for hashing, detection and severity logic |

---

## 📸 Screenshots

### Web dashboard
Alert counters, baseline creation, one-click scanning, scan history and latest alerts.

<img src="screenshots/dashboard.png" alt="Dashboard" width="900">

### Scan result
Each changed file with its severity, change type and old vs new hash.

<img src="screenshots/scan-result.png" alt="Scan result page" width="900">

### High-severity alerts only
Filter alerts by severity to triage the most dangerous changes first.

<img src="screenshots/alerts-high.png" alt="High severity alerts" width="900">

### All alerts
Complete alert history from manual scans and the real-time monitor.

<img src="screenshots/alerts-all.png" alt="All alerts" width="900">

### Command line: baseline and scan
<img src="screenshots/cli-scan.png" alt="CLI scan output" width="750">

### Real-time monitoring
Changes are reported within about a second. A rename appears as `DELETED` + `ADDED`.

<img src="screenshots/realtime-monitor.png" alt="Real-time monitor" width="750">

### Running on Windows in VS Code
<img src="screenshots/windows-vscode-scan.png" alt="Running on Windows in VS Code" width="750">

### Unit tests
<img src="screenshots/tests.png" alt="Pytest results" width="750">

---

## 🧰 Tech Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Language | **Python 3.10+** | Core logic |
| Hashing | **hashlib** (SHA-256) — built in | File fingerprints |
| Real-time events | **watchdog** | Listens for file create / modify / delete / move events |
| Web framework | **Flask** | Dashboard, routes, CSV export |
| Templates | **Jinja2** (comes with Flask) | HTML pages |
| Database | **SQLite** via `sqlite3` — built in | Scan and alert history |
| Baseline storage | **JSON** | Human-readable trusted snapshot |
| Front end | **HTML5 + CSS3** | Dark SOC-style dashboard |
| CLI | **argparse** — built in | Terminal commands |
| Testing | **pytest** | Unit tests |
| Editor / OS | **VS Code on Windows** | Development environment |

---

## ⚙️ How It Works

```mermaid
flowchart LR
    A[Baseline<br/>trusted hashes] --> B[Scan<br/>on demand]
    A --> C[Monitor<br/>real time]
    B --> D[Compare<br/>vs baseline]
    C --> D
    D --> E[Severity<br/>High / Medium / Low]
    E --> F[Alert<br/>SQLite + Dashboard + CSV]
```

**Step by step:**

1. **Hash** — each file is read in 64 KB chunks and passed through SHA-256.
2. **Baseline** — the relative path, hash, size and modified time of every file are saved to `data/baseline.json`.
3. **Snapshot** — during a scan, the same information is collected again.
4. **Compare** — three simple rules:

| Situation | Result |
| --- | --- |
| File in new snapshot but not in baseline | `ADDED` |
| File in both, hashes differ | `MODIFIED` |
| File in baseline but not in new snapshot | `DELETED` |
| File in both, hashes equal | ✅ No alert |

5. **Rate** — each change gets a severity (see [Severity Rules](#-severity-rules)).
6. **Store and show** — results are saved to SQLite and shown in the terminal and dashboard.

**Example — one character changes the whole hash:**
```
"hello"  -> 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
"hello!" -> ce06092fb948d9ffac7d1a376e404b26b7575bcc11ee05a4615fef4fec3a308b
```

---

## 📁 Project Structure

```
IntegrityLab/
├── app.py                  # Flask web dashboard (routes + CSV export)
├── cli.py                  # Command-line interface: baseline / scan / monitor
├── config.py               # Paths, hash settings, exclusions, critical file types
├── requirements.txt        # Python dependencies
├── fim/
│   ├── __init__.py
│   ├── hasher.py           # SHA-256 hashing in 64 KB chunks
│   ├── baseline.py         # Walk folder, build snapshot, save/load baseline
│   ├── scanner.py          # Compare snapshots + severity rating
│   ├── database.py         # SQLite: scans and alerts tables
│   └── monitor.py          # Real-time watcher using watchdog
├── templates/
│   ├── base.html           # Shared layout + navigation
│   ├── index.html          # Dashboard
│   ├── scan.html           # Single scan result
│   ├── alerts.html         # All alerts with severity filter
│   └── _alert_table.html   # Reusable alert table
├── static/
│   └── style.css           # Dark SOC-style theme
├── tests/
│   └── test_fim.py         # pytest unit tests
├── test_folder/            # Sample folder to practise on
│   ├── report.txt
│   ├── notes.txt
│   └── config/settings.ini
├── screenshots/            # Images used in this README
└── data/                   # Created automatically (baseline.json, fim.db) — not committed
```

---

## 🚀 Installation

**Requirements:** Python 3.10 or newer, Git.

```bash
# 1. Clone the repository
git clone https://github.com/anjali-pal-26/IntegrityLab.git
cd IntegrityLab

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 4. Install dependencies
pip install -r requirements.txt
```

> **Windows PowerShell tip:** if `activate` is blocked, run once:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

---

## 🖥️ Usage

### Option A — Command line

```bash
# Create a baseline of the sample folder
python cli.py baseline

# Or of any folder you choose
python cli.py baseline "C:\Users\<you>\Downloads"

# Compare the folder with the baseline
python cli.py scan

# Watch the folder in real time (Ctrl+C to stop)
python cli.py monitor
```

### Option B — Web dashboard

```bash
python app.py
```

Then open **http://127.0.0.1:5000**.

| Page | URL | What it shows |
| --- | --- | --- |
| Dashboard | `http://127.0.0.1:5000/` | Counters, create baseline, scan now, recent scans and alerts |
| Scan result | `http://127.0.0.1:5000/scan/<id>` | Changes found in one scan |
| All alerts | `http://127.0.0.1:5000/alerts` | Full alert history |
| High alerts | `http://127.0.0.1:5000/alerts?severity=High` | Only dangerous changes |
| CSV export | `http://127.0.0.1:5000/export/alerts.csv` | Downloads all alerts |

> Only **one folder** is monitored at a time. Creating a new baseline replaces the previous one.

---

## 🧪 Attack Simulation Demo

This simulates what an attacker does after gaining access, then shows IntegrityLab catching it.

```bash
python cli.py baseline
python cli.py scan          # -> 0 changes
```

Now act as the attacker inside `test_folder`:

| Attacker action | Example |
| --- | --- |
| Tamper with a config file | edit `config/settings.ini` |
| Edit a document | edit `notes.txt` |
| Delete evidence | delete `report.txt` |
| Drop a malicious script | create `virus.bat` |
| Drop a disguised payload | create `invoice.pdf.ps1` |
| Create a harmless file | create `todo.txt` |

```bash
python cli.py scan
```

```
Scan #2: 5 files, 6 changes
  [High  ] MODIFIED config/settings.ini
  [High  ] ADDED    invoice.pdf.ps1
  [High  ] ADDED    virus.bat
  [Medium] MODIFIED notes.txt
  [Medium] DELETED  report.txt
  [Low   ] ADDED    todo.txt
```

**Every attacker action was detected and prioritised.**

---

## 📂 Folders Worth Monitoring

| Folder (Windows) | Why |
| --- | --- |
| `C:\Windows\System32\drivers\etc` | Contains the `hosts` file — attackers edit it to redirect websites |
| `C:\Users\<you>\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup` | Programs here auto-start at login (malware persistence) |
| `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp` | Startup folder for all users |
| `C:\Users\<you>\Downloads` | Most malware arrives through downloads |
| `C:\Users\<you>\Desktop` / `Documents` | Personal files targeted by ransomware |

> **OneDrive note:** folders synced by OneDrive may raise extra alerts from background sync, and "online-only" files are downloaded when hashed.

---

## 🚦 Severity Rules

| Severity | When | Why |
| --- | --- | --- |
| 🔴 **High** | Any change to `.exe .dll .sys .bat .cmd .ps1 .vbs .js .py .ini .conf .cfg .config` | Executables, scripts and configs are the main tools of attackers |
| 🟠 **Medium** | Any other file `MODIFIED` or `DELETED` | Content changed or evidence removed |
| 🟢 **Low** | Any other file `ADDED` | New ordinary files are usually harmless |

Edit `CRITICAL_EXTENSIONS` in `config.py` to customise the rules.

---

## 🗄️ Database Design

```mermaid
erDiagram
    SCANS ||--o{ ALERTS : produces
    SCANS {
        int id PK
        text root
        text scanned_at
        text source
        int total_files
        int changes_count
    }
    ALERTS {
        int id PK
        int scan_id FK "NULL for real-time alerts"
        text path
        text change
        text severity
        text old_hash
        text new_hash
        text detected_at
    }
```

All SQL uses parameterised queries (`?` placeholders) to prevent SQL injection.

---

## ✅ Testing

```bash
python -m pytest -v tests
```

| Test | What it proves |
| --- | --- |
| `test_same_content_same_hash` | Identical content always gives the same hash |
| `test_one_char_changes_hash` | A single-character edit changes the hash |
| `test_detects_added_modified_deleted` | All three change types are detected; unchanged files raise no alert |
| `test_severity_rules` | Severity is assigned correctly |

Result: **4 passed**.

---

## 🎯 MITRE ATT&CK Mapping

| Technique | ID | How IntegrityLab helps |
| --- | --- | --- |
| Data Manipulation: Stored Data | T1565.001 | Detects modified files |
| Indicator Removal: File Deletion | T1070.004 | Detects deleted files |
| Masquerading | T1036 | Flags disguised files such as `invoice.pdf.ps1` as High |
| Boot or Logon Autostart: Startup Folder | T1547.001 | Monitor the Startup folders |
| Ingress Tool Transfer | T1105 | Detects new tools or scripts dropped on disk |

---

## 🛠️ Troubleshooting

| Problem | Fix |
| --- | --- |
| `No module named 'fim'` | Run commands from the project root folder |
| `No module named 'flask'` / `'watchdog'` | Activate the venv, then `pip install -r requirements.txt` |
| `No baseline found` | Run `python cli.py baseline` first |
| Alerts for `~$file` or temp files | Add the extension to `EXCLUDE_EXTENSIONS` in `config.py` |
| Constant alerts in OneDrive folders | Monitor a folder outside OneDrive |
| Port 5000 already in use | Change to `app.run(debug=True, port=5001)` in `app.py` |

---

## 🔮 Future Enhancements

- [ ] Sign `baseline.json` with HMAC so attackers cannot tamper with the baseline itself
- [ ] Email / Slack notifications for High alerts
- [ ] Scheduled scans with Windows Task Scheduler
- [ ] VirusTotal hash lookup for newly added executables
- [ ] Detect permission and ownership changes
- [ ] Monitor multiple folders at once
- [ ] Live monitor controlled from the dashboard
- [ ] JSON-lines log output for SIEM ingestion (Splunk / Wazuh)
- [ ] "Approve change" button to accept legitimate updates into the baseline

---

## 📚 What I Learned

- How cryptographic hashing (SHA-256) is used to prove file integrity
- Why MD5 and SHA-1 are no longer trusted (collision attacks)
- Designing baseline-and-compare detection logic
- Real-time event-driven monitoring with `watchdog`
- Building a Flask web app with Jinja2 templates
- Designing a SQLite schema and writing safe, parameterised SQL
- Triage thinking: assigning severity so analysts focus on the riskiest alerts first
- Mapping detections to MITRE ATT&CK techniques
- Writing unit tests with `pytest`

---

## 👩‍💻 Author

**Anjali Pal**
MCA student · aspiring SOC analyst / software developer

- GitHub: [@anjali-pal-26](https://github.com/anjali-pal-26)

Other security project: **PhishLab** — Phishing Email and Malware Analysis tool (Python / Flask).

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).

> ⚠️ **Disclaimer:** this tool is for educational purposes and for monitoring systems you own or are authorised to monitor.
