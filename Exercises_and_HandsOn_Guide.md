# Exercises + Hands-on Guide (with practice datasets)

This guide links to the datasets/templates in `materials/hands_on/`. All practice data are synthetic.

---

## Folder structure (recommended for each pair)
Create:
- `raw/` (read-only copy)
- `clean/`
- `outputs/` (tables/figures)
- `docs/` (codebook, cleaning log, report)

---

## Exercise 1: Case definitions (30–45 min)
**Objective:** Apply standard case definitions consistently.

**Task**
1. Faculty provides 5–8 vignettes of suspected cases.
2. For each vignette, classify: **Not a case / Suspected / Probable / Confirmed**.
3. List which criteria were met.

**Output**
- Completed case-definition worksheet in your portfolio.

---

## Exercise 2: Build a line list + codebook (45–60 min)
**Objective:** Design a minimum dataset for surveillance.

**Files**
- `materials/hands_on/templates/line_list_template.csv`
- `materials/hands_on/templates/codebook_template.csv`

**Task**
1. Open the line list template; add 10 dummy rows (de-identified).
2. Complete the codebook: data type, allowed values, missing codes.

**Output**
- `docs/codebook_v1.csv`
- `raw/line_list_dummy.csv`

---

## Exercise 3: Data quality audit (60–90 min)
**Objective:** Measure completeness/validity/consistency.

**File**
- `materials/hands_on/datasets/practice_surveillance_raw.csv`

**Task**
1. Make a copy to `raw/` and keep it unchanged.
2. Compute % missing for: `age_years`, `sex`, `reporting_unit`, `report_date`.
3. Flag invalid values (age out of range; report_date outside period; unknown codes not per codebook).
4. Identify duplicates using a rule you document (example key: name not used; instead use `case_uid` + date + unit).

**Output**
- Data quality summary table in `outputs/data_quality_summary.csv`
- Issues log in `docs/issues_log.md`

---

## Exercise 4: Data cleaning + cleaning log (90–120 min)
**Objective:** Produce a cleaned dataset that is reproducible.

**Files**
- `materials/hands_on/templates/cleaning_log_template.csv`
- `materials/hands_on/datasets/practice_surveillance_raw.csv`

**Task**
1. Define cleaning rules (missing handling, recoding, deduplication).
2. Apply the rules and record every change in the cleaning log.
3. Create derived variables:
   - `age_group` (0–4, 5–14, 15–44, 45–59, 60+)
   - `epi_week` (week number or ISO week)

**Output**
- `clean/practice_surveillance_clean.csv`
- `docs/cleaning_log.csv`
- `docs/codebook_v2.csv`

---

## Exercise 5: Descriptive analysis (60–90 min)
**Objective:** Create time–place–person outputs.

**File**
- `clean/practice_surveillance_clean.csv`

**Task**
1. Time: weekly counts by disease/syndrome.
2. Person: age group × disease; sex × disease.
3. Place: reporting unit × disease.

**Output**
- `outputs/weekly_trend_table.csv`
- `outputs/person_tables.csv` (or separate tables)
- `outputs/place_table.csv`

---

## Exercise 6: Visualization (60–90 min)
**Objective:** Create plots that support decisions.

**Task**
1. Make at least:
   - 1 trend chart (weekly line or bar)
   - 1 stratified chart (age group or sex)
   - 1 place-based table/plot (top units)
2. Write a 1-line interpretation under each figure in your report draft.

**Output**
- Charts saved as images in `outputs/figures/` (PNG preferred) or screenshots in portfolio.

---

## Exercise 7: Signal detection (45–60 min)
**Objective:** Identify potential alerts and verify.

**Task (simple, acceptable approaches)**
- Baseline = previous 4 weeks mean; alert if current week > mean + 2×SD, **or**
- Baseline = median; alert if current week > 75th/90th percentile.

**Output**
- `docs/signal_note.md` including: what triggered, where, who, data quality checks, and next actions.

---

## Exercise 8: Outbreak simulation (90–120 min)
**Objective:** Practice outbreak description and control measures.

**File**
- `materials/hands_on/datasets/outbreak_simulation.csv`

**Task**
1. Apply case definition and build an outbreak line list.
2. Make an epi curve (by onset date).
3. Calculate overall and subgroup attack rates (age group; classroom/village/ward as provided).
4. Propose control measures (immediate/short/long term).

**Output**
- `outputs/outbreak_epi_curve.png` (or screenshot)
- `outputs/attack_rates.csv`
- `docs/control_plan.md`

