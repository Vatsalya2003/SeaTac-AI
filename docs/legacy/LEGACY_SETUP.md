# Legacy setup: the previous cohort's chatbot

> **Legacy, kept for reference.** These are the previous cohort's setup steps (Team 6, Spring 2026). They were moved here from the README's Quick start on 2026-12-09 and updated in December 2026.
>
> **Legacy mode** runs the inherited chatbot unchanged, as the "before" baseline: the AI writes SQL on Team 6's three-table layout, and that SQL runs as `DB_USER`, with all of that account's database rights (not as the read-only user). The backend prints a warning when it starts in this mode.
>
> Team 6's sample database dump (`AIplane.sql`, 725 flights) was removed from the repo in December 2026 because it held Port flight records. Legacy mode now runs on `AIplane_v2`: the Port's current export in Team 6's layout.
>
> **For the current system** (templates mode on the `seatac` database), follow the [README Quick start](../../README.md#quick-start).

Start each block from the `SeaTac-AI` folder.

**1. Do Steps 1 and 2 of the README Quick start.** That creates `src/backend/.env` and the database scripts' virtual environment. `.env.example` already sets `DB_NAME=AIplane_v2`.

**2. Build `AIplane_v2`** (it drops and rebuilds `AIplane_v2` only)

```bash
cd src/database && source venv/bin/activate
python scripts/build_aiplane_v2.py --file /path/to/August_8_and_9_2025_Anonymized.xlsx
deactivate && cd ../..
```

The first lines of its report should read `aircraft_type 18 | flight 1061 | flight_event 11975`.

**3. Start the backend in legacy mode**

```bash
cd src/backend && source venv/bin/activate
QUERY_MODE=legacy uvicorn app_optimized:app --host 127.0.0.1 --port 8000
```

The startup log says `Query mode: legacy (DB_NAME=AIplane_v2, ...)`, followed by a `WARNING` line. Then check http://localhost:8000/api/health.

**4. Start the frontend** (a second terminal), as in the README:

```bash
cd src/frontend && npm install && npm run dev      # open http://localhost:3000
```

**Related:**
- The legacy chatbot's known accuracy issues: [DEVELOPER_GUIDE.md §6](../DEVELOPER_GUIDE.md#6-known-issues)
- The baseline test (the old chatbot on the Port's new data): [SETUP_GUIDE.md, Step 7](../SETUP_GUIDE.md#step-7-baseline-testing-old-chatbot-on-the-new-data)
- The old database's tables: [DB_SCHEMA_TEAM6.md](DB_SCHEMA_TEAM6.md)
