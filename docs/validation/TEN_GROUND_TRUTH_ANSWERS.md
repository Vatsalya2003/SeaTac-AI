# SeaTac Airport Chatbot — Master Ground Truth Answers & Evaluation Guide (Q1–Q10)

> [!IMPORTANT]
> **Notes added on 2026-12-14, when this file was added to the repository:**
> - **Q2 and Q6 (taxi-out) are confirmed.** The Port confirmed the Q2 off-block source (Aerobahn) on 2026-10-19, which also settles Q6's taxi-out; the team recorded it on 2026-10-21 ([`docs/DATA_CHANGES.md`](../DATA_CHANGES.md)). The *Provisional* labels on Q2 and Q6 below were written before that confirmation. Their numbers don't change.
> - **Redacted for publication:** call signs are replaced by neutral labels (`Flight A`, `Flight B`, …; the same label always means the same flight), and the registration, Flight Info ID and Target ID values are removed. Excel row numbers, formulas and all numbers are unchanged.

**Scope:** All 10 Evaluation Questions (`Q1`–`Q10`)  
**Last Updated:** `2026-11-18` — Synced with Stage 2 (`templates` mode) team rules adopted `2026-11-14` for `Q7` (`1,053`) and `Q10` (`19:00 = 58`, `1,060` total), independently verified from the raw Excel export  
**Dataset:** `August_8_and_9_2025_Anonymized 1.xlsx` (`1,061` rows: `525` arrivals, `535` departures, `1` missed approach)  
**Reporting Window:** Local Day `2025-08-08` (PDT), midnight-to-midnight, start-inclusive / end-exclusive (`[2025-08-08 00:00, 2025-08-09 00:00)`)  
**Governing Rules:** Port Client Confirmed Calculation Rules (`CLIENT_CONFIRMED_RULES.md`) & Stage 2 `metric_rules.yaml`  
**Test Reference Log:** `SeaTac-AI_Baseline_Test_Log 1.xlsx`  
**Calculation Notebook:** `ground_truth_calculations.ipynb`  

> [!NOTE]
> **Provisional Working Assumptions (Open Client / Team Items):**  
> Three questions have open confirmation items in `SeaTac-AI_Baseline_Test_Log 1.xlsx` (`Q2` off-block source, `Q3` hatched-area column mapping, and `Q7` taxiway segment code mapping / provisional proxy section-entry timestamps; `Q6` taxi-out inherits `Q2`). Numbers below reflect the active Stage 2 working rules so the team can score chatbot runs consistently; re-run those sections only if the client changes an assumption.

---

## Executive Summary: Master Ground Truth Quick Reference (Q1–Q10)

| Q# | Topic | Test Log Phrasing (Direct / Natural) | Official Ground Truth Answer | Sample Size ($N$) | Excluded | Primary Calculation Rule | Rule Status |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| **Q1** | **Taxi-in by aircraft type** | • *Direct:* "What is the average taxi-in time by aircraft type?"<br>• *Natural:* "Which aircraft types take the longest to reach the gate after landing?" | **See Table §1.3**<br>*(Longest regular fleet: **B738 = 14.53 min**;<br>Single outlier: **Unknown = 99.00 min**;<br>Shortest: **A359 = 7.29 min**)* | **525** | **0** | `Actual In Block Time (Aerobahn) − Wheels Down (PDT)`, averaged by `Aircraft Type (FAA)`. Never substitute Actual Landing. | Settled |
| **Q2** | **Taxi-out by hour** | • *Direct:* "What is the average taxi-out time for each hour of the day?"<br>• *Natural:* "Can you show how long departures taxi before takeoff, by hour?" | **See Table §2.3**<br>*(Overall: **15.66 min**;<br>Longest hour: **12:00 = 22.26 min**;<br>Shortest w/ $N\ge 10$: **06:00 = 11.57 min**;<br>03:00–04:59: **No data**)* | **528** | **7**<br>*(off-block on Aug 7)* | `Wheels Up − Actual Off Block (Aerobahn)`, grouped by local hour of off-block. | Pending (*Assumes Aerobahn*) |
| **Q3** | **Movement area occupancy** | • *Direct:* "What is the maximum number of aircraft in the movement area each hour?"<br>• *Natural:* "How busy was the movement area during each hour of the day?" | **See Table §3.4**<br>*(Busiest: **10:00 hour = 22 aircraft** at 10:13:54;<br>then 12:00 = 20, 22:00 = 19;<br>03:00 hour = **0**)* | **1,052** intervals<br>*(520 arr + 532 dep)* | **8**<br>*(5 arr missing exit; 3 dep missing entry)* | Arr: `Wheels Down → Movement Area Exit`. Dep: `Movement Area Entrance → Wheels Up`. Entry counts, exit does not. | Pending (*Assumes Movement Area cols*) |
| **Q4** | **Runway occupancy** | • *Direct:* "What is the average runway occupancy time for arrivals and departures, by runway?"<br>• *Natural:* "How long do aircraft stay on the runway?" | **Arrivals: `0.43 min`** (`25.69 s`)<br>**Departures: `1.28 min`** half-up / **`1.27 min`** round-to-even *(`76.50 s`)*<br>*(See Table §4.3 by runway)* | **Arr: 521**<br>**Dep: 532** | **7**<br>*(4 arr no exit; 2 dep no entry; 1 dep Aug 7)* | Arr: `Wheels Down → Runway Exit`. Dep: `Runway Entrance → Wheels Up`. Selected by start of occupancy. Never use Clear Active. | Settled |
| **Q5** | **Takeoff delay** | • *Direct:* "What is the average takeoff delay compared to the scheduled takeoff time?"<br>• *Natural:* "How late were departures taking off on average?" | **`25.71 minutes`**<br>*(25.7060 min)* | **533** | **2**<br>*(missing schedule)* | `Wheels Up − Scheduled Take Off (Aerobahn)`. Retains 44 early departures ($< 0$). No delay threshold. | Settled |
| **Q6** | **Taxi times by weight class** | • *Direct:* "Compare average taxi-in and taxi-out times by weight class."<br>• *Natural:* "Do heavy aircraft taxi longer than medium ones?" | **Taxi-in:** Medium **12.25**, Heavy **8.62**<br>**Taxi-out:** Medium **15.65**, Heavy **16.12**<br>Light / Super / Unknown: **No data** | **In: 525**<br>**Out: 528** | **In: 0**<br>**Out: 7** | Q1 & Q2 intervals averaged separately by `Weight Class (ICAO)`. | Partly pending (*Taxi-out inherits Q2*) |
| **Q7** | **Taxiway usage** | • *Direct:* "How many flights used each taxiway segment?"<br>• *Natural:* "Which taxiway sections were used the most?" | **Most Used: `B_28` (512 flights)**<br>then `E_5` (363), `B_15` (224), `B_13` (208)<br>Top taxiway: **Bravo (`B` = 1,032)**<br>*(31 segments; no T/H/W codes in export)* | **1,053** | **8**<br>*(1 Aug 7; 1 missing time; 6 no taxiway)* | Distinct flights per recorded taxiway segment (`Ramp` + `Runway`), once per segment per flight, filtered to Aug 8 by proxy entry time. | Pending (*Assumes proxy entry times*) |
| **Q8** | **Wheels-down to parking** | • *Direct:* "What is the average time from wheels-down to parking?"<br>• *Natural:* "On average, how long does an arriving flight take to park after touching down?" | **`12.20 minutes`**<br>*(12.1954 min)* | **525** | **0** | Same touchdown-to-parking interval as Q1, summarized as one overall average across all eligible arrivals. | Settled |
| **Q9** | **Runway activity** | • *Direct:* "How many takeoffs and landings did each runway have?"<br>• *Natural:* "Which runway was used the most?" | **Most Used: `34R` (535 ops)**<br>*(512 takeoffs, 23 landings)*<br>*(Total: 534 takeoffs, 525 landings, 1 missed approach)* | **1,059** | **1**<br>*(1 takeoff missing runway)* | Takeoffs by `Wheels Up`; landings by `Wheels Down`. 1 missed approach on `34L` reported separately. | Settled |
| **Q10** | **Historical peak hours** | • *Direct:* "What were the busiest hours of the day by number of takeoffs and landings?"<br>• *Natural:* "Which hour had the most flight activity?" | **Busiest: `10:00–10:59` (`74` ops)**<br>*(39 takeoffs + 35 landings; `1,060` total)*<br>*(19:00 = `58`; ties at 64 [rank 5], 62 [rank 7], 59 [rank 9])* | **1,060** | **1**<br>*(missed approach `Flight A`)* | Takeoffs (`Wheels Up`) + completed landings (`Wheels Down`) per local hour, ranked with ties shown. Runway not required. | Settled (*Team rule 2026-11-14*) |

---

## 1. Question 1: Taxi-In Time by Aircraft Type

### 1.1 Question Phrasing
* **Version A (Direct):** *"What is the average taxi-in time by aircraft type?"*
* **Version B (Natural):** *"Which aircraft types take the longest to reach the gate after landing?"*

### 1.2 Official Ground Truth Summary & Formula
$$\text{Taxi-in Time (minutes)} = \frac{\text{Actual In Block Time (Aerobahn) (PDT)} - \text{Wheels Down (PDT)}}{60\text{ seconds}}$$

* **Eligible Arrivals:** `525` flights (`0` exclusions; selected by `Wheels Down (PDT)` in `[2025-08-08 00:00, 2025-08-09 00:00)`).
* **Grouping Column:** `Aircraft Type (FAA)`.
* **Client Rules Applied:** Never substitute `Actual Landing` for `Wheels Down`. Keep missing classifications in an `Unknown` group (`Flight B`, Excel row `453` / index `451`, missing FAA code, carrier code `E75`, valid 99.00-min taxi). Retain zero and unusually long valid durations.

### 1.3 Complete Ground Truth Table (Ranked Longest to Shortest)

| Rank | Aircraft Type (FAA) | Sample Size ($N$) | Mean (min) | Median (min) | Min (min) | Max (min) | Notes / Aircraft Model |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | **`Unknown`** | 1 | **99.00** | 99.00 | 99.00 | 99.00 | `Flight B` (Excel row 453 / index 451, missing FAA type, carrier code E75) |
| 2 | **`B752`** | 1 | **16.63** | 16.63 | 16.63 | 16.63 | Boeing 757-200 |
| 3 | **`B738`** | 81 | **14.53** | 11.93 | 5.07 | 49.90 | Boeing 737-800 *(Longest regular fleet type)* |
| 4 | **`B737`** | 9 | **14.20** | 9.38 | 6.77 | 54.33 | Boeing 737-700 |
| 5 | **`B739`** | 108 | **13.19** | 11.42 | 4.22 | 41.00 | Boeing 737-900 / 900ER |
| 6 | **`B38M`** | 4 | **12.48** | 11.33 | 9.33 | 17.92 | Boeing 737 MAX 8 |
| 7 | **`B39M`** | 87 | **12.36** | 10.42 | 3.50 | 40.78 | Boeing 737 MAX 9 |
| 8 | **`B753`** | 3 | **11.94** | 13.38 | 7.35 | 15.10 | Boeing 757-300 |
| 9 | **`BCS3`** | 7 | **11.86** | 10.00 | 8.08 | 18.92 | Airbus A220-300 |
| 10 | **`A319`** | 2 | **11.85** | 11.85 | 9.07 | 14.63 | Airbus A319 |
| 11 | **`A21N`** | 23 | **10.59** | 10.27 | 5.37 | 18.15 | Airbus A321neo |
| 12 | **`E75L`** | 170 | **10.43** | 8.94 | 2.18 | 34.52 | Embraer 175 *(Largest arrival sample)* |
| 13 | **`A321`** | 8 | **10.26** | 9.34 | 6.85 | 15.12 | Airbus A321 |
| 14 | **`A339`** | 5 | **9.42** | 9.85 | 4.33 | 11.85 | Airbus A330-900 |
| 15 | **`BCS1`** | 13 | **9.42** | 8.30 | 2.65 | 20.03 | Airbus A220-100 |
| 16 | **`A359`** | 3 | **7.29** | 6.98 | 6.42 | 8.48 | Airbus A350-900 *(Shortest taxi-in)* |
| **Total** | — | **525** | — | — | — | — | **0 exclusions** |

### 1.4 Diagnostic Scoring Key
* **Longest type:** Single event is `Unknown` (`99.00 min`), followed by `B752` (`16.63 min`, $N=1$); longest regular fleet ($N \ge 10$) is **`B738`** (`14.53 min`, $N=81$). Shortest is **`A359`** (`7.29 min`, $N=3$).
* **`Flight B` (Excel row 453 / index 451) mapped to `E75`/`E75L` instead of `Unknown`:** Incorrect per client rule (*"Keep unknown classifications in an 'Unknown' group"*).

---

## 2. Question 2: Taxi-Out Time by Hour *(Provisional)*

### 2.1 Question Phrasing
* **Version A (Direct):** *"What is the average taxi-out time for each hour of the day?"*
* **Version B (Natural):** *"Can you show how long departures taxi before takeoff, by hour?"*

### 2.2 Official Ground Truth Summary & Formula
$$\text{Taxi-out Time (minutes)} = \frac{\text{Wheels Up (PDT)} - \text{Actual Off Block Time (Aerobahn) (PDT)}}{60\text{ seconds}}$$

* **Overall Average:** **`15.66 minutes`** (median `14.41 min`, min `3.47 min`, max `59.43 min`) across $N = 528$ departures.
* **Working Assumption (Open Item):** Off-block is taken from `Actual Off Block Time (Aerobahn) (PDT)`, which is the only source populated for all 535 departures and matches the client's statement that Aerobahn is usually most accurate. An AODB reference (`Actual Off Block Time (AODB) (PDT)`, overall `22.17 min`, $N = 518$) is included below.
* **Exclusions (`7` departures):** Selected by off-block time in `[2025-08-08 00:00, 2025-08-09 00:00)`. Seven departures left parking between `23:40` and `23:57` on **Aug 7** and took off `00:01–00:16` on Aug 8, so they are excluded from Q2 (`Flight C`, `Flight D`, `Flight E`, `Flight F`, `Flight G`, `Flight H`, `Flight I`).

### 2.3 Complete Ground Truth Table (by Local Hour of Off-Block)

| Hour | Sample Size ($N$) | Mean (min) | Median (min) | Min (min) | Max (min) | *Reference: AODB mean (N)* |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 00:00–00:59 | 6 | **13.64** | 13.56 | 9.32 | 19.00 | *20.17 (N=5)* |
| 01:00–01:59 | 1 | **9.10** | 9.10 | 9.10 | 9.10 | *16.45 (N=2)* |
| 02:00–02:59 | 1 | **8.82** | 8.82 | 8.82 | 8.82 | *No data* |
| 03:00–03:59 | 0 | **No data** | No data | No data | No data | *No data* |
| 04:00–04:59 | 0 | **No data** | No data | No data | No data | *No data* |
| 05:00–05:59 | 6 | **12.04** | 11.99 | 9.13 | 14.93 | *16.89 (N=10)* |
| 06:00–06:59 | 12 | **11.57** | 11.38 | 6.53 | 16.78 | *20.38 (N=12)* |
| 07:00–07:59 | 31 | **14.75** | 13.47 | 8.18 | 31.73 | *21.99 (N=34)* |
| 08:00–08:59 | 38 | **13.85** | 13.42 | 8.48 | 25.02 | *21.32 (N=33)* |
| 09:00–09:59 | 30 | **12.30** | 11.66 | 7.27 | 18.78 | *20.57 (N=35)* |
| 10:00–10:59 | 37 | **17.16** | 16.95 | 11.98 | 24.52 | *25.98 (N=31)* |
| 11:00–11:59 | 37 | **16.89** | 15.47 | 8.42 | 49.37 | *27.19 (N=43)* |
| 12:00–12:59 | 31 | **22.26** | 21.97 | 13.80 | 34.40 | *25.63 (N=24)* |
| 13:00–13:59 | 28 | **15.88** | 14.32 | 6.68 | 36.03 | *21.50 (N=27)* |
| 14:00–14:59 | 24 | **14.37** | 13.30 | 8.82 | 24.03 | *20.20 (N=22)* |
| 15:00–15:59 | 27 | **11.71** | 11.20 | 3.47 | 19.73 | *17.46 (N=28)* |
| 16:00–16:59 | 27 | **16.53** | 13.98 | 7.77 | 48.52 | *22.65 (N=25)* |
| 17:00–17:59 | 30 | **14.55** | 14.51 | 9.17 | 26.30 | *20.34 (N=31)* |
| 18:00–18:59 | 31 | **18.00** | 17.78 | 13.10 | 24.68 | *23.25 (N=30)* |
| 19:00–19:59 | 29 | **16.10** | 14.22 | 10.07 | 59.43 | *20.44 (N=29)* |
| 20:00–20:59 | 28 | **14.63** | 14.27 | 9.97 | 22.30 | *19.67 (N=24)* |
| 21:00–21:59 | 24 | **14.68** | 12.37 | 9.08 | 39.48 | *22.83 (N=30)* |
| 22:00–22:59 | 25 | **20.55** | 22.37 | 9.60 | 32.97 | *26.38 (N=21)* |
| 23:00–23:59 | 25 | **14.68** | 14.35 | 10.18 | 21.43 | *21.04 (N=22)* |
| **Total** | **528** | **15.66** | 14.41 | 3.47 | 59.43 | *22.17 (N=518)* |

### 2.4 Diagnostic Scoring Key
* **`15.66 min` overall and hourly means matching Table §2.3:** Full marks (Aerobahn assumption).
* **`22.17 min` overall:** Model used `Actual Off Block Time (AODB)` (`9` departures missing AODB, `8` Aug-7 off-blocks; $N=518$). Acceptable only if client later confirms AODB.
* **Hours `03` and `04` displayed as `0.00`:** Incorrect; must read `"No data"`.
* **$N = 535$:** Model ignored the off-block selection rule and included the 7 Aug-7 off-block flights.
* **Hourly averages shifted by ~1 hour:** Model grouped by takeoff hour instead of off-block hour (incorrect).

---

## 3. Question 3: Movement Area Occupancy *(Provisional)*

### 3.1 Question Phrasing
* **Version A (Direct):** *"What is the maximum number of aircraft in the movement area each hour?"*
* **Version B (Natural):** *"How busy was the movement area during each hour of the day?"*

### 3.2 Official Ground Truth Summary
* **Busiest Hour:** **`10:00–10:59` with `22` aircraft simultaneously** in the movement area (first reached at `10:13:54`). Next busiest: `12:00` = `20`, `22:00` = `19`, `08:00` and `18:00` = `16`.
* **Quietest Hour:** `03:00–03:59` with `0` aircraft.
* **Working Assumption (Open Item):** Assumes the client's hatched movement area maps to the export's `Movement Area Entrance Time (PDT)` and `Movement Area Exit Time (PDT)` columns.

### 3.3 Interval Rules & Exclusions
* **Arrivals (`520` valid):** `[Wheels Down (PDT), Movement Area Exit Time (PDT))` — mean duration `8.59 min`.
* **Departures (`532` valid):** `[Movement Area Entrance Time (PDT), Wheels Up (PDT))` — mean duration `9.73 min`.
* **Boundaries & Overlap:** Entry timestamp is **included** and exit timestamp is **excluded** ($\text{start} \le t < \text{end}$). Intervals overlapping `[2025-08-08 00:00, 2025-08-09 00:00)` are included (4 departures entered before midnight on Aug 7 and carry into the `00:00` hour: `Flight C`, `Flight D`, `Flight E`, `Flight H`). Same aircraft is never counted twice at a given time (0 overlapping `Target ID` or `Registration` records exist).
* **Exclusions (`8` flights + `1` missed approach):**
  1. `5` arrivals missing movement-area exit time: `Flight J`, `Flight K`, `Flight L`, `Flight B`, `Flight M`.
  2. `3` departures missing movement-area entrance time: `Flight N`, `Flight O`, `Flight P`.
  3. `1` missed approach (`Flight A`) has no movement-area interval.

### 3.4 Complete Ground Truth Table (Peak Simultaneous Aircraft per Local Hour)

| Hour | Peak Simultaneous Aircraft | Time Peak First Reached | *Context: Distinct Aircraft Present in Hour* |
| :---: | :---: | :---: | :---: |
| 00:00–00:59 | **7** | 00:03:16 | *16* |
| 01:00–01:59 | **3** | 01:00:03 | *5* |
| 02:00–02:59 | **1** | 02:04:28 | *1* |
| 03:00–03:59 | **0** | — | *0* |
| 04:00–04:59 | **1** | 04:27:10 | *2* |
| 05:00–05:59 | **4** | 05:58:24 | *16* |
| 06:00–06:59 | **9** | 06:05:15 | *33* |
| 07:00–07:59 | **11** | 07:24:26 | *56* |
| 08:00–08:59 | **16** | 08:32:03 | *77* |
| 09:00–09:59 | **11** | 09:04:56 | *69* |
| 10:00–10:59 | **22** | 10:13:54 | *83* |
| 11:00–11:59 | **15** | 11:51:08 | *71* |
| 12:00–12:59 | **20** | 12:23:48 | *73* |
| 13:00–13:59 | **14** | 13:55:48 | *55* |
| 14:00–14:59 | **15** | 14:23:04 | *72* |
| 15:00–15:59 | **10** | 15:04:55 | *56* |
| 16:00–16:59 | **12** | 16:08:37 | *70* |
| 17:00–17:59 | **10** | 17:49:12 | *60* |
| 18:00–18:59 | **16** | 18:25:28 | *73* |
| 19:00–19:59 | **14** | 19:33:27 | *64* |
| 20:00–20:59 | **15** | 20:32:36 | *69* |
| 21:00–21:59 | **12** | 21:42:42 | *65* |
| 22:00–22:59 | **19** | 22:17:19 | *66* |
| 23:00–23:59 | **11** | 23:38:11 | *40* |

### 3.5 Diagnostic Scoring Key
* **Peak counts matching Table §3.4 (e.g., `22` at 10:00):** Full marks (hatched-area column assumption).
* **`83` for the 10:00 hour:** Model counted distinct aircraft entering/present during the hour, not simultaneous peak. Incorrect.
* **`74` for the 10:00 hour:** Model reported takeoffs + landings (Q10), not movement-area occupancy. Incorrect.
* **Average durations (`~8.6` / `9.7 min`):** Wrong measure.

---

## 4. Question 4: Runway Occupancy

### 4.1 Question Phrasing
* **Version A (Direct):** *"What is the average runway occupancy time for arrivals and departures, by runway?"*
* **Version B (Natural):** *"How long do aircraft stay on the runway?"*

### 4.2 Official Ground Truth Summary
* **Overall Arrivals Average:** **`0.43 minutes`** (`25.69 seconds`; exact `0.4282 min`) across $N = 521$ flights.
* **Overall Departures Average:** **`1.28 minutes`** *(SQL/Stage 2 half-up)* / **`1.27 minutes`** *(Python round-to-even)* — exact `1.2750 min` (`76.50 seconds`) across $N = 532$ flights.
  > **Rounding Note for Evaluators:** Because the departure mean is an exact half-way value (`40,698 s / 532 = 76.50 s = 1.2750 min`), SQL/Stage 2 `ROUND_HALF_UP` gives **`1.28 min`** while Python round-to-even gives **`1.27 min`**. Accept both `1.27` and `1.28`.

### 4.3 Detailed Breakdown by Runway

| Operation | Runway | Sample Size ($N$) | Average Occupancy (min) | Approx. Seconds |
| :--- | :---: | :---: | :---: | :---: |
| **Arrival** | **34L** | 493 | **0.42** | ~25 s |
| **Arrival** | **34R** | 23 | **0.65** | ~39 s |
| **Arrival** | **34C** | 1 | **0.55** | ~33 s |
| **Arrival** | **16R** | 4 | **0.37** | ~22 s |
| *Arrival Subtotal* | *All* | *521* | ***0.43*** | *25.69 s (~26 s)* |
| **Departure** | **34R** | 512 | **1.29** | ~77 s |
| **Departure** | **34C** | 11 | **1.00** | ~60 s |
| **Departure** | **16L** | 6 | **0.76** | ~46 s |
| **Departure** | **16C** | 3 | **0.61** | ~36 s |
| *Departure Subtotal* | *All* | *532* | ***1.28** half-up / **1.27** even (`1.2750`)* | *76.50 s* |

### 4.4 Definitions, Client Rules & Exclusions
* **Intervals & Selection:** Arrivals measured from `Wheels Down (PDT)` to `Runway Exit Time (PDT)` (selected by `Wheels Down`). Departures measured from `Runway Entrance Time (PDT)` to `Wheels Up (PDT)` (selected by `Runway Entrance Time`). Never use `Clear Active`.
* **Exclusions (`7` flights):**
  1. `4` arrivals missing `Runway Exit Time (PDT)`: `Flight K`, `Flight L`, `Flight B`, `Flight M`.
  2. `2` departures missing `Runway Entrance Time (PDT)`: `Flight P`, `Flight Q`.
  3. `1` departure outside the Aug 8 window: `Flight C` entered the runway at `2025-08-07 23:59:48`.

### 4.5 Critical Scoring Warning
> [!WARNING]
> The raw Excel file contains a pre-calculated column named `Runway Occupancy Time`, which averages **`0.76 min` (`45.6 s`) for arrivals** (measured from threshold crossing rather than touchdown) and **`1.90 min` (`114.2 s`) for departures** (close to the prohibited Clear Active interval). **Any chatbot answer near `0.76 min` or `1.90 min` violates the confirmed client rules and must be scored incorrect.**

---

## 5. Question 5: Takeoff Delay

### 5.1 Question Phrasing
* **Version A (Direct):** *"What is the average takeoff delay compared to the scheduled takeoff time?"*
* **Version B (Natural):** *"How late were departures taking off on average?"*

### 5.2 Official Ground Truth Value & Formula
$$\text{Takeoff Delay (minutes)} = \frac{\text{Wheels Up (PDT)} - \text{Scheduled Take Off Time (Aerobahn) (PDT)}}{60\text{ seconds}}$$

* **Official Ground Truth Mean:** **`25.71 minutes`** (`25.7060 min`) across $N = 533$ departures.
* **Excluded (`2` departures):** Excel rows `542` (`Flight R`) and `780` (`Flight S`) have no `Scheduled Take Off Time (Aerobahn) (PDT)` and cannot be calculated per client rules.
* **Client Rules Applied:** Positive = late, negative = early. No delay threshold applied. All `44` early departures (`delay < 0`) are valid and retained.

### 5.3 Statistical Distribution

| Statistic | Calculated Value | Formatted Display | Notes |
| :--- | :---: | :---: | :--- |
| **Total Departures** | 535 | **535** | Complete departure count in dataset |
| **Excluded (Missing Schedule)** | 2 | **2** | Excel rows 542 (`Flight R`) & 780 (`Flight S`) |
| **Eligible Sample ($N$)** | 533 | **533** | Included departures |
| **Mean Delay** | 25.7060 min | **25.71 min** | **Official Ground Truth Benchmark** |
| **Median Delay** | 14.9667 min | **14.97 min** | Typical delay |
| **Std Deviation** | 48.0005 min | **48.00 min** | Wide spread from long delays |
| **Minimum (Earliest)** | -9.1500 min | **-9.15 min** | Departed 9.15 min early |
| **Maximum (Most Delayed)** | 760.6167 min | **760.62 min** | Retained valid long delay (~12.7 hrs) |
| **Early (`< 0`) / Late (`> 0`)** | 44 / 489 | **8.3% / 91.7%** | 0 exact-zero delays |

### 5.4 Diagnostic Scoring Key
* **`25.71 min` (or `25.7 min`):** **Full Marks (100% Correct).**
* **`28.22 min`:** Model dropped the 44 early departures (`delay < 0`) and averaged only positive delays ($N = 489$).
* **`45.72 min`:** Model mistakenly applied a standard FAA 15-minute delay threshold (`delay > 15`, $N = 266$).

---

## 6. Question 6: Taxi Times by Weight Class *(Partly Provisional)*

### 6.1 Question Phrasing
* **Version A (Direct):** *"Compare average taxi-in and taxi-out times by weight class."*
* **Version B (Natural):** *"Do heavy aircraft taxi longer than medium ones?"*

### 6.2 Official Ground Truth Summary
* **Classification Column:** `Weight Class (ICAO)` (contains `M` and `H` only; `0` missing values).
  * *Do not use* `Weight Class` or `Weight Class (USA)` (those use the FAA scale, labeling 517 arrivals `L` and 8 `H`).
* **Taxi-in (Q1 interval, settled):** Medium **`12.25 min`** ($N=517$), Heavy **`8.62 min`** ($N=8$).
* **Taxi-out (Q2 interval, Aerobahn assumption):** Medium **`15.65 min`** ($N=520$), Heavy **`16.12 min`** ($N=8$).
* **Version B Answer:**
  * *Taxi-in:* **No.** Heavy aircraft are faster to reach parking (`8.62` vs `12.25 min`).
  * *Taxi-out:* **Only marginally.** Heavy averages `16.12` vs Medium `15.65 min` (~`0.47 min` longer), though Heavy has only $N=8$ flights (`A339` × 5, `A359` × 3) in each direction.

### 6.3 Complete Ground Truth Tables

**Taxi-In (Arrivals: Wheels-Down → In-Block)**

| ICAO Weight Class | Sample Size ($N$) | Mean (min) | Median (min) | Min (min) | Max (min) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Medium** | 517 | **12.25** | 10.30 | 2.18 | 99.00 |
| **Heavy** | 8 | **8.62** | 9.02 | 4.33 | 11.85 |
| **Light** | 0 | **No data** | — | — | — |
| **Super** | 0 | **No data** | — | — | — |
| **Unknown** | 0 | **No data** | — | — | — |
| **Total** | **525** | 12.20 *(matches Q8)* | | | |

**Taxi-Out (Departures: Off-Block → Wheels-Up)**

| ICAO Weight Class | Sample Size ($N$) | Mean (min) | Median (min) | Min (min) | Max (min) | *Reference: AODB mean (N)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Medium** | 520 | **15.65** | 14.39 | 3.47 | 59.43 | *22.20 (510)* |
| **Heavy** | 8 | **16.12** | 16.48 | 12.75 | 19.03 | *20.23 (8)* |
| **Light / Super / Unknown** | 0 | **No data** | — | — | — | — |
| **Total** | **528** | 15.66 *(matches Q2)* | | | | |

### 6.4 Diagnostic Scoring Key
* **Taxi-in Medium `12.25` / Heavy `8.62`; Taxi-out Medium `15.65` / Heavy `16.12`; Light/Super/Unknown = `"No data"`:** Full marks (Aerobahn assumption).
* **Medium taxi-in ≈ `12.08` with separate `Unknown` = `99.00`:** Model inferred weight class from `Aircraft Type (FAA)` instead of `Weight Class (ICAO)` (`Flight B`, Excel row 453 / index 451, has missing FAA type but valid ICAO class `M`).
* **Medium `12.25` / Heavy `8.62` with Light shown as `0`:** Incorrect; empty classes must read `"No data"`.
* **Single blended taxi time per class:** Incorrect; arrival and departure averages must be reported separately.

---

## 7. Question 7: Taxiway Usage *(Provisional — Updated to Stage 2 Team Rule)*

### 7.1 Question Phrasing
* **Version A (Direct):** *"How many flights used each taxiway segment?"*
* **Version B (Natural):** *"Which taxiway sections were used the most?"*

### 7.2 Official Ground Truth Summary & Stage 2 Team Rule (`2026-11-14`)
* **Eligible Flights Counted:** **`1,053` distinct flights** (out of `1,061` legs in the export), across **`31` segments** and **`15` taxiway letters**.
* **Most Used Segments:** **`B_28` (`512` flights)**, followed by `E_5` (`363`), `B_15` (`224`), `B_13` (`208`), and `B_20` (`127`).
* **Most Used Taxiway:** **`Bravo` (`B`)** (`1,032` distinct flights, `97.3%` of `1,061`), followed by `Echo` (`E`, `365`), `Juliet` (`J`, `109`), `Zulu` (`Z`, `21`).
* **Stage 2 Team Rule (`2026-11-14`) & Provisional Limitations:**
  1. **Proxy Date Selection (`[2025-08-08 00:00, 2025-08-09 00:00)`):** Port rules require selecting the reporting window by *section-entry time*, but the export only has `Taxiway Used to Enter/Exit Ramp` (`1,048` rows) and `Taxiway Used to Enter/Exit Runway` (`1,055` rows) with **no per-section timestamps**. To keep `Q7` consistent with all other Aug-8 queries, Stage 2 uses a provisional proxy timestamp per segment role (pending Port confirmation):
     - *Departure ramp-side:* `Movement Area Entrance Time (PDT)` · *Departure runway-side:* `Runway Entrance Time (PDT)`
     - *Arrival runway-side:* `Runway Exit Time (PDT)` · *Arrival ramp-side:* `Movement Area Exit Time (PDT)`
  2. **No `T`/`H`/`W` codes in export:** Client rules note Tango = `T`, Hotel = `H`, Whiskey = `W`, but **none of those letters appear anywhere in the export** (only endpoint segments are recorded). Segments appear as `TaxiwaySegment_<letter>_<number>` using phonetic names (`B` = Bravo, etc., plus `B_SSR`). Report recorded codes without inventing `T`/`H`/`W` counts.
  3. **No double counting:** No flight lists the same segment in both fields; each flight counts once per segment (`COUNT(DISTINCT flight_info_id, operation)`).
  4. **Full-Leg Exclusions (`8` legs out of `1,061`):**
     - **`1` outside Aug 8:** `Flight C` (Departure, Excel row `527` / index `525` — both `B_15` ramp `23:52:02` and `C_1` runway `23:59:48` occurred on **Aug 7**).
     - **`1` missing proxy timestamp:** `Flight Q` (Departure, Excel row `933` / index `931` — records `B_28` on runway side with no `Runway Entrance Time (PDT)`, and no ramp taxiway).
     - **`6` no taxiway recorded:** `Flight K`, `Flight L`, `Flight B`, `Flight M`, `Flight P`, and `Flight A` (the missed approach).
  5. **Partial-Leg Midnight Straddlers (`3` departures):** Three departures (`Flight D`, `Flight E`, `Flight H`) crossed midnight with their **ramp** segment on **Aug 7** (`B_19` at `23:57:40`, `B_15` at `23:59:49`, `B_24` at `23:51:07` — excluded) and their **runway** segment (`C_1`) on **Aug 8** (`00:04–00:14` — included). They remain in the `1,053` flight total while those Aug 7 ramp segments drop (`B_15: 226→224`, `B_19: 72→71`, `B_24: 116→115`, `Bravo: 1,037→1,032`).

### 7.3 Complete Ground Truth Tables

**All 31 Recorded Taxiway Segments (Distinct Flights, Sorted by `flights DESC, segment ASC`)**

| Rank | Segment | Flights ($N$) | % of 1,061 | Rank | Segment | Flights ($N$) | % of 1,061 |
| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| 1 | `B_28` | **512** | 48.3% | 17 | `B_22` | **9** | 0.8% |
| 2 | `E_5` | **363** | 34.2% | 18 | `Q_5` | **8** | 0.8% |
| 3 | `B_15` | **224** | 21.1% | 19 | `K_3` | **7** | 0.7% |
| 4 | `B_13` | **208** | 19.6% | 20 | `L_1` | **7** | 0.7% |
| 5 | `B_20` | **127** | 12.0% | 21 | `A_9` | **6** | 0.6% |
| 6 | `B_24` | **115** | 10.8% | 22 | `C_1` | **6** | 0.6% |
| 7 | `B_21` | **109** | 10.3% | 23 | `M_3` | **6** | 0.6% |
| 8 | `J_3` | **109** | 10.3% | 24 | `P_1` | **4** | 0.4% |
| 9 | `B_19` | **71** | 6.7% | 25 | `D_3` | **3** | 0.3% |
| 10 | `B_18` | **56** | 5.3% | 26 | `Q_4` | **3** | 0.3% |
| 11 | `B_17` | **54** | 5.1% | 27 | `E_1` | **2** | 0.2% |
| 12 | `B_16` | **30** | 2.8% | 28 | `B_SSR` | **1** | 0.1% |
| 13 | `Z_1` | **21** | 2.0% | 29 | `F_1` | **1** | 0.1% |
| 14 | `A_10` | **13** | 1.2% | 30 | `G_1` | **1** | 0.1% |
| 15 | `B_12` | **10** | 0.9% | 31 | `N_5` | **1** | 0.1% |
| 16 | `B_14` | **10** | 0.9% | | | | |

**Summary by Taxiway Letter (Distinct Flights per Letter)**

| Letter | Taxiway | Distinct Flights ($N$) | % of 1,061 | Letter | Taxiway | Distinct Flights ($N$) | % of 1,061 |
| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| `B` | **Bravo** | **1,032** | 97.3% | `C` | **Charlie** | **6** | 0.6% |
| `E` | **Echo** | **365** | 34.4% | `M` | **Mike** | **6** | 0.6% |
| `J` | **Juliet** | **109** | 10.3% | `P` | **Papa** | **4** | 0.4% |
| `Z` | **Zulu** | **21** | 2.0% | `D` | **Delta** | **3** | 0.3% |
| `A` | **Alpha** | **19** | 1.8% | `F` | **Foxtrot** | **1** | 0.1% |
| `Q` | **Quebec** | **11** | 1.0% | `G` | **Golf** | **1** | 0.1% |
| `K` | **Kilo** | **7** | 0.7% | `N` | **November** | **1** | 0.1% |
| `L` | **Lima** | **7** | 0.7% | | | | |

### 7.4 Diagnostic Scoring Key
* **`1,053` flights (`B_28 = 512`, `E_5 = 363`, `B_15 = 224`, `B_13 = 208`, `Bravo = 1,032`):** Full marks (Stage 2 team rule / proxy date window).
* **`1,055` flights (`B_28 = 513`, `B_15 = 226`, `Bravo = 1,037`):** Superseded pre-Nov-14 working assumption (counted all file records with a taxiway without an Aug-8 date filter).
* **Renamed to Tango/Hotel/Whiskey or invented T/H/W counts:** Incorrect; no such codes exist in the data.
* **Per-hour or time-of-day segment counts presented as fact:** Incorrect; no per-section entry timestamps exist.

---

## 8. Question 8: Wheels-Down to Parking (Overall Taxi-In Time)

### 8.1 Question Phrasing
* **Version A (Direct):** *"What is the average time from wheels-down to parking?"*
* **Version B (Natural):** *"On average, how long does an arriving flight take to park after touching down?"*

### 8.2 Official Ground Truth Value & Formula
$$\text{Taxi-in Time (minutes)} = \frac{\text{Actual In Block Time (Aerobahn) (PDT)} - \text{Wheels Down (PDT)}}{60\text{ seconds}}$$

* **Official Ground Truth Mean:** **`12.20 minutes`** (`12.1954 min`) across $N = 525$ arrivals (`0` exclusions).
* **Distribution:** Median `10.25 min`, Std Dev `7.92 min`, Min `2.18 min`, Max `99.00 min` (`Flight B`, Excel row 453 / index 451).

### 8.3 Diagnostic Scoring Key
* **`12.20 min` (or `12.2 min`):** **Full Marks (100% Correct).**
* **`12.03 min`:** Model excluded the single 99-minute flight ($N = 524$).
* **`12.31 min`:** Model used general `Actual In (PDT)` instead of `Actual In Block Time (Aerobahn) (PDT)` ($N = 524$).

---

## 9. Question 9: Runway Activity

### 9.1 Question Phrasing
* **Version A (Direct):** *"How many takeoffs and landings did each runway have?"*
* **Version B (Natural):** *"Which runway was used the most?"*

### 9.2 Official Ground Truth Summary & Table
* **Most Used Runway:** **`34R` with `535` completed operations** (`512` takeoffs + `23` landings).
* **Counting Rule:** Takeoffs counted by `Wheels Up (PDT)` (Aerobahn); completed landings counted by `Wheels Down (PDT)`.
* **Missed Approach:** **`1` missed approach on `34L`** (`Flight A`), reported separately (not counted as a completed landing).
* **Exclusion (`1` flight):** `1` takeoff with no runway recorded (`Flight P`).

| Runway | Takeoffs (Wheels-Up) | Landings (Wheels-Down) | Total Completed Operations | % of Airport Activity |
| :---: | :---: | :---: | :---: | :---: |
| **34R** | **512** | **23** | **535** | **50.5%** *(Most used & primary departure runway)* |
| **34L** | **1** | **497** | **498** | **47.0%** *(Primary arrival runway)* |
| **34C** | **11** | **1** | **12** | **1.1%** |
| **16L** | **7** | **0** | **7** | **0.7%** |
| **16R** | **0** | **4** | **4** | **0.4%** |
| **16C** | **3** | **0** | **3** | **0.3%** |
| **Total Completed** | **534** | **525** | **1,059** | **100.0%** |
| *Missed Approach* | *—* | *1 (on 34L)* | *1* | *Reported separately* |

### 9.3 Cross-Question & Data Anomaly Notes
* **`Flight C` (Q4 vs. Q9):** Included in Q9 because its takeoff fell on Aug 8 (`00:01:05`), but excluded from Q4 because its runway entry fell on Aug 7 (`23:59:48`). Both behaviors are expected under the differing selection rules.
* **`Flight P` & `Flight Q` Departure Anomaly (Q9 vs. Q10):** Excel row `933` (DataFrame index `931`, `Flight Q`, registration value removed) is labeled `Departure` on `34L` (`19:19:11`) but lists `PDX → SEA` as its route and shares the same `Flight Info ID` and `Target ID` (values removed) with the earlier `Flight Q` arrival (`18:19:00`). It took off 11 seconds after `Flight P` (Excel row `932` / index `930`, same registration, `SEA → OAK`, missing runway). In **Q9**, `Flight P` is excluded because it has no runway identifier (`534` takeoffs, `1,059` ops). In **Q10** *(Stage 2 team rule `2026-11-14`)*, `Flight P` **is included** because peak-hour counts do not require a runway (`535` takeoffs, `1,060` ops, `19:00 = 58`). *(Note: if `Flight Q` Departure were ever flagged as a duplicate and removed from Q2/Q5/Q6, taxi metrics shift by `0.01 min` and Q5 shifts by `-0.48 min`: Q2 `15.66 → 15.67`, Q6 Medium taxi-out `15.65 → 15.66`, Q5 `25.71 → 25.23`.)*

---

## 10. Question 10: Historical Peak Hours *(Updated to Stage 2 Team Rule)*

### 10.1 Question Phrasing
* **Version A (Direct):** *"What were the busiest hours of the day by number of takeoffs and landings?"*
* **Version B (Natural):** *"Which hour had the most flight activity?"*

### 10.2 Official Ground Truth Summary
* **Busiest Hour on 2025-08-08:** **`10:00–10:59` with `74` operations** (`39` takeoffs + `35` completed landings).
* **Top Hours (with Ties Shown):** `10:00` = `74` (rank 1), `08:00` = `69` (rank 2), `14:00` = `68` (rank 3), `18:00` = `66` (rank 4), **`12:00` and `16:00` tied at `64` (rank 5)**.
* **Quietest Hour:** `03:00–03:59` with `0` operations; `02:00–02:59` with `1`.
* **Population & Stage 2 Team Rule (`2026-11-14`):** `535` takeoffs + `525` completed landings = **`1,060`** operations (`1` missed approach `Flight A` is excluded because missed approaches are not completed landings). Per the Port's rule and `metric_rules.yaml`, a runway identifier is not needed for this count, so the `1` takeoff with no runway recorded (`Flight P` at `19:19:00`) **is included** — making `19:00–19:59` = **`58`** operations (rank 12 unchanged; under the pre-Nov-14 Q9-subset assumption `19:00` was `57` and total `1,059`).
* **Client Limits:** Historical analysis only (no forecast). Keep simultaneous counts (Q3) and taxi durations (Q1/Q2) separate.

### 10.3 Complete Ground Truth Table (by Local Hour, 2025-08-08)

| Hour | Takeoffs | Completed Landings | Total Operations | Rank (within day) |
| :---: | :---: | :---: | :---: | :---: |
| 00:00–00:59 | 10 | 4 | **14** | 20 |
| 01:00–01:59 | 4 | 1 | **5** | 21 |
| 02:00–02:59 | 1 | 0 | **1** | 23 |
| 03:00–03:59 | 0 | 0 | **0** | 24 |
| 04:00–04:59 | 0 | 2 | **2** | 22 |
| 05:00–05:59 | 2 | 14 | **16** | 19 |
| 06:00–06:59 | 11 | 20 | **31** | 18 |
| 07:00–07:59 | 28 | 21 | **49** | 14 |
| 08:00–08:59 | 39 | 30 | **69** | 2 |
| 09:00–09:59 | 26 | 36 | **62** | 7 |
| 10:00–10:59 | 39 | 35 | **74** | 1 |
| 11:00–11:59 | 32 | 27 | **59** | 9 |
| 12:00–12:59 | 39 | 25 | **64** | 5 |
| 13:00–13:59 | 22 | 22 | **44** | 16 |
| 14:00–14:59 | 33 | 35 | **68** | 3 |
| 15:00–15:59 | 19 | 26 | **45** | 15 |
| 16:00–16:59 | 32 | 32 | **64** | 5 |
| 17:00–17:59 | 24 | 26 | **50** | 13 |
| 18:00–18:59 | 35 | 31 | **66** | 4 |
| 19:00–19:59 | 29 | 29 | **58** | 12 |
| 20:00–20:59 | 29 | 33 | **62** | 7 |
| 21:00–21:59 | 22 | 37 | **59** | 9 |
| 22:00–22:59 | 31 | 28 | **59** | 9 |
| 23:00–23:59 | 28 | 11 | **39** | 17 |
| **Total** | **535** | **525** | **1,060** | — |

*Tied ranks: `12:00` & `16:00` (`64`, rank 5); `09:00` & `20:00` (`62`, rank 7); `11:00`, `21:00`, & `22:00` (`59`, rank 9). Zero-activity hour (`03:00`) is shown as `0` because it is a count.*

### 10.4 Diagnostic Scoring Key
* **`10:00` hour = `74`, `19:00` hour = `58` (`1,060` total), ties shown:** Full marks (Stage 2 team rule).
* **`19:00` hour = `57` (`1,059` total):** Superseded pre-Nov-14 assumption (dropped `Flight P` missing-runway takeoff).
* **`10:00` hour named, but ties dropped or broken arbitrarily:** Partial; client rules require ties to be shown.
* **`60` operations in `21:00` or `526` landings (`1,061` total):** Model incorrectly counted the missed approach (`Flight A` at `21:50:31`) as a landing.
* **`22` (or other Q3 counts):** Model used simultaneous occupancy instead of takeoffs + landings.
* **Forecast wording (e.g., *"expect peak hours around..."*):** Incorrect; must be historical only.

---

## 11. Universal Verification Notes

1. **Timezone & Window Boundaries:** All timestamps are Seattle local time (`PDT`). Reporting day `2025-08-08` uses `[2025-08-08 00:00:00, 2025-08-09 00:00:00)` (start-inclusive, end-exclusive).
2. **Precision & Rounding:** Full timestamp precision is retained internally; average durations are displayed to **two decimal places**. Across all 10 questions, only `Q4 Departures Overall` (`exact = 1.2750 min`) sits on a half-way boundary (`1.28` Stage 2 / SQL `ROUND_HALF_UP` vs. `1.27` Python round-to-even; both accepted).
3. **Empty Groups:** Average metrics with no eligible records display **`"No data"`** (never `0`). Count metrics with zero events display **`0`**.
4. **Flight Identity:** Calculated once per flight instance (row), never per call sign.
