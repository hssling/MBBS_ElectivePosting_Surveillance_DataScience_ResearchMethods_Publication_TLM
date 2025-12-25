# Student Notes: 15-Day Elective on Communicable Disease Surveillance

## 1) What you are expected to do in this elective
At the end of 15 days you will submit:
- A **mini-project report** (2–4 pages) answering a surveillance question.
- **Analytic outputs**: cleaned dataset, codebook, cleaning log, key tables/figures (or dashboard screenshots).
- A **presentation** (8–10 minutes) with actionable recommendations.
- A **portfolio/logbook** (daily reflections + skill checklist).

This elective is skill-based. You will be graded mainly on how you **handle real-world data** (quality, documentation, analysis choices) and how you **interpret findings** for decision-making.

---

## 2) Surveillance in one page
**Definition:** Ongoing, systematic collection, analysis, interpretation, and dissemination of health data for public health action.

**Why it matters**
- Detect outbreaks early (alerts, thresholds, unusual clusters).
- Monitor trends, seasonality, and geographic spread.
- Guide resource allocation (RRT, lab supplies, vaccines, IEC).
- Evaluate interventions (before/after or program performance).

**Types (simple examples)**
- **Passive:** routine reporting from facilities (commonest).
- **Active:** health staff actively seeks cases (during outbreaks).
- **Sentinel:** selected sites provide high-quality data.
- **Event-based:** rumors/media/community signals; requires verification.

**Key attributes (what to look for during DSU/DSO visit)**
- Simplicity (forms/process not overly complex)
- Flexibility (new disease/event can be added)
- Data quality (completeness, validity, consistency)
- Acceptability (staff willing to report)
- Sensitivity and PPV (how many true cases are captured vs false alarms)
- Timeliness (reporting speed)
- Representativeness (all areas/populations covered)
- Stability (reliable systems and staffing)

---

## 3) The surveillance workflow (what to map)
**A practical flow you should be able to draw**:
1. Case is seen in community/facility.
2. Case is recorded in a register/line list (paper or digital).
3. Report is compiled (daily/weekly).
4. Data is transmitted (email/app/portal).
5. DSU/DSO compiles and reviews.
6. Signals are discussed; verification/outbreak investigation initiated.
7. Feedback is sent back to reporting units.

**Your job during field/DSU visits:** Identify where delays and errors commonly happen (missing variables, late reporting, duplicate counts).

---

## 4) Case definitions and line lists
**Case definitions** standardize reporting:
- **Suspected:** clinical criteria
- **Probable:** clinical + epidemiological link
- **Confirmed:** laboratory confirmation (or defined confirmatory criteria)

**Line list = one row per case**
Minimum variables (recommended):
- Record ID (unique)
- Disease/syndrome
- Date of onset or reporting date; epidemiological week
- Age, sex
- Place: village/ward; reporting unit (SC/PHC/CHC/UPHC)
- Lab status and sample date (if applicable)
- Outcome (if applicable)

**Good line list principles**
- No free-text where coding is possible.
- Clear missing value rules (blank vs “Unknown”).
- Dates must be in a consistent format.
- Always maintain a **codebook**.

---

## 5) Data quality: what to check first
### 5.1 Completeness
For each key variable (age, sex, place, date), compute:
- % missing = (missing / total) × 100

### 5.2 Validity
- Age negative or extreme values (e.g., >110) → flag.
- Dates in the future or out of posting period → flag.
- Impossible combinations (e.g., “male” with “pregnant” variables if present).

### 5.3 Consistency
- Same ID with two different sex/age values → possible duplicate or entry error.
- Same case counted twice across units → deduplicate.

### 5.4 Timeliness (for weekly reporting)
- On-time reports / expected reports × 100

You should record every decision in a **cleaning log** so someone else can reproduce your results.

---

## 6) Core analyses you must be able to do
### 6.1 Time–Place–Person
- **Time:** weekly trend; epi curve (by onset date if available).
- **Place:** distribution by reporting unit or village/ward.
- **Person:** age groups, sex, special risk groups.

### 6.2 Common indicators (choose appropriate ones)
- **Count:** number of cases (good for quick monitoring).
- **Rate/incidence:** cases / population × 1,000 or 100,000 (better comparison).
- **Attack rate (outbreak):** cases / population at risk × 100.
- **CFR:** deaths / cases × 100 (only when outcome is relevant and reliable).

**Denominators are critical.** Always state the denominator source and limitations.

---

## 7) Visualization rules (for public health audiences)
- One slide/figure should answer one question.
- Label axes; show time period and unit.
- Use consistent color coding (age group, sex).
- Avoid 3D charts; avoid clutter.
- Always include a one-line interpretation under each figure:
  - “Cases increased from Wk 12–15, highest in PHC X, predominantly age 5–14.”

---

## 8) Signals and outbreaks (how to think)
**Signal:** unusual increase compared to expected baseline (could be real outbreak or artifact).
Common causes of false signals:
- sudden improvement in reporting (not true rise)
- duplicate entries
- change in case definition
- denominators changed

**Outbreak basics**
1. Verify diagnosis and confirm outbreak existence.
2. Define and identify cases.
3. Describe by time–place–person; develop hypotheses.
4. Implement control measures.
5. Communicate findings and document.

---

## 9) Data ethics and professionalism (non-negotiable)
- Never copy/share identifiable patient data.
- Use only anonymized datasets for your project outputs.
- Do not take photos of registers with names/addresses.
- Store datasets securely (password-protected if possible).
- In presentations, use aggregated results and de-identified examples.

---

## 10) What makes an “excellent” elective project
- Clear question and relevance to local action.
- Clean dataset + well-written codebook + transparent cleaning log.
- Correct indicators and justified denominators.
- Visuals that are easy to read.
- Interpretation that includes limitations and feasible recommendations.

