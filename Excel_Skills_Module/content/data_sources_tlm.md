# Teaching–Learning Material (TLM): Public Health Data Sources & Excel Use

## Learning outcomes
By the end of this guide, you should be able to:
- Identify common public health data sources and what they are used for.
- Explain why data quality matters for decisions (coverage, outbreaks, staffing, financing).
- Apply practical Excel methods to import, clean, validate, summarize, and report data responsibly.

---

## 1) What is a “data source” in public health?
A **data source** is where your numbers come from: registers, forms, systems, surveys, or laboratory reports. Data sources are usually collected for operations first (service delivery), then reused for analysis and decision-making.

In this Excel module, you practice with datasets that **simulate real public health tables**:
- Field survey line-lists (`health_worker_messy.csv`)
- Child immunization registers (`child_immunization.csv`)
- Surveillance case line-lists (`disease_surveillance.csv`)
- HR/admin datasets (`hr_messy_data.csv`)
- Training/reporting datasets (`student_grades.csv`, `sales_data.csv`) to practice common summary patterns

---

## 2) Common public health data sources (and what you use them for)

### A. Routine health facility sources
- **OPD/IPD registers**: patient counts, diagnoses, admissions, outcomes.
- **Immunization registers**: due lists, coverage, defaulters.
- **Maternal/child health registers**: ANC, delivery outcomes, PNC follow-up.
- **Stock/commodity registers**: vaccine/logistics stock-outs and forecasting.

**Typical Excel outputs**
- Monthly service summaries, coverage (%) by facility/area.
- Dropout/defaulter lists and follow-up tracking.

### B. Surveillance sources
- **Case line-list** (ID, date, age, location, symptoms/lab/outcome).
- **Weekly reporting formats** (IDSP-style weekly counts).
- **Laboratory results** (test type, result date, confirmation status).

**Typical Excel outputs**
- Epi curves (cases by week/date).
- Hotspot maps (by district/block) using summarized tables.
- Alert thresholds (cases above baseline).

### C. Community and field data sources
- **Household surveys** (coverage, risk factors, KAP).
- **Community health worker reports** (home visits, follow-ups).

**Typical Excel outputs**
- Cleaning messy text (names/villages), standardizing dates.
- Counting/summing by village/worker, data completeness checks.

### D. Program monitoring and administrative sources
- **HR rosters**: staffing, joining dates, cadres, attendance.
- **Finance/procurement**: budgets, utilization, procurement timelines.

**Typical Excel outputs**
- Staffing gaps, joining-date anomalies, salary cleaning (text → numbers), QA flags.

### E. Periodic surveys and research
- **NFHS/DHS**, **censuses**, **special studies**.

**Typical Excel outputs**
- Indicator dashboards, comparisons over time/regions (usually after cleaning/aggregation).

---

## 3) Why data quality matters (and what “quality” means)
Bad data can produce confident-looking but wrong decisions (e.g., “coverage is 95%” when denominators are wrong).

### Key dimensions of data quality
- **Completeness**: missing values, missing rows, missing weeks.
- **Accuracy**: correct values (no typos, correct units).
- **Consistency**: same format and spelling (e.g., “Shivpur” vs “shivpur ”).
- **Timeliness**: up-to-date reporting.
- **Validity**: values fall in allowed ranges (age not negative, dates not in future).
- **Uniqueness**: no duplicates where IDs should be unique.

---

## 4) How to use Excel safely and effectively with public health data

### Step 1 — Import/structure
- Use **Excel Tables (Ctrl+T)** for clean ranges and structured references.
- Keep a **Raw** sheet and a **Clean** sheet (don’t overwrite original).
- Standardize column names (no trailing spaces; consistent case).

### Step 2 — Clean common problems (examples used in this module)
- Extra spaces: `TRIM`
- Standardize case: `PROPER`, `UPPER`, `LOWER`
- Replace characters: `SUBSTITUTE` (e.g., `_` → space)
- Extract numbers from text: Flash Fill / `VALUE` after cleaning
- Dates: convert to a consistent date format; avoid mixed `dd-mm-yyyy` and `yyyy/mm/dd`

### Step 3 — Validate and QA (must-do for real work)
Create quick QA checks:
- Duplicate IDs: conditional formatting or helper `COUNTIF`
- Future dates: `IF(Date > TODAY(), "Check", "")`
- Out-of-range ages/weights: `IF(OR(Age<0, Age>110), "Check", "")`
- Missing required fields: `IF(OR(Name="", District=""), "Missing", "")`

Use **Data Validation** for fixed lists (districts, departments, Yes/No).

### Step 4 — Summarize and analyze
- Use **Pivot Tables** to summarize quickly (counts/sums by district/week/sex).
- Use `COUNTIFS`/`SUMIFS` for reproducible indicator formulas.
- Use charts for trends (line charts for weeks; bar charts for district comparisons).

### Step 5 — Report and document
Minimum documentation to keep with every dataset:
- Data source name + time period + geography
- Data dictionary (what each column means + units)
- Cleaning steps (what was changed and why)
- Known limitations (missing facilities, under-reporting)

---

## 5) Ethics and data protection (important)
- Remove personal identifiers where not required (names, phone numbers, addresses).
- Use unique IDs instead of names in analysis files.
- Share only what is necessary (principle of least data).
- Protect files (password-protect if required; avoid sending sensitive data on insecure channels).

---

## 6) Mini-practice (aligned with this module)

### Practice A — Field survey cleaning (`health_worker_messy.csv`)
1. Standardize worker and village names (`TRIM` + `PROPER`).
2. Extract numeric households from text (Flash Fill).
3. Create a pivot: Rows = Village, Values = Sum of households.

### Practice B — Immunization coverage (`child_immunization.csv`)
1. Compute age in months from DOB (`DATEDIF`).
2. Flag fully immunized (`IF` + `AND` across doses).
3. Coverage % = `COUNTIF(Measles_Given,"Yes")/COUNTA(Measles_Given)`.

### Practice C — Surveillance summary (`disease_surveillance.csv`)
1. Create epi curve: Week Number → Count of Case ID.
2. Create district–disease pivot and identify highest district.
3. Add a QA rule: flag missing district or invalid week.

---

## Quick checklist (copy into your workbook)
- [ ] Raw data preserved (no edits)
- [ ] Dates standardized (true Excel dates)
- [ ] Text standardized (spaces + consistent spelling)
- [ ] Duplicates checked (IDs)
- [ ] Missing fields flagged
- [ ] Summary created (pivot / SUMIFS / COUNTIFS)
- [ ] Chart added for trend/comparison
- [ ] Notes documented (source + time period + cleaning)

