"""
Benchmark: asks a running SeaTac AI backend the Port's 10 questions, 2 wordings each (20 cases), and checks every
answer against the team's hand-calculated expected answers (the same values as src/backend/tests/test_templates.py).

    python scripts/run_benchmark.py --url http://127.0.0.1:8000 --out ~/seatac_benchmark --runs 3

- Start the backend first (templates mode, the default). The script only sends the questions to POST /api/query,
  the same request the web app sends; it needs no API key and reads no .env.
- Each case counts as a match only if the answer came from the right tested query (not AI-written SQL) and every
  checked number and phrase is right.
- AI use: the backend asks the AI (Gemini) to pick the question, so each run makes up to 20 AI requests. Gemini's
  free tier allows 20 requests a day per model; after that the backend's keyword match picks the question, and the
  answers are checked the same way. The "intent" column shows which one picked it.
- Output in --out: run<N>/<case>.json (each response as returned), run<N>_results.json (per case: time, routing,
  match, failures) and summary.txt. Responses hold summary numbers only, no flight-level rows.
"""
import argparse
import hashlib
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PHRASINGS = {  # identical to PHRASINGS in src/backend/tests/test_templates.py (a test checks this)
    "Q1": ["What is the average taxi-in time by aircraft type?", "Which aircraft types take the longest to reach the gate after landing?"],
    "Q2": ["What is the average taxi-out time for each hour of the day?", "Can you show how long departures taxi before takeoff, by hour?"],
    "Q3": ["What is the maximum number of aircraft in the movement area each hour?", "How busy was the movement area during each hour of the day?"],
    "Q4": ["What is the average runway occupancy time for arrivals and departures, by runway?", "How long do aircraft stay on the runway?"],
    "Q5": ["What is the average takeoff delay compared to the scheduled takeoff time?", "How late were departures taking off on average?"],
    "Q6": ["Compare average taxi-in and taxi-out times by weight class.", "Do heavy aircraft taxi longer than medium ones?"],
    "Q7": ["How many flights used each taxiway segment?", "Which taxiway sections were used the most?"],
    "Q8": ["What is the average time from wheels-down to parking?", "On average, how long does an arriving flight take to park after touching down?"],
    "Q9": ["How many takeoffs and landings did each runway have?", "Which runway was used the most?"],
    "Q10": ["What were the busiest hours of the day by number of takeoffs and landings?", "Which hour had the most flight activity?"],
}


def r2(v):
    return None if v is None else float(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def r4(v):
    return None if v is None else float(Decimal(str(v)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def by(rows, key):
    return {r[key]: r for r in rows}


def check(name, cond, failures):
    if not cond:
        failures.append(name)


# Each function mirrors test_qN_... in src/backend/tests/test_templates.py (the team's hand-calculated answers).
def q1(a, f):
    rows = by(a["data"], "aircraft_type_group")
    check("16 groups", len(rows) == 16, f)
    check("sample 525", sum(r["flights"] for r in rows.values()) == 525 and a["included_count"] == 525, f)
    exp = {"B738": (14.53, 81), "B737": (14.20, 9), "B752": (16.63, 1), "A359": (7.29, 3), "Unknown": (99.00, 1),
           "E75L": (10.43, 170), "B739": (13.19, 108), "B39M": (12.36, 87), "BCS1": (9.42, 13), "A339": (9.42, 5)}
    for t, want in exp.items():
        check(f"group {t}", t in rows and (r2(rows[t]["avg_taxi_in_min"]), rows[t]["flights"]) == want, f)


def q2(a, f):
    rows = by(a["data"], "off_block_hour")
    check("24 hours", sorted(rows) == list(range(24)), f)
    check("03/04 No data", rows.get(3, {}).get("avg_taxi_out_min") is None and rows.get(4, {}).get("avg_taxi_out_min") is None, f)
    check("12:00 22.26 (31)", 12 in rows and (r2(rows[12]["avg_taxi_out_min"]), rows[12]["flights"]) == (22.26, 31), f)
    check("06:00 11.57", 6 in rows and r2(rows[6]["avg_taxi_out_min"]) == 11.57, f)
    check("sample 528", sum(r["flights"] for r in rows.values()) == 528 and a["included_count"] == 528, f)
    check("7 outside day", (a.get("excluded") or {}).get("outside the reporting day") == 7, f)
    check("headline 15.66 min", "15.66 min" in a["message"], f)


def q3(a, f):
    gt = [7, 3, 1, 0, 1, 4, 9, 11, 16, 11, 22, 15, 20, 14, 15, 10, 12, 10, 16, 14, 15, 12, 19, 11]
    check("hourly peaks", [r["max_aircraft_in_area"] for r in a["data"]] == gt, f)
    check("1052 used / 8 excluded", a["included_count"] == 1052 and a.get("excluded") == {"missing time": 8}, f)
    check("text", "22 aircraft" in a["message"] and "520 arrivals" in a["message"] and "532 departures" in a["message"], f)


def q4(a, f):
    runs = {(r["operation"], r["runway"]): (r2(r["avg_occupancy_min"]), r["flights"]) for r in a["data"]}
    check("by runway", runs == {("Arrival", "34L"): (0.42, 493), ("Arrival", "34R"): (0.65, 23), ("Arrival", "34C"): (0.55, 1),
                                ("Arrival", "16R"): (0.37, 4), ("Departure", "34R"): (1.29, 512), ("Departure", "34C"): (1.00, 11),
                                ("Departure", "16L"): (0.76, 6), ("Departure", "16C"): (0.61, 3)}, f)
    check("text 0.43 min / 76.50 seconds", "0.43 min" in a["message"] and "76.50 seconds" in a["message"], f)


def q5(a, f):
    r = a["data"][0] if a["data"] else {}
    check("avg 25.706 / 533", r4(r.get("avg_takeoff_delay_min")) == 25.706 and r.get("flights") == 533, f)
    check("44 early kept", r.get("early_departures") == 44, f)
    check("2 excluded", a.get("excluded") == {"missing scheduled take-off": 2}, f)
    check("text 25.71 minutes late", "25.71 minutes late" in a["message"], f)


def q6(a, f):
    rows = by(a["data"], "weight_class")
    g = lambda c, k: rows.get(c, {}).get(k)
    check("Medium in 12.25 (517)", (r2(g("Medium", "avg_taxi_in_min")), g("Medium", "arrivals")) == (12.25, 517), f)
    check("Heavy in 8.62 (8)", (r2(g("Heavy", "avg_taxi_in_min")), g("Heavy", "arrivals")) == (8.62, 8), f)
    check("Medium out 15.65 (520)", (r2(g("Medium", "avg_taxi_out_min")), g("Medium", "departures")) == (15.65, 520), f)
    check("Heavy out 16.12 (8)", (r2(g("Heavy", "avg_taxi_out_min")), g("Heavy", "departures")) == (16.12, 8), f)
    for e in ("Light", "Super", "Unknown"):
        check(f"{e} No data", e in rows and g(e, "avg_taxi_in_min") is None and g(e, "avg_taxi_out_min") is None, f)
    check("text No data list", "No data: Light, Super, Unknown" in a["message"], f)


def q7(a, f):
    seg = [(r["taxiway_section"], r["flights"]) for r in a["data"]]
    check("31 sections", len(seg) == 31, f)
    check("top 5", seg[:5] == [("B_28", 512), ("E_5", 363), ("B_15", 224), ("B_13", 208), ("B_20", 127)], f)
    check("1053 flights", a["included_count"] == 1053, f)
    check("sample", a.get("excluded") == {"outside the reporting day": 1, "missing time": 1, "no taxiway recorded": 6}, f)
    check("text Bravo 1,032", "Bravo (B), 1,032 flights" in a["message"] and "Tango (T)" in a["message"], f)


def q8(a, f):
    r = a["data"][0] if a["data"] else {}
    check("avg 12.1954 / 525", r4(r.get("avg_taxi_in_min")) == 12.1954 and r.get("flights") == 525, f)
    check("text 12.20 minutes", "12.20 minutes" in a["message"], f)


def q9(a, f):
    rows = [(r["runway"], r["takeoffs"], r["landings"], r["total_operations"]) for r in a["data"]]
    check("runways", rows == [("34R", 512, 23, 535), ("34L", 1, 497, 498), ("34C", 11, 1, 12), ("16L", 7, 0, 7),
                              ("16R", 0, 4, 4), ("16C", 3, 0, 3)], f)
    check("1059 ops", a["included_count"] == 1059, f)
    check("exclusions", a.get("excluded") == {"missed approach": 1, "missing runway": 1}, f)
    check("missed approach text", "1 on 34L" in a["message"], f)


def q10(a, f):
    got = {r["local_hour"]: (r["operations"], r["hour_rank"]) for r in a["data"]}
    gt = {0: (14, 20), 1: (5, 21), 2: (1, 23), 3: (0, 24), 4: (2, 22), 5: (16, 19), 6: (31, 18), 7: (49, 14),
          8: (69, 2), 9: (62, 7), 10: (74, 1), 11: (59, 9), 12: (64, 5), 13: (44, 16), 14: (68, 3), 15: (45, 15),
          16: (64, 5), 17: (50, 13), 18: (66, 4), 19: (58, 12), 20: (62, 7), 21: (59, 9), 22: (59, 9), 23: (39, 17)}
    check("hourly ops + ranks", got == gt, f)
    check("totals 535 / 525", sum(r["takeoffs"] for r in a["data"]) == 535 and sum(r["landings"] for r in a["data"]) == 525, f)
    check("1060 / 1 missed", a["included_count"] == 1060 and a.get("excluded") == {"missed approach": 1}, f)
    check("text", "10:00–10:59, 74 operations" in a["message"] and "12:00 & 16:00 (64, rank 5)" in a["message"], f)
    check("not a forecast", "not a forecast" in a["message"], f)


CHECKS = {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4, "Q5": q5, "Q6": q6, "Q7": q7, "Q8": q8, "Q9": q9, "Q10": q10}


def answer_fingerprint(a):
    """Everything that makes up the answer (not timing): text, rows, SQL, chosen question, sample, badge."""
    keep = {k: a.get(k) for k in ("success", "message", "use_case", "sql_queries", "data", "chart", "row_count",
                                  "included_count", "excluded", "rule_status", "sql_source", "definition", "metric")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def data_fingerprint(a):
    """Just the result rows and the numbers shown (for comparing the two wordings of one question)."""
    keep = {k: a.get(k) for k in ("message", "data", "sql_queries", "included_count", "excluded")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def post(url, query, timeout=180):
    body = json.dumps({"query": query}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw, status = resp.read(), resp.status
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    return status, raw, time.perf_counter() - t0


def intent_source(a):
    for step in a.get("agent_reasoning") or []:
        if step.get("action") == "pick_template":
            obs = step.get("observation", "")
            if obs.endswith("(ai)"):
                return "ai"
            if obs.endswith("(keywords)"):
                return "keywords"
            return f"fallback: {obs}"
    return "none"


def run_once(run, url, out, pause):
    rdir = out / f"run{run}"
    rdir.mkdir(parents=True, exist_ok=True)
    results = []
    for qid, wordings in PHRASINGS.items():
        for w_i, question in enumerate(wordings, 1):
            case = f"{qid}-{'direct' if w_i == 1 else 'natural'}"
            started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            status, raw, secs = post(url, question)
            (rdir / f"{case}.json").write_bytes(raw)
            try:
                a = json.loads(raw)
            except ValueError:
                a = {}
            failures = []
            if not (a.get("use_case") == qid and a.get("sql_source") == "template"):
                failures.append(f"routed to {a.get('use_case')!r} / source {a.get('sql_source')!r}")
            else:
                try:
                    CHECKS[qid](a, failures)
                except Exception as e:  # a missing key etc. counts as a mismatch
                    failures.append(f"check error: {type(e).__name__}: {e}")
            r = {"run": run, "case": case, "qid": qid, "question": question, "started": started,
                 "http_status": status, "seconds": round(secs, 4), "use_case": a.get("use_case"),
                 "sql_source": a.get("sql_source"), "intent_source": intent_source(a),
                 "rule_status": a.get("rule_status"), "match": not failures, "failures": failures,
                 "answer_sha256": answer_fingerprint(a), "data_sha256": data_fingerprint(a)}
            results.append(r)
            print(f"run{run} {case:12s} {secs:7.2f}s  http {status}  intent={r['intent_source']:9s} "
                  f"match={'yes' if r['match'] else 'NO: ' + '; '.join(failures)}", flush=True)
            time.sleep(pause)  # untimed gap between requests
    (out / f"run{run}_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    return results


def summarize(all_results):
    lines = []
    runs = sorted({r["run"] for r in all_results})
    for run in runs:
        rs = [r for r in all_results if r["run"] == run]
        lines.append(f"run{run}: {sum(r['match'] for r in rs)}/{len(rs)} matched")
    total = len(all_results)
    lines.append(f"all runs: {sum(r['match'] for r in all_results)}/{total} matched")
    for src in ("ai", "keywords"):
        rs = [r for r in all_results if r["intent_source"] == src]
        if rs:
            secs = sorted(r["seconds"] for r in rs)
            lines.append(f"picked by {src}: {len(rs)} (matched {sum(r['match'] for r in rs)}), "
                         f"median {statistics.median(secs):.2f} s, slowest {secs[-1]:.2f} s")
    if len(runs) > 1:
        same = sum(len({r["answer_sha256"] for r in all_results if r["case"] == c}) == 1
                   for c in {r["case"] for r in all_results})
        lines.append(f"identical answers across runs: {same}/{len(all_results) // len(runs)} cases")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="http://127.0.0.1:8000", help="backend address (default http://127.0.0.1:8000)")
    p.add_argument("--out", required=True, help="folder for the results (created if missing)")
    p.add_argument("--runs", type=int, default=1, help="how many times to ask all 20 (default 1)")
    p.add_argument("--pause", type=float, default=3.0, help="seconds between requests (default 3)")
    args = p.parse_args()
    url = args.url.rstrip("/") + "/api/query"
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for run in range(1, args.runs + 1):
        results += run_once(run, url, out, args.pause)
    summary = summarize(results)
    (out / "summary.txt").write_text(summary + "\n")
    print("\n" + summary)
    sys.exit(0 if all(r["match"] for r in results) else 1)


if __name__ == "__main__":
    main()
