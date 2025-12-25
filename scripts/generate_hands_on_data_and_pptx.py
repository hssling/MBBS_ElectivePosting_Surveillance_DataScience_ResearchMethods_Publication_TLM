from __future__ import annotations

import csv
import os
import random
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def _add_vendor_paths() -> None:
    """
    Use vendored sdists so we don't depend on pip/venv availability.
    """
    pptx_src = REPO_ROOT / "vendor" / "python-pptx-1.0.2" / "python_pptx-1.0.2" / "src"
    xlsxwriter_root = REPO_ROOT / "vendor" / "XlsxWriter-3.2.9" / "xlsxwriter-3.2.9"
    for p in [pptx_src, xlsxwriter_root]:
        if p.exists():
            sys.path.insert(0, str(p))


def _ensure_dirs() -> dict[str, Path]:
    base = REPO_ROOT / "materials" / "hands_on"
    datasets = base / "datasets"
    templates = base / "templates"
    out = REPO_ROOT / "materials" / "briefing"
    for d in [datasets, templates, out]:
        d.mkdir(parents=True, exist_ok=True)
    return {"base": base, "datasets": datasets, "templates": templates, "briefing": out}


def _write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for r in rows:
            writer.writerow(r)


def generate_templates(paths: dict[str, Path]) -> None:
    _write_csv(
        paths["templates"] / "line_list_template.csv",
        header=[
            "record_id",
            "case_uid",
            "disease_or_syndrome",
            "onset_date",
            "report_date",
            "epi_week",
            "age_years",
            "age_group",
            "sex",
            "village_or_ward",
            "reporting_unit",
            "lab_status",
            "sample_date",
            "outcome",
            "notes_non_identifiable",
        ],
        rows=[],
    )

    _write_csv(
        paths["templates"] / "codebook_template.csv",
        header=["variable", "description", "type", "allowed_values", "missing_code", "example"],
        rows=[
            ["record_id", "Row number (unique)", "integer", ">=1", "", "1"],
            ["case_uid", "Synthetic unique case id", "text", "UID format", "", "C-0001"],
            ["disease_or_syndrome", "Disease/syndrome name", "text", "ILI/AGE/AFI/Dengue/...", "", "ILI"],
            ["onset_date", "Date of symptom onset", "date", "YYYY-MM-DD", "", "2025-11-03"],
            ["report_date", "Date reported to unit/DSU", "date", "YYYY-MM-DD", "", "2025-11-04"],
            ["epi_week", "Epidemiological week", "integer", "1-53", "", "45"],
            ["age_years", "Age in years", "integer", "0-110", "NA", "23"],
            ["age_group", "Derived age band", "text", "0-4/5-14/15-44/45-59/60+", "NA", "15-44"],
            ["sex", "Sex", "text", "M/F/O/Unknown", "Unknown", "F"],
            ["village_or_ward", "Area name (de-identified)", "text", "Ward-1..Ward-n", "", "Ward-3"],
            ["reporting_unit", "Reporting unit name", "text", "PHC-A/PHC-B/UPHC-1/...", "", "PHC-A"],
            ["lab_status", "Lab confirmation status", "text", "NotDone/Pending/Positive/Negative", "NotDone", "Pending"],
            ["sample_date", "Sample collection date", "date", "YYYY-MM-DD", "NA", "2025-11-04"],
            ["outcome", "Outcome", "text", "Recovered/Admitted/Death/Unknown", "Unknown", "Recovered"],
        ],
    )

    _write_csv(
        paths["templates"] / "cleaning_log_template.csv",
        header=["timestamp", "dataset", "row_or_rule", "change_made", "reason", "done_by"],
        rows=[
            [
                datetime.now().isoformat(timespec="seconds"),
                "practice_surveillance_raw.csv",
                "RULE",
                "Define deduplication key",
                "To remove duplicate entries consistently",
                "StudentPair",
            ]
        ],
    )


def _age_group(age_years: int | None) -> str:
    if age_years is None:
        return "NA"
    if age_years <= 4:
        return "0-4"
    if age_years <= 14:
        return "5-14"
    if age_years <= 44:
        return "15-44"
    if age_years <= 59:
        return "45-59"
    return "60+"


def generate_practice_dataset(paths: dict[str, Path], seed: int = 7) -> None:
    random.seed(seed)
    diseases = ["ILI", "AGE", "AFI", "Dengue-like", "Malaria-like"]
    units = ["PHC-A", "PHC-B", "CHC-1", "UPHC-1"]
    wards = [f"Ward-{i}" for i in range(1, 9)]
    sexes = ["M", "F", "O"]

    start = date(2025, 10, 1)
    n = 220
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        onset = start + timedelta(days=random.randint(0, 60))
        report = onset + timedelta(days=random.randint(0, 5))
        age = random.choice(
            [random.randint(0, 80), random.randint(0, 80), None, -1, 999]  # inject errors
        )
        sex = random.choice(sexes + ["Unknown", ""])  # missing/unknown
        disease = random.choice(diseases)
        unit = random.choice(units + ["", "PHC-A "])  # whitespace / missing
        ward = random.choice(wards)

        lab_status = random.choice(["NotDone", "Pending", "Positive", "Negative", ""])  # missing
        sample_date = "" if lab_status in ["NotDone", ""] else str(report)
        outcome = random.choice(["Recovered", "Admitted", "Unknown", ""])

        rows.append(
            [
                i,
                f"C-{i:04d}",
                disease,
                str(onset),
                str(report),
                report.isocalendar().week,
                age if age is not None else "",
                _age_group(age) if isinstance(age, int) and age >= 0 and age <= 110 else "",
                sex,
                ward,
                unit,
                lab_status,
                sample_date,
                outcome,
                "synthetic record",
            ]
        )

    # Inject a few duplicates (same case_uid repeated)
    for j in range(5):
        dup = rows[random.randint(0, len(rows) - 1)].copy()
        dup[0] = n + j + 1
        rows.append(dup)

    _write_csv(
        paths["datasets"] / "practice_surveillance_raw.csv",
        header=[
            "record_id",
            "case_uid",
            "disease_or_syndrome",
            "onset_date",
            "report_date",
            "epi_week",
            "age_years",
            "age_group",
            "sex",
            "village_or_ward",
            "reporting_unit",
            "lab_status",
            "sample_date",
            "outcome",
            "notes_non_identifiable",
        ],
        rows=rows,
    )


def generate_outbreak_simulation(paths: dict[str, Path], seed: int = 11) -> None:
    random.seed(seed)
    start = date(2025, 11, 1)
    clusters = ["Village-A", "Village-B", "Village-C"]
    age_bands = ["0-4", "5-14", "15-44", "45-59", "60+"]
    n = 85

    rows: list[list[object]] = []
    for i in range(1, n + 1):
        onset = start + timedelta(days=int(random.gauss(7, 3)))
        onset = max(start, min(start + timedelta(days=20), onset))
        report = onset + timedelta(days=random.randint(0, 2))
        place = random.choices(clusters, weights=[0.55, 0.3, 0.15], k=1)[0]
        band = random.choices(age_bands, weights=[0.1, 0.25, 0.45, 0.12, 0.08], k=1)[0]
        sex = random.choice(["M", "F"])
        status = random.choices(["Suspected", "Probable", "Confirmed"], weights=[0.55, 0.25, 0.2], k=1)[0]
        hospitalized = random.choices(["Yes", "No"], weights=[0.15, 0.85], k=1)[0]
        outcome = "Recovered" if hospitalized == "No" else random.choices(["Recovered", "Death"], weights=[0.95, 0.05], k=1)[0]

        rows.append(
            [
                f"OB-{i:03d}",
                str(onset),
                str(report),
                place,
                band,
                sex,
                status,
                hospitalized,
                outcome,
            ]
        )

    _write_csv(
        paths["datasets"] / "outbreak_simulation.csv",
        header=[
            "case_uid",
            "onset_date",
            "report_date",
            "cluster",
            "age_group",
            "sex",
            "case_classification",
            "hospitalized",
            "outcome",
        ],
        rows=rows,
    )


@dataclass
class SlideSpec:
    title: str
    bullets: list[str]


def generate_briefing_pptx(paths: dict[str, Path]) -> Path:
    _add_vendor_paths()
    from pptx import Presentation  # type: ignore
    from pptx.util import Inches, Pt  # type: ignore

    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    title_and_content = prs.slide_layouts[1]
    title_only = prs.slide_layouts[5]

    slides: list[SlideSpec] = [
        SlideSpec(
            "Communicable Disease Surveillance Elective (15 Days)",
            [
                "Final Year MBBS | Community Medicine",
                "Theme: Public Health Intelligence, Data Visualization & Population Health Analytics",
                "Deliverables: project + presentation + portfolio",
            ],
        ),
        SlideSpec(
            "Why surveillance?",
            [
                "Early warning for outbreaks and unusual events",
                "Trend monitoring and seasonality",
                "Program monitoring (timeliness, completeness, response)",
                "Evidence for action at PHC/block/district level",
            ],
        ),
        SlideSpec(
            "Learning outcomes",
            [
                "Explain components/types/attributes of surveillance systems",
                "Apply case definitions and reporting processes",
                "Clean and document a line list (codebook + cleaning log)",
                "Analyze time–place–person; compute key indicators",
                "Visualize and communicate actionable findings",
                "Demonstrate confidentiality and professional field conduct",
            ],
        ),
        SlideSpec(
            "15-day plan (snapshot)",
            [
                "Days 1–4: concepts, case definitions, data quality, templates",
                "Days 5–6: field exposure (reporting unit + lab interface)",
                "Days 7–9: cleaning, indicators, visualization",
                "Days 10–11: signal detection + outbreak simulation",
                "Day 12: DSU/DSO visit and data review",
                "Days 13–15: project finalize + presentation + assessment",
            ],
        ),
        SlideSpec(
            "Field visits (what to observe)",
            [
                "Reporting workflow: registers → compilation → transmission",
                "Roles: MO/ANM/ASHA/staff nurse/data entry",
                "Deadlines and feedback loops",
                "Common data issues: missing variables, duplicates, delays",
            ],
        ),
        SlideSpec(
            "DSU/DSO office visit: data review",
            [
                "How district compiles weekly data and monitors indicators",
                "How signals are verified and how RRT is activated",
                "How lab data links back to line lists and decisions",
                "What feedback is given to reporting units",
            ],
        ),
        SlideSpec(
            "Data ethics and governance (mandatory)",
            [
                "No identifiable patient data in your files or slides",
                "Use anonymized datasets; keep raw copy read-only",
                "Secure storage; minimum necessary access",
                "Aggregated reporting in presentations",
            ],
        ),
        SlideSpec(
            "Mini-project: what you will do",
            [
                "Pick one surveillance question (trend/quality/place/signal/outbreak)",
                "Prepare: dataset + codebook + cleaning log",
                "Analyze: time–place–person + key indicators",
                "Communicate: 2–4 page report + 8–10 slide presentation",
            ],
        ),
        SlideSpec(
            "Your daily outputs (portfolio)",
            [
                "Daily reflection: what I did / what I learnt / next steps",
                "Attachments: templates, cleaned dataset, tables/figures",
                "Visit notes + recommendations (PHC and DSU/DSO)",
                "Final report and final slides",
            ],
        ),
        SlideSpec(
            "Assessment (summary)",
            [
                "Project report + analytic outputs: 40%",
                "Oral presentation + Q&A: 30%",
                "Portfolio/logbook + professionalism: 20%",
                "Pre–post test improvement: 10%",
            ],
        ),
        SlideSpec(
            "Ground rules for success",
            [
                "Document every data change (cleaning log)",
                "Always state denominators and limitations",
                "Prefer clear visuals and simple metrics",
                "Recommendations must be feasible and specific",
            ],
        ),
    ]

    # Title slide
    s0 = prs.slides.add_slide(title_only)
    s0.shapes.title.text = slides[0].title
    tx = s0.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(4.5)).text_frame
    tx.word_wrap = True
    for i, b in enumerate(slides[0].bullets):
        p = tx.add_paragraph() if i else tx.paragraphs[0]
        p.text = b
        p.level = 0
        p.font.size = Pt(26 if i == 0 else 22)

    # Remaining slides
    for spec in slides[1:]:
        slide = prs.slides.add_slide(title_and_content)
        slide.shapes.title.text = spec.title
        body = slide.shapes.placeholders[1].text_frame
        body.clear()
        for i, b in enumerate(spec.bullets):
            p = body.add_paragraph() if i else body.paragraphs[0]
            p.text = b
            p.level = 0
            p.font.size = Pt(22 if i == 0 else 20)

    out_path = paths["briefing"] / "Briefing_Surveillance_Elective_Day1.pptx"
    prs.save(out_path)
    return out_path


def main() -> None:
    paths = _ensure_dirs()
    generate_templates(paths)
    generate_practice_dataset(paths)
    generate_outbreak_simulation(paths)
    pptx_path = generate_briefing_pptx(paths)
    print("Generated:", pptx_path)


if __name__ == "__main__":
    main()

