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
| Chatbot (web app + API) | **Templates mode** (`QUERY_MODE=templates`) is the current system. Gemini (`gemini-3.6-flash`) only decides which of the Port’s 10 questions was asked. A tested SQL query then answers it as the read-only user `seatac_reader`, and the answer states the definition and sample size. If Gemini is unavailable, a keyword match picks the question. Other questions fall back to views mode (AI-written SQL on the `seatac` views, checked before it runs) and are labelled as AI-generated |
| Database (`seatac`) | Built from the Port’s updated export: 1,061 flight legs on 2025-08-08 (525 arrivals, 535 departures, 1 missed approach), with a raw table, a clean `flights` table, `aircraft_types` and 10 views |
| Question definitions | Confirmed by the Port for all 10 questions. Q3 (hatched-area boundary), Q7 (section-entry time, approximated) and Q10 (counting the one take-off with no runway) are marked provisional until the Port confirms them |
| Accuracy | All 10 answers match the team’s hand-calculated expected answers (Q7 and Q10 follow the team rules of 2026-11-14; see [STAGE2_CHANGES.md](docs/STAGE2_CHANGES.md)). The 20 expected-answer wordings (2 per question), asked 3 times each on 2026-12-09, gave 60 correct answers out of 60 |
| Tests | Database: 99 passed, 1 skipped on purpose. Backend: 191 passed. Neither suite calls an AI API |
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

**Today:** the user types a question → the backend asks an LLM to write SQL → the SQL runs on MySQL → the LLM writes a short summary → the app shows text, a table and a chart.

**Planned for this term:** the chatbot will query only the new metric views, which have the Port’s definitions and exclusion rules built in. Each answer will state the definition used and how many flights were included or excluded.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Chart.js |
| Backend | Python 3.12, FastAPI |
| Database | MySQL 8 (`seatac`; `AIplane_v2` for legacy mode and its test) |
| Data loading | pandas, openpyxl, PyMySQL |
| LLM | Anthropic Claude (Gemini support in progress) |

The Electron desktop wrapper from Fall 2025 is still in `src/electron/` but can’t be built or run.

## Repository structure

```
SeaTac-AI/
├── AI_USE.md                 How AI tools were used, and how we verified the output
├── HANDOFF.md                Known limitations and next steps
├── LICENSE
├── README.md
├── docs/
│   ├── PROJECT_SUMMARY.md    Background and history
│   ├── TECH_STACK.md         Technologies and versions
│   ├── DB_GUIDE.md           Start here for the new database: layers, views, rules, how to contribute
│   ├── DB_SCHEMA.md          The new database: tables, views, keys, checks
│   ├── seatac_schema.sql     Structure-only schema export (no data), for ER diagram tools
│   ├── DATA_CHANGES.md       Old sample vs the Port’s updated data
│   ├── DEVELOPER_GUIDE.md    How the code works, known issues
│   ├── SETUP_GUIDE.md        Step-by-step local setup
│   ├── PROPOSAL_FACT_CHECK.md
│   ├── QUERY_EXAMPLES.md
│   ├── legacy/               The previous cohorts’ versions: old setup steps (LEGACY_SETUP.md), schema doc, READMEs, setup.sh
│   └── SeaTac-AI_Project_Plan_V3.pdf
└── src/
    ├── backend/              FastAPI chatbot (app_optimized.py is the live server)
    ├── frontend/             React web app
    ├── database/
    │   ├── data/             Layouts only, no rows: AIplane_schema.sql (Team 6’s tables), field_mapping_columns.csv
    │   ├── scripts/          load_aerobahn.py, check_seatac.py, build_aiplane_v2.py, create_reader.py
    │   ├── tests/            Automated tests for the seatac database (pytest -q)
    │   ├── sql/              seatac_views.sql (the metric views)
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

Windows commands and troubleshooting are in [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md). Start each block below from the `SeaTac-AI` folder.

**1. Get the code and create the settings file**

```bash
git clone https://github.com/Vatsalya2003/SeaTac-AI.git && cd SeaTac-AI
cp src/backend/.env.example src/backend/.env
```

Then edit `src/backend/.env`:
- **`LLM_PROVIDER=gemini`** and **`GEMINI_API_KEY=`** your key. Without `LLM_PROVIDER=gemini`, the backend looks for a Claude key instead and the AI is switched off.
- **`DB_USER` / `DB_PASSWORD`:** a MySQL account that can create databases. Only the loader and the tests use it.
- **`SEATAC_READER_PASSWORD`:** pick a strong password for the chatbot’s read-only login, `seatac_reader`.

**2. Build the `seatac` database (required) and the read-only user**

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

**3. Start the backend in templates mode** (keep this terminal open)

```bash
cd src/backend
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
QUERY_MODE=templates uvicorn app_optimized:app --port 8000
```

The startup log should say `Query mode: templates`. Then open http://localhost:8000/api/health:
- **Ready:** `"status":"healthy"` and `"database_status":"online"`.
- **Gemini key or `LLM_PROVIDER` missing:** `"status":"degraded"` with `"llm_status":"not configured"`. The 10 questions still work when the keyword match recognises the wording; anything else can’t be answered until the key is set.

In templates mode the backend always connects as `seatac_reader`, whatever `DB_USER` says.

**4. Start the frontend** (a second terminal)

```bash
cd src/frontend && npm install && npm run dev      # open http://localhost:3000
```

**Optional: run the tests** (no AI calls)

```bash
cd src/database && source venv/bin/activate
SEATAC_DATA_FILE=/path/to/August_8_and_9_2025_Anonymized.xlsx pytest -q   # expect 99 passed, 1 skipped (rebuilds `seatac`)
python scripts/build_aiplane_v2.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx   # old-layout copy for the legacy-mode test
```

```bash
cd src/backend && source venv/bin/activate
python -m pytest -q                                                        # expect 191 passed
```

`test_legacy_unchanged.py` runs the old chatbot on the database named by `DB_NAME` (`AIplane_v2` in `.env.example`). Without it, that one test fails with "is the legacy database loaded?".

The previous cohort’s chatbot (legacy mode) has its own steps in [docs/legacy/LEGACY_SETUP.md](docs/legacy/LEGACY_SETUP.md).

## Data

**No Port flight records are in this repo:** no export, no database dump and no record-level extract. What is committed is structure and results: table layouts and column names (`docs/seatac_schema.sql`, `src/database/data/`), the SQL and code, and summary numbers such as averages and counts. A few individual call signs, already anonymized by the Port, are quoted as examples in the docs; one database test and one exclusion rule in `metric_rules.yaml` need them.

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
