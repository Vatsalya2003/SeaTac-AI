# Legacy setup: the previous cohort's chatbot (`AIplane`)

> **Legacy, kept for reference.** These are the previous cohort's setup steps (Team 6, Spring 2026). They were moved here from the README's Quick start on 2026-12-09.
>
> They run the inherited chatbot in **legacy mode**: the AI writes SQL on the old one-day sample (`AIplane`, 725 flights) and connects as `DB_USER`. The team kept this mode unchanged as the "before" baseline.
>
> **For the current system** (templates mode on the `seatac` database), follow the [README Quick start](../../README.md#quick-start).

Start each block from the `SeaTac-AI` folder.

**1. Load the old sample database (`AIplane`)**

The dump creates `AIplane` and replaces its 3 tables, so it overwrites any existing copy.

```bash
mysql -u root -p -e "source src/database/data/AIplane.sql"
```

Check that the counts are **16, 725 and 7,995**:

```bash
mysql -u root -p -e "USE AIplane; SELECT COUNT(*) FROM aircraft_type; SELECT COUNT(*) FROM flight; SELECT COUNT(*) FROM flight_event;"
```

**2. Set up and start the backend in legacy mode**

In `src/backend/.env` (copy `src/backend/.env.example`), set:
- `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`. The old steps left out `LLM_PROVIDER`, so a Gemini key alone left the AI switched off.
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`
- `DB_NAME=AIplane`

Leave `QUERY_MODE` unset.

```bash
cd src/backend
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app_optimized:app --reload --port 8000     # no QUERY_MODE = legacy mode
```

Then check http://localhost:8000/api/health. The startup log says `Query mode: legacy`.

**3. Start the frontend** (a second terminal)

```bash
cd src/frontend && npm install && npm run dev      # open http://localhost:3000
```

**Related:**
- The legacy chatbot's known accuracy issues: [DEVELOPER_GUIDE.md §6](../DEVELOPER_GUIDE.md#6-known-issues)
- Running it on the Port's new data (`AIplane_v2`) for the baseline test: [SETUP_GUIDE.md, Step 7](../SETUP_GUIDE.md#step-7-baseline-testing-old-chatbot-on-the-new-data)
- The old database's tables: [DB_SCHEMA_TEAM6.md](DB_SCHEMA_TEAM6.md)
