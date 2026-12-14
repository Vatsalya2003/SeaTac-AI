# Handoff: SeaTac AI

For whoever takes the project over, at the Port of Seattle or in a future cohort.
- How to run it: [README Quick start](README.md#quick-start)
- How the code works: [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- What changed in Stage 2 and why: [docs/STAGE2_CHANGES.md](docs/STAGE2_CHANGES.md)

## Known limitations

| Limitation | What it means | Evidence |
|---|---|---|
| **Q3 and Q7 definitions are provisional** | Both depend on working assumptions the Port hasn't confirmed. Q3: which recorded locations fall inside the Port's hatched movement area. Q7: the export has no time for entering a taxiway section, so a proxy time picks the day. Their answers say "provisional" until the Port confirms. **Q10** is also marked provisional: it follows a team rule (it counts the one take-off with no runway) | `src/backend/templates.py:28-30`, `docs/DB_GUIDE.md` §11, `docs/STAGE2_CHANGES.md` §4 |
| **Questions outside the 10 use AI-written SQL** | The AI writes the SQL. A safety check allows only a single SELECT on the `seatac` views, and it runs as the read-only `seatac_reader`. The numbers are **not verified**: nobody checked them against an answer key. The answer is labelled "AI-generated, not yet verified" | `src/backend/views_mode.py:213` (`check_view_sql`), `src/backend/app_optimized.py:1054-1055`, `src/frontend/src/components/AnswerSource.tsx` |
| **The Gemini free tier allows 20 requests a day** per model (`gemini-3.6-flash`) | Each of the 10 questions uses one request (to pick the question); a question outside the 10 uses a second one to write the SQL. After 20, Gemini returns `429 RESOURCE_EXHAUSTED`: the 10 questions still work through the keyword match, but other questions can't be answered until the quota resets. A paid key, or `LLM_PROVIDER=claude` with a Claude key, removes the limit | Google's error during our benchmark on 2026-12-09: `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, limit 20 |
| **The API has no user login** | Anyone who can reach port 8000 can ask questions and use up the AI quota. The server binds to 127.0.0.1 and CORS allows only `ALLOWED_ORIGINS`, so it is safe on one machine only. Add authentication before putting it on a network or the internet | `src/backend/app_optimized.py` (`/api/query` and `/api/health` take no credentials) |
| **The frontend has no automated tests** | `src/frontend/package.json` has no test script and no test library. The backend and database have pytest suites | `src/frontend/package.json` (`scripts`) |
| **Legacy mode is still in the code, with full database rights** | `QUERY_MODE=legacy` runs the previous cohort's chatbot. The AI's SQL runs with no SELECT-only check, as `DB_USER` (the project account, which has all privileges on `AIplane_v2` and `seatac`). It prints a warning at startup. Use it only to reproduce the baseline test; it can be deleted once nobody needs that | `src/backend/app_optimized.py:71` (`LEGACY_MODE_WARNING`), `docs/DEVELOPER_GUIDE.md` §6 S1 |
| **The reporting day 2025-08-08 is hard-coded** | A new export for another day answers "No data" until the date becomes a setting | See below |

### The reporting day 2025-08-08 is hard-coded

The Port's export covers one operating day at SEA. That date is written into the code in three places:

| Where | What |
|---|---|
| `src/backend/templates.py:22` | `DEFAULT_DAY = "2025-08-08"`. The accepted days (`AVAILABLE_DAYS`, line 23) and the intent prompt (`intent.py:36`) are built from it |
| `src/backend/views_mode.py:35` and `:110-112` | The views-mode AI prompt says the data covers 2025-08-08 and tells the AI to filter on that day when the question gives no date |
| `src/database/sql/question_queries.sql` | Every query filters on `selection_date = '2025-08-08'` or `local_date = '2025-08-08'` |

**Effect:** if `seatac` is rebuilt from an export for another day, every answer says **"No data"** until the date becomes a setting:
- **Question with no date:** templates mode still queries 2025-08-08 and finds no rows.
- **Question naming the new date:** templates mode answers "No data for <date>" (`templates.py:278-280`).
- **Views mode:** the AI is told the wrong day, so it filters on 2025-08-08 too.

## Data issue for the Port to check

**One aircraft appears as both an arrival and a departure with the same IDs.** The two legs share the same Flight Info ID, call sign, registration, Mode S code and Target ID, so the departure may be a duplicate of the arrival. Both legs are counted today.

- **Effect on Q5 (take-off delay):** removing that departure would move the average from **25.71 min (533 flights) to 25.23 min (532 flights)**. Checked on 2026-12-14 against the `seatac` database.
- **Other answers:** the departure also appears, not excluded, in the taxi-out (Q2, Q6), movement-area (Q3) and runway-activity (Q9) views, so those answers may change slightly too. We only recalculated Q5.
- **How to find it:** `SELECT flight_info_id FROM seatac.flights GROUP BY flight_info_id HAVING SUM(operation='Arrival') > 0 AND SUM(operation='Departure') > 0;` returns one row. (`check_seatac.py` reports 2 shared Flight Info IDs: the other is an arrival and its missed approach.)
- **Ask the Port:** is the departure a real second flight or a duplicate record? If it is a duplicate, add an exclusion rule in `metric_rules.yaml` and update the expected values in `src/backend/tests/test_templates.py` and `src/database/sql/question_queries.sql`, worked out by hand first.

## Next steps

1. **Make the reporting day a setting** rather than a constant. For example, read it from the loaded data (the dates in `seatac.flights`) or from an environment variable. Use it in:
   - `templates.py`: `DEFAULT_DAY` and `AVAILABLE_DAYS`, which `intent.py` follows
   - the views-mode prompt: `views_mode.py:35` and `:110-112`
   - `question_queries.sql`, as a parameter
2. **Check the answers again for the new day.** The expected numbers in `src/backend/tests/test_templates.py` are for 2025-08-08 only. Work out the new day's expected answers by hand (or independently in pandas) before changing them, never from the SQL output.
