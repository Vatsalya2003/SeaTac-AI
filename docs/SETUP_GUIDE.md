# Setup Guide — run SeaTac AI on your laptop

> **Repo layout:** this copy lives in `docs/`. Code is under `src/` (`src/backend`, `src/frontend`, `src/database`).

> A step-by-step guide to run the current system locally: the chatbot in **templates mode** on the `seatac` database. It takes about 20 minutes. The short version is the [README Quick start](../README.md#quick-start).
> Background: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) · How the code works: [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) · Database: [DB_GUIDE.md](DB_GUIDE.md) · Known limitations: [HANDOFF.md](../HANDOFF.md)
>
> **Last checked on 2026-12-14** on macOS (Apple Silicon) with MySQL 8.4.8, Python 3.12 and Node 22, from a fresh copy on an empty MySQL server, with the project account from Step 2, every step through Step 9. That run had no AI key, so the keyword match picked the questions. Templates mode was also run on Windows 10 on 2026-11-13 (MySQL 8.0.41, Python 3.12, Git Bash). The Windows commands below are otherwise untested; if one is wrong, please fix it here.

---

## What you'll end up with

```
Browser  http://localhost:3000    ← React frontend   (src/frontend, npm run dev)
            │
            ▼
API      http://127.0.0.1:8000    ← Python backend   (src/backend/app_optimized.py, templates mode)
            │                │
            ▼                ▼
MySQL "seatac" views      Gemini API (picks which of the 10 questions was asked)
(read-only login seatac_reader)
```

Both servers listen on this computer only (`127.0.0.1` / `localhost`), not on the network.

---

## Step 0: Install the tools (one time)

| Tool | Version | macOS | Windows |
|---|---|---|---|
| **Git** | any | `xcode-select --install` | https://git-scm.com |
| **MySQL Server** | **8.0 or newer** (not MariaDB) | https://dev.mysql.com/downloads/mysql/ (installer) or `brew install mysql` | MySQL Installer from the same page. Choose "Server only" and remember the root password |
| **Python** | **3.11 or 3.12** | `brew install python@3.12` | https://python.org, and tick "Add to PATH" |
| **Node.js** | 18 or newer (22 tested) | `brew install node` | https://nodejs.org (LTS) |
| **Gemini API key** | — | Free: create one at https://aistudio.google.com (Get API key). Claude also works (paid, https://console.anthropic.com) | same |
| **The Port's export** | `August_8_and_9_2025_Anonymized.xlsx` | From the Port of Seattle (Aviation Operations). It is private and **not in this repo** | same |

> ⚠️ **Avoid Python 3.13 or 3.14.** The backend pins older packages (e.g. `fastapi 0.109.0`) that may not install on the newest Python. Check with `python3 --version`, and use `python3.12` explicitly below.

---

## Step 1: Get the code

```bash
git clone https://github.com/Vatsalya2003/SeaTac-AI.git
cd SeaTac-AI
```

Everything below uses the `main` branch, which `git clone` checks out. Start each block from the `SeaTac-AI` folder.

---

## Step 2: Start MySQL and create the project account

**2a. Start the MySQL server:**

| How you installed it | Start command |
|---|---|
| macOS official installer | `sudo /usr/local/mysql/support-files/mysql.server start`, or System Settings → MySQL → Start |
| macOS Homebrew | `brew services start mysql` |
| Windows | It usually starts automatically. If not, open Services → MySQL80 → Start |

Check that it's running: `mysqladmin -u root -p ping` should print `mysqld is alive`.

**2b. Create a MySQL account for the project** (one time). The setup scripts and tests use it; don't use root for them. Log in as root once (`mysql -u root -p`) and run, with your own password:

```sql
CREATE USER 'seatac_admin'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT ALL PRIVILEGES ON `seatac`.* TO 'seatac_admin'@'localhost' WITH GRANT OPTION;
GRANT ALL PRIVILEGES ON `AIplane_v2`.* TO 'seatac_admin'@'localhost';
GRANT CREATE USER ON *.* TO 'seatac_admin'@'localhost';
```

What each line allows: build and rebuild the `seatac` database and grant read access on its views; build `AIplane_v2` (only for legacy mode and its test); create the read-only login `seatac_reader`. The chatbot itself never uses this account in templates mode.

---

## Step 3: Create the settings file

```bash
cp src/backend/.env.example src/backend/.env
```

Edit `src/backend/.env` (each setting has a one-line explanation in the file):
- **`GEMINI_API_KEY`**: your key. `LLM_PROVIDER` is already `gemini`, the default. For Claude, set `LLM_PROVIDER=claude` and `CLAUDE_API_KEY`.
- **`DB_USER` / `DB_PASSWORD`**: the account from Step 2b (`seatac_admin` and its password).
- **`SEATAC_READER_PASSWORD`**: pick a strong password for the chatbot's read-only login. Step 4 creates `seatac_reader` with it.

> 🔒 **Never commit `.env`.** It holds your API key and passwords. `.gitignore` excludes `.env`, `venv/`, `node_modules/` and the Port data files, but run `git status` before every commit and make sure none of them is listed.

---

## Step 4: Load the Port's data (`seatac`) and create the read-only login

**4a. Put the export somewhere private:** outside the repo, or in the repo root, where `.gitignore` blocks `*Anonymized*.xlsx`. It contains real aircraft tail numbers and transponder codes: never commit it, or a database dump made from it.

**4b. Install the data-script packages** (a separate venv from the backend's):

```bash
cd src/database
python3.12 -m venv venv
source venv/bin/activate          # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**4c. Load, check, and create the read-only login** (the scripts read `DB_*` and `SEATAC_READER_PASSWORD` from `src/backend/.env`):

```bash
cd scripts
python load_aerobahn.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx
python check_seatac.py
python create_reader.py
deactivate && cd ../../..
```

- `load_aerobahn.py` drops and rebuilds the `seatac` database only. It takes under a minute and prints ``Loaded into `seatac`: raw_flight_details 1061, flights 1061, aircraft_types 16``, followed by a few aircraft types whose details differ between rows and the value it used (expected).
- `check_seatac.py` should show 1,061 legs (525 arrivals, 535 departures, 1 missed approach), `duplicate (flight_info_id, operation) pairs = 0`, every `sea_date` = 2025-08-08, and every view in `metric_rules.yaml` marked `exists`. Section 6 says `skipped` unless you have Team 6's old `AIplane` database; that's expected. It prints counts and exclusions only, never metric averages.
- `create_reader.py` prints `seatac_reader@localhost: SELECT on 10 views in seatac, nothing else`.

| Problem | Fix |
|---|---|
| `give --file or set SEATAC_DATA_FILE` | Pass the file path |
| `Missing expected columns: [...]` | It's a different export version; check what changed before changing the loader |
| `No space left on device` | Free disk space; MySQL needs room to create the database |
| `Access denied for user 'seatac_admin'` | Check `DB_USER` / `DB_PASSWORD` in `src/backend/.env`, and the grants in Step 2b |

---

## Step 5: Start the backend

**macOS / Linux / Git Bash:**

```bash
cd src/backend
python3.12 -m venv venv
source venv/bin/activate          # Git Bash on Windows: source venv/Scripts/activate
pip install -r requirements.txt
uvicorn app_optimized:app --host 127.0.0.1 --port 8000
```

**Windows (PowerShell):**

```powershell
cd src\backend
py -3.12 -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app_optimized:app --host 127.0.0.1 --port 8000
```

Templates mode is the default, so `QUERY_MODE` isn't needed. The startup log should say `LLM provider: gemini ✅` and `Query mode: templates`. In templates mode the backend logs in as `seatac_reader` only, never as `DB_USER`, and stops with a clear message if that login fails.

**Check it:** open http://localhost:8000/api/health. You should see:

```json
{"status":"healthy","model":"gemini-3.6-flash","modal_enabled":false,"modal_endpoint":null,"claude_enabled":true,"database_status":"online","version":"8.0.0","llm_provider":"gemini","llm_status":"configured"}
```

- **`"status": "healthy"`** means an AI key is set and MySQL is connected. **`"degraded"`** means one of them is missing: check `llm_status` and `database_status`.
- **`"llm_status": "not configured"`** means the API key for `llm_provider` is missing. The 10 questions still work when the keyword match recognises the wording; other questions can't be answered. `claude_enabled` says the same under its old name; it's `true` for Gemini too.
- **`"model"`** is the model in use. `/api/health` doesn't call the AI, so it can't tell whether the key works or the model is still available: ask one question to check.

---

## Step 6: Start the frontend

Open a **second terminal**:

```bash
cd src/frontend
npm install
npm run dev
```

Open **http://localhost:3000** (use `localhost`, not `127.0.0.1`). The chat opens directly: there is no login (see [HANDOFF.md](../HANDOFF.md)). The backend accepts requests only from the addresses in `ALLOWED_ORIGINS` (default `http://localhost:3000`).

---

## Step 7: Try it

The AI only decides which of the Port's 10 questions you asked (1 AI call per question). A tested query then produces the answer, which shows a **Verified answer** badge, the definition and the sample size. If Gemini is busy or over its daily limit, a keyword match picks the question instead.

| Question | A correct answer shows |
|---|---|
| What is the average taxi-in time by aircraft type? | 16 groups: B738 14.53 min (81), B737 14.20 (9), A359 7.29 (3), Unknown 99.00 (1) |
| What is the average time from wheels-down to parking? | 12.20 min over 525 arrivals |
| What is the average takeoff delay compared to the scheduled takeoff time? | 25.71 min over 533 departures |
| What is the average runway occupancy time for arrivals and departures? | arrivals 25.69 s (521), departures 76.50 s (532) |
| How many takeoffs and landings did each runway have? | 34R busiest: 512 take-offs + 23 landings, 1 missed approach on 34L |

All 10 questions and their expected numbers are in the team's hand-calculated answer key, [`docs/validation/TEN_GROUND_TRUTH_ANSWERS.md`](validation/TEN_GROUND_TRUTH_ANSWERS.md), and in the comments of [`src/database/sql/question_queries.sql`](../src/database/sql/question_queries.sql) and in [`src/backend/tests/test_templates.py`](../src/backend/tests/test_templates.py). For Q7 and Q10 the team rules from 2026-11-14 apply ([STAGE2_CHANGES.md §4](STAGE2_CHANGES.md#4-decisions-we-made-and-why)).

**Other questions** fall back to views mode: the AI writes SQL on the `seatac` views, the backend checks it before it runs, and the answer is labelled **AI-generated, not yet verified**. Every answer is for 2025-08-08, the one day in the export (see [HANDOFF.md](../HANDOFF.md)).

---

## Step 8: Run the tests and the benchmark

None of the tests call an AI API. The commands are the same as the README's [Reproduce our results](../README.md#reproduce-our-results).

**Database tests** (they rebuild `seatac` from the export and reset `seatac_reader`):

```bash
cd src/database && source venv/bin/activate
SEATAC_DATA_FILE=/path/to/August_8_and_9_2025_Anonymized.xlsx python -m pytest -q      # expect 99 passed, 1 skipped
python scripts/build_aiplane_v2.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx  # needed by one backend test
deactivate && cd ../..
```

**Backend tests** (they need `seatac`, `seatac_reader`, and `AIplane_v2`, the database named by `DB_NAME`, for `test_legacy_unchanged.py`):

```bash
cd src/backend && source venv/bin/activate
PYTHONUTF8=1 python -m pytest -q                # expect 203 passed
deactivate && cd ../..
```

On Windows, `PYTHONUTF8=1` is required (PowerShell: `$env:PYTHONUTF8=1; python -m pytest -q`). Without it, `test_legacy_unchanged.py` fails reading emoji from `git show`.

**Benchmark** (the backend from Step 5 must be running): asks the 20 test wordings (2 per question) and checks every answer against the expected numbers.

```bash
src/backend/venv/bin/python scripts/run_benchmark.py --url http://127.0.0.1:8000 --out ~/seatac_benchmark --runs 3
```

Each run makes up to 20 Gemini requests, and the free tier allows 20 a day per model; after that the keyword match picks the question, and the answers are checked the same way.

---

## Step 9 (optional): Legacy mode and the baseline test

Legacy mode runs the **previous cohort's chatbot**, kept unchanged as the "before" baseline: the AI writes SQL on Team 6's table layout, and it runs as `DB_USER` with all of that account's rights. The backend prints a warning when it starts in this mode. Team 6's sample dump was removed from the repo in December 2026 (it held Port flight records), so legacy mode runs on `AIplane_v2`, the Port's export in Team 6's layout.

1. Build `AIplane_v2` (in the `src/database` venv): `python scripts/build_aiplane_v2.py --file /path/to/...xlsx`. It should print `aircraft_type 18 | flight 1061 | flight_event 11975`, then 3 `UNKNOWN_###` aircraft types covering 238 flights (expected). `.env.example` already sets `DB_NAME=AIplane_v2`.
2. Start the backend in legacy mode and save its output (it shows the SQL for each question):
   ```bash
   cd src/backend && source venv/bin/activate
   mkdir -p logs && QUERY_MODE=legacy PYTHONUNBUFFERED=1 uvicorn app_optimized:app --host 127.0.0.1 --port 8000 2>&1 | tee logs/baseline_backend.log
   ```
   Windows (PowerShell): `$env:QUERY_MODE="legacy"; $env:PYTHONUNBUFFERED=1; uvicorn app_optimized:app --host 127.0.0.1 --port 8000 2>&1 | Tee-Object logs\baseline_backend.log`

   `PYTHONUNBUFFERED=1` makes the printed SQL reach the log straight away. The `logs/` folder is git-ignored.
3. For the baseline test, type each question **exactly** as written in the test spreadsheet, including the ones the old chatbot gets wrong ("Can you…", "Explain…", questions with numbers): those failures are what is being measured. Its known issues are in [DEVELOPER_GUIDE.md §6](DEVELOPER_GUIDE.md#6-known-issues).

**The team's baseline results:** [`docs/validation/Baseline_Test_Summary.pdf`](validation/Baseline_Test_Summary.pdf). October 22 snapshot of the baseline run; the items marked Pending or Not yet run were completed later. See the [Dec 9 benchmark](../README.md#reproduce-our-results).

**Reading the log:** each question appears after `📥 Query:`, and the SQL it ran after `📋 EXECUTING SQL`. `FALLBACK: Pre-built SQL` or `SQL generation error` means the AI call failed and a fallback answered.

```bash
grep -nE "📥 Query|EXECUTING SQL|FALLBACK|SQL generation error|Success:|FAILED" logs/baseline_backend.log
```

---

## Every day after the first setup

```bash
# Terminal 1: MySQL must be running (Step 2a), then:
cd SeaTac-AI/src/backend && source venv/bin/activate      # Windows: venv\Scripts\Activate.ps1
uvicorn app_optimized:app --host 127.0.0.1 --port 8000

# Terminal 2
cd SeaTac-AI/src/frontend && npm run dev
```

Stop either server with **Ctrl + C**. If you edit `src/backend/.env`, restart the backend.

---

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `Can't connect to local MySQL server through socket` | MySQL isn't running. Go back to Step 2a |
| `Permission denied` when starting MySQL on macOS | You need `sudo` for the official installer's server (Step 2a) |
| Backend stops at startup: `QUERY_MODE=templates needs SEATAC_READER_PASSWORD` or `can't log in to MySQL as the read-only user` | `SEATAC_READER_PASSWORD` is missing from `.env`, or `seatac_reader` wasn't created with it. Run `create_reader.py` (Step 4c) |
| `/api/health` shows `"database_status": "offline"` | MySQL stopped after the backend started, or `seatac_reader`'s password changed. Restart the backend |
| `/api/health` shows `"llm_status": "not configured"`; the startup log says `NOT CONFIGURED (missing API key)` | `GEMINI_API_KEY` is missing or empty (or `CLAUDE_API_KEY` with `LLM_PROVIDER=claude`). Add it and restart the backend |
| Answers are slow, or the log shows a Gemini `503` (high demand) or `429 RESOURCE_EXHAUSTED` | Gemini is busy or the free tier's daily limit (20 requests per model) is used up. The 10 questions still work through the keyword match; wait, or use another key |
| Log shows `404 NOT_FOUND … no longer available` for the model | Google retired that model (`gemini-2.5-flash` was shut down on 2026-10-16). Set `GEMINI_MODEL=gemini-3.6-flash` in `.env`, or delete that line to use the default. Restart the backend |
| An answer has no "**Sample:** based on ..." line and is labelled AI-generated; the log shows `-> stage 1 (views mode)` | The question didn't match one of the 10 Port questions, so views mode (AI-written SQL) answered. Rephrase it closer to the 10 questions |
| Backend won't start: `ModuleNotFoundError: No module named 'google'` | Run `pip install -r requirements.txt` in the `src/backend` venv |
| `pip install` fails building `pydantic-core` | Your Python is too new. Recreate the venv with Python 3.12 (Step 5) |
| Frontend says "Cannot connect to backend at http://localhost:8000" | The backend isn't running, or it's on a different port. To point elsewhere, create `src/frontend/.env` with `VITE_API_URL=http://localhost:PORT` (see `src/frontend/.env.example`) and restart `npm run dev` |
| The browser console shows a CORS error | The page isn't on an address in `ALLOWED_ORIGINS`. Open http://localhost:3000, or add your address to `ALLOWED_ORIGINS` in `.env` and restart the backend |
| http://127.0.0.1:3000 doesn't load | The frontend listens on `localhost`; open http://localhost:3000 |
| `Address already in use` on port 8000 or 3000 | Another copy is running. macOS: `lsof -i :8000`, then `kill <PID>`. Windows: `netstat -ano \| findstr :8000`, then `taskkill /PID <PID> /F` |
| `Unknown collation: utf8mb4_0900_ai_ci` | You're on MariaDB or MySQL 5.x. Install MySQL 8+ |
| `test_legacy_unchanged.py` fails with "is the legacy database loaded?" | `AIplane_v2` doesn't exist. Build it (Step 8) |
| Tests fail with `UnicodeDecodeError: 'charmap' codec` on Windows | Run pytest with `PYTHONUTF8=1` (Step 8) |

## Things that look like setup steps but aren't

The previous cohorts' docs mentioned these. **Ignore them**:
- `npm install` / `npm run dev` **in the root folder**: there's no root `package.json`. The Electron desktop app from Fall 2025 can't run.
- Loading `src/database/data/AIplane.sql`: Team 6's dump was removed in December 2026. Only its table layout is kept (`AIplane_schema.sql`, no rows).
- `QUICK_START.md`, `MODAL_API_KEY`, the Railway deployment: these don't exist or aren't used.
