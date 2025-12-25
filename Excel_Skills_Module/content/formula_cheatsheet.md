# Excel Formula Cheat Sheet (Public Health Use Cases)

Use these as quick references while working with the module datasets.

## Core math & summaries
- `=SUM(range)` → total cases/stock.
- `=AVERAGE(range)` → mean value.
- `=MEDIAN(range)` → typical value when outliers exist (e.g., delay days).
- `=MIN(range)` / `=MAX(range)` → lowest/highest.
- `=ROUND(number, digits)` → clean rates (e.g., `=ROUND(rate*100000, 1)`).
- `=COUNT(range)` → counts numeric cells.
- `=COUNTA(range)` → counts non-empty cells (useful for completeness).

## Conditional aggregation (most used for surveillance)
- `=COUNTIF(range, criteria)`  
  Example: `=COUNTIF(Measles_Given, "Yes")`
- `=COUNTIFS(range1, crit1, range2, crit2, …)`  
  Example: `=COUNTIFS(District,"North District", Disease,"Dengue")`
- `=SUMIF(range, criteria, sum_range)`  
  Example: `=SUMIF(District,"North District", Cases)`
- `=SUMIFS(sum_range, range1, crit1, range2, crit2, …)`  
  Example: `=SUMIFS(Cases, District,"North District", Disease,"Dengue", Week, ">="&28, Week, "<="&35)`
- `=AVERAGEIF(range, criteria, average_range)` / `=AVERAGEIFS(...)`  
  Example: average weekly cases for a district.

## Logical functions (flags, classification)
- `=IF(test, value_if_true, value_if_false)`  
  Example: `=IF(report_delay_days<=2,"Timely","Late")`
- `=AND(test1, test2, …)` / `=OR(test1, test2, …)` / `=NOT(test)`  
  Example: `=IF(AND(BCG="Yes",OPV3="Yes",Measles="Yes"),"Fully immunized","Partial")`
- `=IFS(test1, value1, test2, value2, TRUE, default)`  
  Example: band a rate into `High/Moderate/Low`.
- `=IFERROR(value, fallback)`  
  Example: `=IFERROR(deaths/cases, 0)`

## Lookup & mapping (merge master lists)
- `=XLOOKUP(lookup_value, lookup_array, return_array, "Not found")` (recommended)  
  Example: map `FacilityCode` → `FacilityName`.
- `=VLOOKUP(lookup_value, table_array, col_index, FALSE)` (legacy)  
  Wrap with `IFERROR(...)` to avoid `#N/A`.
- `=INDEX(return_range, MATCH(lookup_value, lookup_range, 0))` (legacy)

## Text cleaning (messy line lists)
- `=TRIM(text)` → removes extra spaces.
- `=PROPER(text)` / `=UPPER(text)` / `=LOWER(text)` → standardize casing.
- `=SUBSTITUTE(text, old, new)` → replace values (e.g., `_` → space).
- `=LEFT(text, n)` / `=RIGHT(text, n)` / `=MID(text, start, n)` → parse IDs.
- `=SEARCH(find_text, within_text)` → find position (case-insensitive).
- `=TEXTJOIN(delimiter, TRUE, a, b, c, …)` → combine fields into labels/IDs.

## Dates (age, timeliness, monthly cutoffs)
- `=TODAY()` → current date.
- `=DATEDIF(start_date, end_date, "m")` → age in months (immunization logic).
- `=YEAR(date)` / `=MONTH(date)` → grouping.
- `=EOMONTH(date, months)` → month-end for monthly summaries.

