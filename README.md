# SeaTac AI

> A natural-language assistant that answers airport operations questions from Seattle-Tacoma International Airport (SEA) airfield data.

**Industry partner:** Port of Seattle, Aviation Operations
**Program:** Northeastern University, Experience Expo, Fall 2026 (Team 2)
**Faculty advisor:** Prof. David Fannin

---

## Overview

SeaTac has limited space to grow, so the Port relies on data to run its runways, taxiways and gates efficiently. Airport leaders often need quick answers, such as how long aircraft take to taxi or which hours are busiest. Today, getting those answers means asking IT or business intelligence staff to write queries and build reports.

This project lets leaders ask those questions in plain English. The goal for this term is **trust**: every answer must either be correct, with the definition and sample size it used, or clearly explain why the data can’t answer the question.

## Current status (December 2026)

| Area | Status |
|---|---|
| Chatbot (web app + API) | **Templates mode** (the default) is the current system. Gemini (`gemini-3.6-flash`) only decides which of the Port’s 10 questions was asked. A tested SQL query then answers it as the read-only user `seatac_reader`, and the answer states the definition and sample size. If Gemini is unavailable, a keyword match picks the question. Other questions fall back to views mode (AI-written SQL on the `seatac` views, checked before it runs) and are labelled as AI-generated |
| Database (`seatac`) | Built from the Port’s updated export: 1,061 flight legs on 2025-08-08 (525 arrivals, 535 departures, 1 missed approach), with a raw table, a clean `flights` table, `aircraft_types` and 10 views |
| Question definitions | Confirmed by the Port for all 10 questions. Q3 (hatched-area boundary), Q7 (section-entry time, approximated) and Q10 (counting the one take-off with no runway) are marked provisional until the Port confirms them |
| Accuracy | All 10 answers match the team’s hand-calculated expected answers (Q7 and Q10 follow the team rules of 2026-11-14; see [STAGE2_CHANGES.md](docs/STAGE2_CHANGES.md)). The 20 expected-answer wordings (2 per question), asked 3 times each on 2026-12-09, gave 60 correct answers out of 60 |
| Tests | Database: 99 passed, 1 skipped on purpose. Backend: 203 passed. Neither suite calls an AI API. Commands: [Reproduce our results](#reproduce-our-results) |
| Legacy mode | The previous cohort’s chatbot (AI-written SQL on Team 6’s table layout, filled from the Port’s current export as `AIplane_v2`) is kept unchanged as the “before” baseline. Its setup is in [docs/legacy/LEGACY_SETUP.md](docs/legacy/LEGACY_SETUP.md) |
| Known limitations and next steps | [HANDOFF.md](HANDOFF.md) |

## The Port’s 10 priority questions

| # | Question |
|---|---|
| Q1 | Taxi-in time by aircraft type |
| Q2 | Taxi-out time by hour |
| Q3 | Movement area occupancy |
| Q4 | Runway occupancy time |
| Q5 | Takeoff (wheels-up) delay |
| Q6 | Taxi times by weight class |
| Q7 | Taxiway usage |
| Q8 | Wheels-down to parking time |
| Q9 | Runway activity |
| Q10 | Peak hours (historical only) |

The definition of each question is in [`src/database/metric_rules.yaml`](src/database/metric_rules.yaml) and [`docs/DB_SCHEMA.md`](docs/DB_SCHEMA.md).

## How it works

1. The user types a question in the web app.
2. **Gemini only decides which of the Port’s 10 questions it is.** If Gemini is busy or over its limit, a keyword match decides.
3. The backend runs that question’s **tested SQL query** on the `seatac` metric views, logged in as the read-only user `seatac_reader`. The views have the Port’s definitions and exclusion rules built in.
4. **Code, not the AI, writes the answer** from the result: the number, the definition used, how many flights were included or excluded, and whether the Port has confirmed the rule. The app shows it with a **Verified answer** badge, a table and a chart.

Questions outside the 10 fall back to **views mode**: the AI writes SQL on the same views, the backend checks it before it runs (a single SELECT on the approved views only), and the answer is labelled **AI-generated, not yet verified**. Details: [docs/DEVELOPER_GUIDE.md §3](docs/DEVELOPER_GUIDE.md) and [docs/STAGE2_CHANGES.md](docs/STAGE2_CHANGES.md).

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Chart.js |
| Backend | Python 3.12, FastAPI |
| Database | MySQL 8 (`seatac`; `AIplane_v2` for legacy mode and its test) |
| Data loading | pandas, openpyxl, PyMySQL |
| AI | Google Gemini (`gemini-3.6-flash`) by default; Anthropic Claude optional (`LLM_PROVIDER=claude`) |

The Electron desktop wrapper from Fall 2025 is still in `src/electron/` but can’t be built or run.

## Repository structure

```
SeaTac-AI/
├── HANDOFF.md                Known limitations and next steps: start here if you’re taking the project over
├── AI_USE.md                 How AI tools were used, and how we verified the output
├── LICENSE
├── README.md
├── scripts/
│   └── run_benchmark.py      Asks the running app the 20 test wordings and checks every answer
├── docs/
│   ├── SETUP_GUIDE.md        Step-by-step setup, tests, troubleshooting
│   ├── DEVELOPER_GUIDE.md    How the code works, known issues
│   ├── DB_GUIDE.md           Start here for the database: layers, views, rules, how to contribute
│   ├── DB_SCHEMA.md          The database: tables, views, keys, checks
│   ├── CLIENT_CONFIRMED_RULES.md  The Port’s confirmed calculation rules for the 10 questions
│   ├── STAGE2_CHANGES.md     How templates mode was built, and the decisions made
│   ├── DATA_CHANGES.md       Team 6’s old sample vs the Port’s updated data
│   ├── TECH_STACK.md         Technologies and versions
│   ├── PROJECT_SUMMARY.md    Background and history
│   ├── seatac_schema.sql     Structure-only schema export (no data), for ER diagram tools
│   ├── diagrams/             Database diagrams (seatac, AIplane_v2)
│   ├── validation/           The team’s answer key for the 10 questions, and the baseline test summary
│   ├── PROPOSAL_FACT_CHECK.md  Fact check of the project plan (October 2026)
│   ├── SeaTac-AI_Project_Plan_V3.pdf
│   └── legacy/               The previous cohorts’ versions: old setup steps, schema doc, READMEs, query examples, setup.sh
└── src/
    ├── backend/              FastAPI chatbot: app_optimized.py (the server), templates.py, intent.py, views_mode.py, tests/
    ├── frontend/             React web app
    ├── database/
    │   ├── data/             Layouts only, no rows: AIplane_schema.sql (Team 6’s tables), field_mapping_columns.csv
    │   ├── scripts/          load_aerobahn.py, check_seatac.py, create_reader.py, build_aiplane_v2.py
    │   ├── tests/            Automated tests for the seatac database (pytest -q)
    │   ├── sql/              seatac_views.sql (the metric views), question_queries.sql (the 10 questions)
    │   ├── metric_rules.yaml Definitions for the 10 questions
    │   └── requirements.txt
    └── electron/             Fall 2025 desktop wrapper (not runnable)
```

New to the database? Start with [docs/DB_GUIDE.md](docs/DB_GUIDE.md), then [docs/DB_SCHEMA.md](docs/DB_SCHEMA.md) for the full column reference.

## Quick start

**You need:**
- MySQL 8.0+, Python 3.11 or 3.12, and Node 18+
- a free Gemini API key: create one at https://aistudio.google.com (Get API key)
- the Port’s export `August_8_and_9_2025_Anonymized.xlsx`, which is private and not in this repo

Windows commands, more detail and troubleshooting are in [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md). Start each block below from the `SeaTac-AI` folder.

**1. Get the code, create a MySQL account for the project, and create the settings file**

```bash
git clone https://github.com/Vatsalya2003/SeaTac-AI.git && cd SeaTac-AI
cp src/backend/.env.example src/backend/.env
```

Create the project’s MySQL account once, logged in as root (`mysql -u root -p`), with your own password. The setup scripts and tests use it instead of root:

```sql
CREATE USER 'seatac_admin'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT ALL PRIVILEGES ON `seatac`.* TO 'seatac_admin'@'localhost' WITH GRANT OPTION;
GRANT ALL PRIVILEGES ON `AIplane_v2`.* TO 'seatac_admin'@'localhost';
GRANT CREATE USER ON *.* TO 'seatac_admin'@'localhost';
```

Then edit `src/backend/.env` (every setting is explained in the file):
- **`GEMINI_API_KEY`:** your key. Gemini is the default provider.
- **`DB_USER` / `DB_PASSWORD`:** `seatac_admin` and the password you just chose.
- **`SEATAC_READER_PASSWORD`:** pick a strong password for the chatbot’s read-only login, `seatac_reader`.

**2. Build the `seatac` database and the read-only user**

```bash
cd src/database
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cd scripts
python load_aerobahn.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx   # drops and rebuilds `seatac` only
python check_seatac.py      # expect 1,061 legs: 525 arrivals, 535 departures, 1 missed approach
python create_reader.py     # creates seatac_reader: SELECT on the seatac views only
deactivate && cd ../../..   # back to the SeaTac-AI folder
```

The scripts read `DB_*` and `SEATAC_READER_PASSWORD` from `src/backend/.env`.

**3. Start the backend** (keep this terminal open)

```bash
cd src/backend
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app_optimized:app --host 127.0.0.1 --port 8000
```

Templates mode is the default. The startup log should say `Query mode: templates`. Then open http://localhost:8000/api/health:
- **Ready:** `"status":"healthy"` and `"database_status":"online"`.
- **Gemini key missing:** `"status":"degraded"` with `"llm_status":"not configured"`. The 10 questions still work when the keyword match recognises the wording; anything else can’t be answered until the key is set.

In templates mode the backend always connects as `seatac_reader`, whatever `DB_USER` says. It listens on this computer only (`127.0.0.1`) and accepts browser requests only from `ALLOWED_ORIGINS` (default `http://localhost:3000`).

**4. Start the frontend** (a second terminal)

```bash
cd src/frontend && npm install && npm run dev      # open http://localhost:3000
```

The previous cohort’s chatbot (legacy mode) has its own steps in [docs/legacy/LEGACY_SETUP.md](docs/legacy/LEGACY_SETUP.md).

## Reproduce our results

**Tests** (no AI calls). The database tests rebuild `seatac` from the export and reset `seatac_reader`; one backend test runs the old chatbot on `AIplane_v2`, so build that first.

```bash
cd src/database && source venv/bin/activate
SEATAC_DATA_FILE=/path/to/August_8_and_9_2025_Anonymized.xlsx python -m pytest -q      # expect 99 passed, 1 skipped
python scripts/build_aiplane_v2.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx
deactivate && cd ../..

cd src/backend && source venv/bin/activate
PYTHONUTF8=1 python -m pytest -q                                                          # expect 203 passed
deactivate && cd ../..
```

**Benchmark.** With the backend running (Quick start step 3), this asks the app the 20 test wordings (2 per question) and checks every answer against the team’s hand-calculated expected answers. It needs no API key; the backend uses its own.

```bash
src/backend/venv/bin/python scripts/run_benchmark.py --url http://127.0.0.1:8000 --out ~/seatac_benchmark --runs 3
```

It writes each response, a per-case results file and `summary.txt` to `--out`, and exits with 0 only if every answer matched. Our result on 2026-12-09, with the same checks: **60 of 60 answers matched over 3 runs**, identical in every run. Gemini picked the question 27 times, all correctly, before hitting its free-tier limit (20 requests a day per model); the keyword match picked the other 33.

**Answer key and baseline:**
- [`docs/validation/TEN_GROUND_TRUTH_ANSWERS.md`](docs/validation/TEN_GROUND_TRUTH_ANSWERS.md): the team’s hand-calculated answers to the 10 questions. The expected values in the tests and the benchmark come from it.
- [`docs/validation/Baseline_Test_Summary.pdf`](docs/validation/Baseline_Test_Summary.pdf): the previous cohort’s chatbot (legacy mode) on the 20 test wordings.
  October 22 snapshot of the baseline run; the items marked Pending or Not yet run were completed later. See the [Dec 9 benchmark](#reproduce-our-results).

## Data

**No Port flight records are in this repo:** no export, no database dump and no record-level extract. What is committed is structure and results: table layouts and column names (`docs/seatac_schema.sql`, `src/database/data/`), the SQL and code, and summary numbers such as averages and counts. Call signs in the docs are written as labels (`Flight A`, `Flight B`, …). Only one database test, `src/database/tests/test_04_edge_cases.py`, contains two real call signs (already anonymized by the Port), because it looks those flights up in the data.

The Port’s export contains real aircraft tail numbers and transponder codes, so it is shared privately within the team. Never commit it, or any dump of the `seatac` or `AIplane_v2` databases. `.gitignore` blocks the usual file names. Team 6’s `AIplane.sql` dump and `field_mapping.xlsx` extract held Port flight records and were removed in December 2026.

## Known issues

The current system’s known limitations and next steps are in [HANDOFF.md](HANDOFF.md). The inherited (legacy) chatbot’s accuracy issues, which this term’s work addresses, are listed in [docs/DEVELOPER_GUIDE.md §6](docs/DEVELOPER_GUIDE.md#6-known-issues).

---

## Project history

This is the third generation of the project. Each cohort built on the one before.

### Fall 2025: AIport

- **Team:** Aurora Ouyang, Anqi Yu, Dora Ren, Yuwei Ma, Xiaoya Wang
- **Built:** a desktop app (Electron + React + Flask) using Google Gemini to turn questions into SQL over a MySQL sample of one operating day.
- **Key decisions:**
  - pivoted from BI dashboards to a chatbot, after the client asked for “answers, not dashboards”
  - narrowed the scope to the Port’s 10 priority questions
  - used Gemini’s free tier because the API budget was $0

### Spring 2026: Team 6

- **Team:** Abhishek Ghaisas, Nishant Kumar, Ishan Chaudhary, Zhiqi Zhang
- **Built:** moved the backend from Flask to FastAPI and deployed the React app as a web app on Railway.
- **AI approach:**
  - tried LangChain and Gemini, then a fine-tuned CodeLlama-7B model on Modal (now switched off)
  - the final version uses Claude to write the SQL directly
- **Deployment:** the app was hosted on Railway. That deployment is no longer live.
- **Reported results:** the previous README reported 91% query accuracy. The repository has no test set or evaluation script, so this figure couldn’t be verified.

### Fall 2026: Team 2 (current)

- **Starting point:** forked from Team 6’s repository and documented the inherited code and data (see [docs/](docs/)).
- **Definitions:** the Port confirmed definitions for the 10 priority questions (Q3 and Q7 details still pending).
- **New data:** the Port provided an updated, more complete export (1,061 flight legs vs 725 in the old sample). We built a new database around it, with the definitions in metric views.
- **This term’s focus:** answer accuracy, honest limits when data is missing, and a measured before/after comparison.

## Team (Fall 2026)

Vatsalya Dabhi, Yani Hu, Jinghan Liang, Tianqing Mao, Shamali Pachpande, Hanyu Xu, Luwei Yang

## Acknowledgments

- **Port of Seattle:** Samer Tirhi (Technology Manager, Aviation Operations) and Samad Aidane (Senior IT Project Manager), for the data, definitions and guidance
- **Northeastern University:** Prof. David Fannin and the Experience Expo instructors
- **Previous cohorts:** the Fall 2025 and Spring 2026 teams, whose work this project builds on

## License

- **Code:** Apache 2.0 (see [LICENSE](LICENSE))
- **Data:** proprietary to the Port of Seattle
