# Pair Projects (8 students → 4 pairs) – Communicable Disease Surveillance

**Instructions (common to all pairs)**
- Use **anonymized** routine surveillance data (preferred) or faculty-provided synthetic data.
- Maintain: `raw/`, `clean/`, `outputs/`, `docs/` folders.
- Submit: cleaned dataset + codebook + cleaning log + 2–4 page report + 8–10 slide deck.
- In slides, use **aggregated** results only (no line-list screenshots with identifiers).

---

## Pair allocation (edit names)
- **Pair 1:** Student 1 + Student 2
- **Pair 2:** Student 3 + Student 4
- **Pair 3:** Student 5 + Student 6
- **Pair 4:** Student 7 + Student 8

---

## Project 1 (Pair 1): Timeliness + completeness scorecard for weekly reporting
**Public health question:** Which reporting units have the lowest timeliness/completeness, and what are feasible fixes?

**Minimum data needed**
- List of reporting units (expected reports per week)
- Weekly reports received (yes/no) with receipt date/time (or proxy)
- Weekly disease/syndrome totals (optional; for context)

**Methods**
- Define the reporting window and “on-time” cutoff.
- Compute:
  - Timeliness (%) by unit and by week
  - Completeness (%) by unit and by week
- Identify bottom 3 units and patterns (consistent vs occasional delays).

**Key outputs**
- One “traffic-light” scorecard table (unit × timeliness/completeness)
- Trend plot of overall timeliness over time
- A short root-cause narrative (process gaps, staffing, connectivity, feedback)
- 3 recommendations with: responsible person/unit + timeline

**Pair roles**
- Student A: data cleaning + calculations + tables
- Student B: field/DSU notes + interpretation + recommendations + slide polishing

---

## Project 2 (Pair 2): Time–person trend of ILI/AGE/AFI over 6–12 months
**Public health question:** What are the trends and seasonal peaks, and which age groups contribute most?

**Minimum data needed**
- Weekly case counts (ILI or AGE or AFI) for 6–12 months
- Age group (or age) distribution (weekly or monthly)
- Denominator (catchment population) if available for rates

**Methods**
- Create weekly trend and moving average (optional).
- Stratify by age group (0–4, 5–14, 15–44, 45–59, 60+).
- If denominator available, compute weekly rates per 1,000 or 100,000.

**Key outputs**
- Weekly trend chart (with peaks highlighted)
- Age group contribution chart (stacked or small multiples)
- 2–3 interpretations linked to action (e.g., IEC timing, supplies, staffing)
- Limitations: reporting changes, case definition changes, denominator uncertainty

**Pair roles**
- Student A: trend tables + graphs
- Student B: age-stratified analysis + interpretation + write-up

---

## Project 3 (Pair 3): Place analysis—high-burden areas for a selected syndrome/disease
**Public health question:** Which reporting units/areas contribute most cases, and is the pattern stable or shifting?

**Minimum data needed**
- Case counts by reporting unit and week/month (line list or aggregated)
- Area identifiers (PHC/ward/village)
- Denominator by unit (preferred) OR OPD attendance (proxy)

**Methods**
- Rank units by cumulative counts and by rates (if denominator).
- Compare two periods (e.g., first 3 months vs last 3 months) for shifting patterns.
- Validate whether high burden could be due to higher reporting rather than true incidence (context from field notes).

**Key outputs**
- Top 5 units table with counts (and rates if possible)
- One place-based visualization (bar chart or simple map if available)
- Recommendations for targeted action (surge support, focused IEC, vector control/referral link)

**Pair roles**
- Student A: unit-wise dataset prep + ranking tables
- Student B: period comparison + interpretation + recommendations

---

## Project 4 (Pair 4): Signal detection and verification plan using weekly thresholds
**Public health question:** Which weeks/units show unusual increases, and how should they be verified?

**Minimum data needed**
- Weekly counts for a syndrome/disease for at least 12 weeks (more is better)
- Reporting unit identifiers
- Notes on reporting changes/outages (if known)

**Methods (simple threshold options)**
- Mean + 2SD of previous 4–8 weeks, or
- Percentile threshold (75th/90th) from baseline weeks

**Verification checks**
- Look for duplicates and missingness spikes
- Check if case definition changed
- Check reporting completeness that week
- Cross-check with lab data or facility notes if available

**Key outputs**
- “Alert table” listing week/unit crossing threshold
- Short signal note template filled for 1–2 signals
- A verification and response flow (who calls whom; what data to recheck; when to escalate to RRT)

**Pair roles**
- Student A: threshold calculations + alert table
- Student B: verification checklist + response plan narrative + slides

---

## If routine surveillance data access is limited
Use synthetic data in `materials/hands_on/datasets/` for method demonstration, and use DSU/DSO discussions/visit notes for system-level recommendations.

