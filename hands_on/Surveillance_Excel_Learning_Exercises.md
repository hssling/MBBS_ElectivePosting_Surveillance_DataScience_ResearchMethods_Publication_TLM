# Excel Learning Exercises (Disease-Specific Surveillance)

These exercises use the **synthetic** (non-identifiable) datasets in:
`materials/hands_on/datasets/disease_specific_surveillance/`

For each topic you get:
- a **raw line list** (`*_raw.csv`)
- an **analysis output** you can use as an answer key (`*_analysis_output.csv`)

## Before you start (common steps)
1. In Excel: `Data` → `Get Data` → `From Text/CSV` → import a `*_raw.csv`.
2. Confirm data types:
   - Dates = Date (not text)
   - Percentages = Number/Percent
   - IDs/districts = Text
3. Add a new column `report_delay_days` if missing: `=[@report_date]-[@onset_date]` (or disease-specific onset field).
4. Create a PivotTable from the full dataset (`Insert` → `PivotTable`).
5. Compare your PivotTable results with the matching `*_analysis_output.csv`.

Tip: Use consistent cutoffs for “timely” reporting in your calculations (e.g., `<=2 days` for syndromic reporting, `<=7 days` where appropriate).

---

## 1) AFP Surveillance (Acute Flaccid Paralysis)
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/afp_surveillance_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/afp_surveillance_analysis_output.csv`

**Exercises**
1. Create a PivotTable: `district` (rows) × `case_id` (count).
2. Calculate key indicators by district:
   - `% investigated within 48h`: `investigation_delay_days<=2`
   - `% adequate stool`: `stool_adequate="Yes"`
   - `confirmed polio` and `polio compatible` counts by `final_classification`
   - `% 60-day follow-up done`: `followup_60d_done="Yes"`
3. Build a simple dashboard sheet:
   - KPI cards (overall totals + overall % adequate stool)
   - Bar chart: `adequate_stool_pct` by district

**Check**
- Your district totals and percentages should match the analysis output file.

---

## 2) Measles / Fever-Rash Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/measles_fever_rash_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/measles_fever_rash_analysis_output.csv`

**Exercises**
1. PivotTable: `district` + `epi_week` (rows) × `suspected_cases` (count of `case_id`).
2. Add calculated fields (or helper columns with `COUNTIFS`):
   - `specimens_collected_pct`
   - `igm_positive` count
   - `confirmed_cases` count (`final_classification="Confirmed"`)
   - `% reported within 48h` (`report_delay_days<=2`)
3. Make a line chart: `confirmed_cases` by `epi_week` (filter to one district) and interpret peaks.

**Check**
- Compare with `measles_fever_rash_analysis_output.csv`.

---

## 3) ADD Surveillance (Acute Diarrhoeal Disease)
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/add_surveillance_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/add_surveillance_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `epi_week`:
   - Total cases
   - `% severe dehydration`
   - `% admitted`
   - `cholera_positive` count (`culture_result="V. cholerae"`)
2. Create a “risk flag” column:
   - Flag “High severity week” if `severe_dehydration_pct>=10` OR `cholera_positive>=2`.
3. Interpretation write-up (3–5 lines):
   - Which districts/weeks show potential cholera signal? What would you verify next?

---

## 4) ARI Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/ari_surveillance_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/ari_surveillance_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `epi_week`:
   - Total ARI cases
   - `% pneumonia` and `% severe pneumonia`
   - `% SpO2 < 90`
2. Create a referral profile:
   - Compare `referred_pct` between districts; interpret whether higher referral could reflect higher severity or better triage.

---

## 5) JE / AES Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/je_aes_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/je_aes_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `report_month`:
   - AES cases
   - `je_cases` (JE IgM positive)
   - `% specimen collected` (`specimen_date` not blank)
2. Build a chart:
   - Clustered columns: AES vs JE cases by month (one district).
3. Interpretation:
   - If JE positivity rises but specimen collection falls, what operational issues might explain it?

---

## 6) Leprosy Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/leprosy_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/leprosy_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `report_quarter`:
   - Cases reported, `new_cases`
   - `% MB` (`case_type_pb_mb="MB"`)
   - `% child cases` (`child_case="Yes"`)
   - `% grade 2 disability` (`disability_grade=2`)
2. Create an “early detection score” per district:
   - Higher score if `g2d_pct` is low AND `child_case_pct` is non-zero AND `median_report_delay_days` is low.

---

## 7) Dengue Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/dengue_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/dengue_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `report_month`:
   - Suspected cases, confirmed cases
   - Positivity rate (`confirmed/suspected`)
   - `% warning signs`, `% admitted`
2. Chart:
   - Line chart of suspected cases by month (all districts as separate lines).
3. Interpretation:
   - Does the trend show seasonality? Which months should preparedness activities start?

---

## 8) Malaria Surveillance
**Files**
- `materials/hands_on/datasets/disease_specific_surveillance/malaria_raw.csv`
- `materials/hands_on/datasets/disease_specific_surveillance/malaria_analysis_output.csv`

**Exercises**
1. PivotTable by `district` + `report_month`:
   - Suspected cases, lab-confirmed cases
   - `% Pf among confirmed`
   - `% severe malaria`
2. Create a pivot chart (stacked columns):
   - Pf/Pv/Mixed counts by month for one district.
3. Interpretation:
   - If Pf% increases, what changes in treatment/stock planning might be needed?

---

## Suggested submission (for practice)
- 1 Excel workbook containing:
  - Raw data sheet
  - Pivot tables + charts
  - A 1-page dashboard
  - A short interpretation paragraph (per surveillance area)

