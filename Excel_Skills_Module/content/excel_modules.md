# Excel Skills for Public Health

## Module 1: Data Cleaning in Field Surveys
**Dataset:** `health_worker_messy.csv`

Field data collected from various sources is often inconsistent. In this module, you will clean a dataset merged from different Community Health Worker surveys.

### Skills Covered:
1.  **Standardizing Text**: Using `TRIM` and `PROPER` to fix names.
2.  **Logic Cleaning**: Standardizing Village names (e.g., "Rampur" vs "rampur " vs "RAMPUR").
3.  **Data Extraction**: Removing text from numeric fields (e.g. converting "45 homes" to `45`).
4.  **Date Normalization**: Fixing inconsistent date formats.

### Exercises:
1.  Open `health_worker_messy.csv`.
2.  Clean the **Worker Name** column: Remove leading spaces and fix capitalization.
3.  Clean **Village Name**: Ensure all entries are consistently formatted (e.g., all Title Case) to allow for proper grouping later.
4.  Extract the number from **Households Surveyed** using `Flash Fill` or `Text to Columns`.
5.  Format **Date of Visit** to a uniform `dd-mmm-yy` format.

---

## Module 2: Immunization Logic & coverage
**Dataset:** `child_immunization.csv`

Use logical formulas to determine if children are up-to-date with their vaccination schedule based on their records.

### Skills Covered:
1.  **Date Calculations**: Calculating Age in Months (`DATEDIF` or simple subtraction).
2.  **Logical Functions**: `AND`, `OR`, `IF` to check multiple criteria.
3.  **Count Functions**: `COUNTIF` to calculate coverage rates.

### Exercises:
1.  Calculate **Age in Months** for each child based on `DOB` and today's date.
    *   Formula: `=DATEDIF(C2, TODAY(), "m")`
2.  Determine **"Fully Immunized"** status:
    *   A child is fully immunized if they have received BCG, Measles, and all 3 OPV doses.
    *   Formula: `=IF(AND(D2="Yes", E2="Yes", F2="Yes", G2="Yes", H2="Yes"), "Fully Immunized", "Partial")`
3.  Calculate the **Measles Coverage Rate**:
    *   Formula: `=COUNTIF(H:H, "Yes") / COUNTA(H:H)` (formatted as %)

---

## Module 3: Disease Surveillance Dashboard
**Dataset:** `disease_surveillance.csv`

Analyze the outbreak patterns of communicable diseases across districts to inform public health interventions.

### Skills Covered:
1.  **Pivot Tables**: Aggregating cases by Disease and District.
2.  **Epidemic Curves**: Plotting cases over time (Weeks) to identify outbreaks.
3.  **Slicers**: Filtering the dashboard by Specific Disease or Age Group.

### Exercises:
1.  Create a **Pivot Table** showing `Count of Case ID` broken down by `District` (Rows) and `Disease` (Columns).
2.  Visualize the data with a **Stacked Bar Chart** to compare disease burden across districts.
3.  Create a second Pivot Table for an **Epicurve**: Rows = `Week Number`, Values = `Count of Case ID`. Insert a **Line Chart**.
4.  Add a **Slicer** for `Disease` to let users switch between viewing Dengue trends vs Malaria trends.

---

## Module 4: Common Excel Formulas & Logical Functions (Toolkit)
Use this module alongside the **Interactive Formula Lab** in `Excel_Skills_Module/web/index.html` (or the offline single-file page `Excel_Skills_Module/web/excel_interactive_standalone.html`).

### Skills Covered (most-used in public health work)
**Core math/statistics**
- `SUM`, `AVERAGE`, `MIN`, `MAX`, `ROUND`

**Conditional aggregation (for weekly/monthly summaries)**
- `COUNTIF`, `COUNTIFS`
- `SUMIF`, `SUMIFS`
- `AVERAGEIF`, `AVERAGEIFS`

**Logical functions (for classification, flags, eligibility)**
- `IF`, `IFS`
- `AND`, `OR`, `NOT`
- `IFERROR` (for clean dashboards)

**Lookup (for mapping codes to names, merging master lists)**
- `XLOOKUP` (recommended)
- `VLOOKUP` (legacy)
- `INDEX` + `MATCH` (legacy but flexible)

**Text cleaning (for messy line lists)**
- `TRIM`, `PROPER`, `UPPER`, `LOWER`
- `LEFT`, `RIGHT`, `MID`
- `FIND`/`SEARCH`, `SUBSTITUTE`

**Dates (for timeliness, age, month/quarter grouping)**
- `TODAY`, `DATEDIF`
- `YEAR`, `MONTH`, `EOMONTH`

### Exercises (quick practice)
1. **Coverage flag (IF + AND)**
   - Build a `Fully_Immunized` column in `child_immunization.csv` using `IF` + `AND` across all required doses.
2. **Completeness (%) using COUNTIF**
   - Compute `% reports received` = `COUNTIF(Received, "Yes") / COUNTA(Expected)`.
3. **District–disease total using SUMIFS**
   - From `disease_surveillance.csv`, compute total cases for `Disease="Dengue"` and `District="North District"`.
4. **Facility name mapping with XLOOKUP**
   - Create a small master table of facility codes → names, then use `XLOOKUP` to populate `FacilityName` in your line list.
5. **Error-proof rate with IFERROR**
   - Compute `CFR = deaths/cases` and wrap with `IFERROR` to avoid divide-by-zero errors.

---

## Module 5: Data Quality Checks & Validation (Prevent errors early)
**Dataset:** `hr_messy_data.csv`

This module focuses on preventing bad entries and catching common data issues before analysis.

### Skills Covered:
1. **Data Validation (lists/ranges)**: Restrict allowed values (e.g., Department list).
2. **Conditional Formatting**: Highlight blanks, duplicates, or out-of-range values.
3. **Type conversion**: Cleaning currency/text numbers (e.g., "$43,248" → 43248).
4. **QA flags**: Create rule-based checks (future dates, missing department, salary outside band).

### Exercises:
1. Convert **Salary** from text currency to a numeric column (remove `$` and commas, then convert to number).
2. Create a **Department** dropdown list using **Data Validation** (Sales/HR/IT/Marketing/Finance).
3. Use **Conditional Formatting** to highlight:
   - Blank names
   - Future **Join Date**
   - Duplicate **EmpID**
4. Add a `QA_Flag` column using `IF`/`OR` (e.g., missing department OR future join date → "Check").

---

## Module 6: Scores, Grading & Quick Reports (Workshop/class reporting)
**Dataset:** `student_grades.csv`

Build a simple score report with summary statistics and a quick visualization.

### Skills Covered:
1. **Row totals and averages**: `SUM`, `AVERAGE`
2. **Pass/Fail and grading**: `IF`, `IFS`
3. **Ranking**: `RANK.EQ`
4. **Charts**: Column chart / histogram-style summaries

### Exercises:
1. Add `Total` = `SUM(Math:History)` and `Average` per student.
2. Add `Result` = Pass/Fail using a cutoff (e.g., Average ≥ 60).
3. Rank students by Total using `RANK.EQ`.
4. Create a chart comparing subject-wise class averages.

---

## Module 7: Pivot KPIs & Slicer Practice (Transaction-style dataset)
**Dataset:** `sales_data.csv`

Practice pivot summaries and dashboard-style KPIs (the same patterns used in health program reporting).

### Skills Covered:
1. **Excel Tables** (Ctrl+T) for clean pivots
2. **Pivot Tables**: totals by Region/Category/Sub-category
3. **Calculated fields**: simple KPIs (e.g., Profit Margin)
4. **Slicers**: interactive filters for a dashboard sheet

### Exercises:
1. Convert the dataset into an **Excel Table** and create a Pivot Table:
   - Rows: `Region`, Columns: `Category`, Values: `Sum of Sales`
2. Create a second Pivot Table:
   - Rows: `Category`, Values: `Sum of Profit` and `Sum of Sales`
   - Add a calculated field `Profit Margin = Profit / Sales` (use `IFERROR` if needed).
3. Add **Slicers** for `Region` and `Category`, and connect them to your pivots.
