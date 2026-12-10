# Handoff: SeaTac AI

For whoever takes the project over, at the Port of Seattle or in a future cohort.
- How to run it: [README Quick start](README.md#quick-start)
- How the code works: [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- What changed in Stage 2 and why: [docs/STAGE2_CHANGES.md](docs/STAGE2_CHANGES.md)

## Known limitations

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

## Next steps

1. **Make the reporting day a setting** rather than a constant. For example, read it from the loaded data (the dates in `seatac.flights`) or from an environment variable. Use it in:
   - `templates.py`: `DEFAULT_DAY` and `AVAILABLE_DAYS`, which `intent.py` follows
   - the views-mode prompt: `views_mode.py:35` and `:110-112`
   - `question_queries.sql`, as a parameter
2. **Check the answers again for the new day.** The expected numbers in `src/backend/tests/test_templates.py` are for 2025-08-08 only. Work out the new day's expected answers by hand (or independently in pandas) before changing them, never from the SQL output.
