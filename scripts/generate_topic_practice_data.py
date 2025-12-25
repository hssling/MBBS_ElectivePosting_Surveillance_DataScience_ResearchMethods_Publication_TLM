from __future__ import annotations

import csv
import os
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"


def _write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    # Many environments mount the workspace on a filesystem that can deny overwrites
    # (e.g., Windows mounts). Avoid rewriting existing synthetic files unless forced.
    if path.exists() and (os.environ.get("FORCE_OVERWRITE") != "1"):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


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


def _pick_date(start: date, days: int) -> date:
    return start + timedelta(days=random.randint(0, days))


def _epi_week(d: date) -> int:
    return d.isocalendar().week


def _norm_str(v: Any) -> str:
    s = "" if v is None else str(v)
    s = s.strip()
    return s


def _norm_sex(v: Any) -> str:
    s = _norm_str(v).upper()
    if s in {"M", "F", "O"}:
        return s
    return "Unknown"


def _norm_yes_no(v: Any) -> str:
    s = _norm_str(v).lower()
    if s in {"yes", "y", "1", "true"}:
        return "Yes"
    if s in {"no", "n", "0", "false"}:
        return "No"
    return "Unknown"


def _parse_int(v: Any) -> int | None:
    s = _norm_str(v)
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def _valid_age(v: Any) -> int | None:
    age = _parse_int(v)
    if age is None:
        return None
    if 0 <= age <= 110:
        return age
    return None


def _norm_unit(v: Any) -> str:
    s = _norm_str(v)
    return s if s else "Unknown"


def _norm_ward(v: Any) -> str:
    s = _norm_str(v)
    return s if s else "Unknown"


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"Missing header in {path}")
        rows = [dict(r) for r in reader]
        return list(reader.fieldnames), rows


def _write_dicts(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fieldnames})


def _date_diff_days(a: str, b: str) -> int | None:
    try:
        da = date.fromisoformat(a)
        db = date.fromisoformat(b)
    except ValueError:
        return None
    return (db - da).days


@dataclass(frozen=True)
class Unit:
    name: str
    ward: str
    population: int
    under15_population: int


UNITS: list[Unit] = [
    Unit("PHC-A", "Ward-1", 42000, 11800),
    Unit("PHC-B", "Ward-2", 38000, 10400),
    Unit("CHC-1", "Ward-3", 75000, 20500),
    Unit("UPHC-1", "Ward-4", 56000, 14500),
]


def generate_denominators() -> None:
    rows = [[u.name, u.ward, u.population, u.under15_population] for u in UNITS]
    _write_csv(
        TOPIC_ROOT / "common" / "denominators_reporting_unit.csv",
        header=["reporting_unit", "ward", "population_total", "population_under15"],
        rows=rows,
    )


def _base_row(case_uid: str, unit: Unit, onset: date, report_lag_days: int) -> dict[str, object]:
    report_date = onset + timedelta(days=report_lag_days)
    age = random.choice([random.randint(0, 80), random.randint(0, 80), "", -1, 999])
    sex = random.choice(["M", "F", "O", "Unknown", ""])
    return {
        "case_uid": case_uid,
        "onset_date": str(onset),
        "report_date": str(report_date),
        "epi_week": _epi_week(report_date),
        "age_years": age,
        "age_group": _age_group(age) if isinstance(age, int) and 0 <= age <= 110 else "",
        "sex": sex,
        "ward": unit.ward,
        "reporting_unit": random.choice([unit.name, unit.name + " ", ""]),
    }


def generate_measles(seed: int = 101) -> None:
    random.seed(seed)
    start = date(2025, 9, 15)
    n = 160
    rows: list[list[object]] = []
    header = [
        "case_uid",
        "onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "fever",
        "rash",
        "cough_coryza_conjunctivitis",
        "vaccination_status_mcv",
        "specimen_collected",
        "igm_result",
        "case_classification_training",
        "outcome",
    ]
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 60)
        base = _base_row(f"MEAS-{i:04d}", unit, onset, random.randint(0, 4))
        fever = random.choices(["Yes", "No"], weights=[0.9, 0.1], k=1)[0]
        rash = random.choices(["Yes", "No"], weights=[0.75, 0.25], k=1)[0]
        ccc = random.choices(["Yes", "No"], weights=[0.6, 0.4], k=1)[0]
        vacc = random.choice(["0 dose", "1 dose", "2 doses", "Unknown", ""])
        specimen = random.choices(["Yes", "No"], weights=[0.4, 0.6], k=1)[0]
        igm = (
            random.choices(["Positive", "Negative", "Pending"], weights=[0.35, 0.45, 0.2], k=1)[0]
            if specimen == "Yes"
            else "NotDone"
        )
        # Training classification: simplistic
        classification = "Not a case"
        if fever == "Yes" and rash == "Yes":
            classification = "Suspected"
            if ccc == "Yes":
                classification = "Probable"
            if igm == "Positive":
                classification = "Confirmed"
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.85, 0.12, 0.01, 0.02], k=1)[0]

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],
                base["report_date"],
                base["epi_week"],
                base["age_years"],
                base["age_group"],
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                fever,
                rash,
                ccc,
                vacc,
                specimen,
                igm,
                classification,
                outcome,
            ]
        )

    out_dir = TOPIC_ROOT / "measles_fever_rash" / "datasets"
    _write_csv(out_dir / "measles_line_list_synthetic.csv", header=header, rows=rows)


def clean_measles() -> None:
    src = TOPIC_ROOT / "measles_fever_rash" / "datasets" / "measles_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("onset_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(onset, report) if onset and report else None

        vacc = _norm_str(r.get("vaccination_status_mcv"))
        if vacc not in {"0 dose", "1 dose", "2 doses"}:
            vacc = "Unknown"

        specimen = _norm_yes_no(r.get("specimen_collected"))
        igm = _norm_str(r.get("igm_result")).title()
        if specimen != "Yes":
            igm = "NotDone"
        if igm not in {"Positive", "Negative", "Pending", "Notdone", "NotDone"}:
            igm = "NotDone"
        igm = "NotDone" if igm.lower() == "notdone" else igm

        fever = _norm_yes_no(r.get("fever"))
        rash = _norm_yes_no(r.get("rash"))
        ccc = _norm_yes_no(r.get("cough_coryza_conjunctivitis"))

        classification = "Not a case"
        if fever == "Yes" and rash == "Yes":
            classification = "Suspected"
            if ccc == "Yes":
                classification = "Probable"
            if igm == "Positive":
                classification = "Confirmed"

        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "fever": fever,
                "rash": rash,
                "cough_coryza_conjunctivitis": ccc,
                "vaccination_status_mcv": vacc,
                "specimen_collected": specimen,
                "igm_result": igm,
                "case_classification_training": classification,
                "outcome": outcome,
                "report_delay_days": "" if report_delay is None else report_delay,
            }
        )

    out = TOPIC_ROOT / "measles_fever_rash" / "datasets" / "measles_line_list_clean.csv"
    # Keep original fields + derived fields at end
    fieldnames = list(cleaned[0].keys())
    if "report_delay_days" not in fieldnames:
        fieldnames.append("report_delay_days")
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_leprosy(seed: int = 102) -> None:
    random.seed(seed)
    start = date(2025, 1, 1)
    n = 120
    header = [
        "case_uid",
        "diagnosis_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "case_type_pb_mb",
        "new_or_on_treatment",
        "disability_grade_at_dx",
        "child_case_under15",
        "reaction_present",
        "referral_needed",
        "treatment_started_training",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        dx = _pick_date(start, 300)
        base = _base_row(f"LEP-{i:04d}", unit, dx, random.randint(0, 7))
        case_type = random.choices(["PB", "MB"], weights=[0.45, 0.55], k=1)[0]
        new_or_tx = random.choices(["New", "On treatment"], weights=[0.75, 0.25], k=1)[0]
        # grade 2 disability rare but important
        g2 = random.choices(["0", "1", "2", ""], weights=[0.75, 0.18, 0.05, 0.02], k=1)[0]
        age = base["age_years"] if isinstance(base["age_years"], int) and base["age_years"] >= 0 else random.randint(0, 70)
        child = "Yes" if isinstance(age, int) and age < 15 else "No"
        reaction = random.choices(["Yes", "No"], weights=[0.12, 0.88], k=1)[0]
        referral = "Yes" if g2 == "2" or reaction == "Yes" else random.choices(["Yes", "No"], weights=[0.08, 0.92], k=1)[0]
        tx_started = random.choices(["Yes", "No", ""], weights=[0.9, 0.08, 0.02], k=1)[0]

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],  # treated as diagnosis_date
                base["report_date"],
                base["epi_week"],
                age,
                _age_group(age),
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                case_type,
                new_or_tx,
                g2,
                child,
                reaction,
                referral,
                tx_started,
            ]
        )

    out_dir = TOPIC_ROOT / "leprosy" / "datasets"
    _write_csv(out_dir / "leprosy_register_synthetic.csv", header=header, rows=rows)


def clean_leprosy() -> None:
    src = TOPIC_ROOT / "leprosy" / "datasets" / "leprosy_register_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        dx = _norm_str(r.get("diagnosis_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(dx, report) if dx and report else None

        case_type = _norm_str(r.get("case_type_pb_mb")).upper()
        if case_type not in {"PB", "MB"}:
            case_type = "Unknown"

        new_or_tx = _norm_str(r.get("new_or_on_treatment")).title()
        if new_or_tx not in {"New", "On Treatment", "On treatment"}:
            new_or_tx = "Unknown"
        new_or_tx = "On treatment" if new_or_tx == "On Treatment" else new_or_tx

        g2 = _norm_str(r.get("disability_grade_at_dx"))
        if g2 not in {"0", "1", "2"}:
            g2 = "Unknown"

        child = "Yes" if (age is not None and age < 15) else "No"
        reaction = _norm_yes_no(r.get("reaction_present"))
        referral = _norm_yes_no(r.get("referral_needed"))
        tx_started = _norm_yes_no(r.get("treatment_started_training"))

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "case_type_pb_mb": case_type,
                "new_or_on_treatment": new_or_tx,
                "disability_grade_at_dx": g2,
                "child_case_under15": child,
                "reaction_present": reaction,
                "referral_needed": referral,
                "treatment_started_training": tx_started,
                "report_delay_days": "" if report_delay is None else report_delay,
            }
        )

    out = TOPIC_ROOT / "leprosy" / "datasets" / "leprosy_register_clean.csv"
    fieldnames = list(cleaned[0].keys())
    if "report_delay_days" not in fieldnames:
        fieldnames.append("report_delay_days")
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_dengue(seed: int = 103) -> None:
    random.seed(seed)
    start = date(2025, 7, 1)
    n = 220
    header = [
        "case_uid",
        "onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "fever_days",
        "warning_signs_present",
        "ns1_result",
        "igm_result",
        "platelet_count",
        "case_classification_training",
        "hospitalized",
        "outcome",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 90)
        base = _base_row(f"DEN-{i:04d}", unit, onset, random.randint(0, 3))
        fever_days = random.choice([random.randint(1, 8), "", 0])
        warning = random.choices(["Yes", "No", ""], weights=[0.25, 0.7, 0.05], k=1)[0]
        ns1 = random.choices(["Positive", "Negative", "Pending", "NotDone"], weights=[0.22, 0.45, 0.08, 0.25], k=1)[0]
        igm = random.choices(["Positive", "Negative", "Pending", "NotDone"], weights=[0.18, 0.5, 0.07, 0.25], k=1)[0]
        platelet = random.choice([random.randint(20000, 220000), "", 999999])

        classification = "Suspected"
        if ns1 == "Positive" or igm == "Positive":
            classification = "Confirmed"
        elif ns1 == "Negative" and igm == "Negative":
            classification = "Not dengue (training)"

        hospitalized = "Yes" if warning == "Yes" else random.choices(["Yes", "No"], weights=[0.18, 0.82], k=1)[0]
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.9, 0.08, 0.005, 0.015], k=1)[0]

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],
                base["report_date"],
                base["epi_week"],
                base["age_years"],
                base["age_group"],
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                fever_days,
                warning,
                ns1,
                igm,
                platelet,
                classification,
                hospitalized,
                outcome,
            ]
        )

    out_dir = TOPIC_ROOT / "dengue" / "datasets"
    _write_csv(out_dir / "dengue_line_list_synthetic.csv", header=header, rows=rows)


def clean_dengue() -> None:
    src = TOPIC_ROOT / "dengue" / "datasets" / "dengue_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("onset_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(onset, report) if onset and report else None

        fever_days = _parse_int(r.get("fever_days"))
        if fever_days is None or fever_days <= 0 or fever_days > 14:
            fever_days = None

        warning = _norm_yes_no(r.get("warning_signs_present"))
        ns1 = _norm_str(r.get("ns1_result")).title()
        igm = _norm_str(r.get("igm_result")).title()
        for key in ["ns1", "igm"]:
            pass
        if ns1 not in {"Positive", "Negative", "Pending", "Notdone", "NotDone"}:
            ns1 = "NotDone"
        if igm not in {"Positive", "Negative", "Pending", "Notdone", "NotDone"}:
            igm = "NotDone"
        ns1 = "NotDone" if ns1.lower() == "notdone" else ns1
        igm = "NotDone" if igm.lower() == "notdone" else igm

        platelet = _parse_int(r.get("platelet_count"))
        # Treat sentinel/outlier values as invalid (training dataset often uses 999999 as a placeholder).
        if platelet is None or platelet < 5000 or platelet > 500000:
            platelet = None

        confirmed = 1 if (ns1 == "Positive" or igm == "Positive") else 0
        tested = 1 if (ns1 in {"Positive", "Negative"} or igm in {"Positive", "Negative"}) else 0
        positivity = (confirmed / tested * 100) if tested else None

        classification = "Suspected"
        if confirmed:
            classification = "Confirmed"
        elif tested and ns1 == "Negative" and igm == "Negative":
            classification = "Not dengue (training)"

        hospitalized = _norm_yes_no(r.get("hospitalized"))
        severity = 1 if (warning == "Yes" or hospitalized == "Yes") else 0
        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "fever_days": "" if fever_days is None else fever_days,
                "warning_signs_present": warning,
                "ns1_result": ns1,
                "igm_result": igm,
                "platelet_count": "" if platelet is None else platelet,
                "case_classification_training": classification,
                "hospitalized": hospitalized,
                "outcome": outcome,
                "confirmed_flag": confirmed,
                "tested_flag": tested,
                "test_positivity_percent": "" if positivity is None else round(positivity, 2),
                "severity_flag": severity,
                "report_delay_days": "" if report_delay is None else report_delay,
            }
        )

    out = TOPIC_ROOT / "dengue" / "datasets" / "dengue_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_afp(seed: int = 104) -> None:
    random.seed(seed)
    start = date(2025, 1, 1)
    n = 90
    header = [
        "case_uid",
        "paralysis_onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "sex",
        "ward",
        "reporting_unit",
        "stool1_date",
        "stool2_date",
        "stool_adequate_training",
        "final_classification_training",
        "followup_60d_done",
        "residual_paralysis_60d",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 320)
        report_date = onset + timedelta(days=random.randint(0, 10))
        age = random.choice([random.randint(0, 14), random.randint(0, 14), random.randint(15, 30), "", 999])
        sex = random.choice(["M", "F", "Unknown", ""])

        stool1 = report_date + timedelta(days=random.randint(0, 7))
        stool2 = stool1 + timedelta(days=random.choice([1, 2, 3, 5]))
        adequate = "Yes" if (stool1 - onset).days <= 14 and (stool2 - stool1).days <= 2 else "No"
        adequate = random.choices([adequate, "No", ""], weights=[0.85, 0.1, 0.05], k=1)[0]

        final = random.choices(["Non-polio AFP", "Compatible", "Polio (training)"], weights=[0.92, 0.06, 0.02], k=1)[0]
        followup = random.choices(["Yes", "No", ""], weights=[0.8, 0.15, 0.05], k=1)[0]
        residual = "Yes" if followup == "Yes" else "NA"
        if followup == "Yes":
            residual = random.choices(["Yes", "No"], weights=[0.12, 0.88], k=1)[0]

        rows.append(
            [
                f"AFP-{i:04d}",
                str(onset),
                str(report_date),
                _epi_week(report_date),
                age,
                sex,
                unit.ward,
                random.choice([unit.name, unit.name + " ", ""]),
                str(stool1) if random.random() > 0.08 else "",
                str(stool2) if random.random() > 0.12 else "",
                adequate,
                final,
                followup,
                residual,
            ]
        )

    out_dir = TOPIC_ROOT / "afp_surveillance" / "datasets"
    _write_csv(out_dir / "afp_line_list_synthetic.csv", header=header, rows=rows)


def clean_afp() -> None:
    src = TOPIC_ROOT / "afp_surveillance" / "datasets" / "afp_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("paralysis_onset_date"))
        report = _norm_str(r.get("report_date"))
        onset_to_report = _date_diff_days(onset, report) if onset and report else None

        stool1 = _norm_str(r.get("stool1_date"))
        stool2 = _norm_str(r.get("stool2_date"))

        adequate = "Unknown"
        if onset and stool1 and stool2:
            d1 = _date_diff_days(onset, stool1)
            d12 = _date_diff_days(stool1, stool2)
            if d1 is not None and d12 is not None:
                adequate = "Yes" if (0 <= d1 <= 14 and 1 <= d12 <= 2) else "No"

        final = _norm_str(r.get("final_classification_training"))
        if final not in {"Non-polio AFP", "Compatible", "Polio (training)"}:
            final = "Non-polio AFP"

        followup = _norm_yes_no(r.get("followup_60d_done"))
        residual = _norm_str(r.get("residual_paralysis_60d"))
        if followup != "Yes":
            residual = "NA"
        else:
            residual = _norm_yes_no(residual)

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "stool1_date": stool1 if stool1 else "NA",
                "stool2_date": stool2 if stool2 else "NA",
                "stool_adequate_training": adequate,
                "final_classification_training": final,
                "followup_60d_done": followup,
                "residual_paralysis_60d": residual,
                "onset_to_report_days": "" if onset_to_report is None else onset_to_report,
                "under15_flag": 1 if (age is not None and age < 15) else 0,
            }
        )

    out = TOPIC_ROOT / "afp_surveillance" / "datasets" / "afp_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_add(seed: int = 105) -> None:
    random.seed(seed)
    start = date(2025, 5, 1)
    n = 200
    header = [
        "case_uid",
        "onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "dehydration_status",
        "ors_given",
        "iv_fluids_given",
        "admitted",
        "outcome",
        "water_source_risk_training",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 120)
        base = _base_row(f"ADD-{i:04d}", unit, onset, random.randint(0, 3))
        dehydration = random.choices(["None", "Some", "Severe", ""], weights=[0.65, 0.25, 0.06, 0.04], k=1)[0]
        ors = "Yes" if dehydration in ["Some", "Severe"] else random.choices(["Yes", "No", ""], weights=[0.55, 0.4, 0.05], k=1)[0]
        iv = "Yes" if dehydration == "Severe" else random.choices(["Yes", "No"], weights=[0.08, 0.92], k=1)[0]
        admitted = "Yes" if dehydration == "Severe" else random.choices(["Yes", "No"], weights=[0.12, 0.88], k=1)[0]
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.94, 0.05, 0.002, 0.008], k=1)[0]
        water_risk = random.choices(["Low", "Medium", "High", ""], weights=[0.4, 0.35, 0.2, 0.05], k=1)[0]

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],
                base["report_date"],
                base["epi_week"],
                base["age_years"],
                base["age_group"],
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                dehydration,
                ors,
                iv,
                admitted,
                outcome,
                water_risk,
            ]
        )

    out_dir = TOPIC_ROOT / "add_surveillance" / "datasets"
    _write_csv(out_dir / "add_line_list_synthetic.csv", header=header, rows=rows)


def clean_add() -> None:
    src = TOPIC_ROOT / "add_surveillance" / "datasets" / "add_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("onset_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(onset, report) if onset and report else None

        dehydration = _norm_str(r.get("dehydration_status")).title()
        if dehydration not in {"None", "Some", "Severe"}:
            dehydration = "Unknown"

        ors = _norm_yes_no(r.get("ors_given"))
        iv = _norm_yes_no(r.get("iv_fluids_given"))
        admitted = _norm_yes_no(r.get("admitted"))

        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        water_risk = _norm_str(r.get("water_source_risk_training")).title()
        if water_risk not in {"Low", "Medium", "High"}:
            water_risk = "Unknown"

        severe_flag = 1 if (dehydration == "Severe" or admitted == "Yes") else 0

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "dehydration_status": dehydration,
                "ors_given": ors,
                "iv_fluids_given": iv,
                "admitted": admitted,
                "outcome": outcome,
                "water_source_risk_training": water_risk,
                "severe_flag": severe_flag,
                "report_delay_days": "" if report_delay is None else report_delay,
            }
        )

    out = TOPIC_ROOT / "add_surveillance" / "datasets" / "add_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_malaria(seed: int = 106) -> None:
    random.seed(seed)
    start = date(2025, 6, 1)
    n = 210
    header = [
        "case_uid",
        "fever_onset_date",
        "test_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "test_type",
        "rdt_result",
        "microscopy_result",
        "species_training",
        "treated_as_per_protocol_training",
        "outcome",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 120)
        test_date = onset + timedelta(days=random.randint(0, 3))
        age = random.choice([random.randint(0, 80), "", -1, 999])
        sex = random.choice(["M", "F", "Unknown", ""])
        test_type = random.choices(["RDT", "Microscopy", "Both", ""], weights=[0.55, 0.25, 0.18, 0.02], k=1)[0]
        rdt = random.choices(["Positive", "Negative", "NotDone", ""], weights=[0.2, 0.55, 0.22, 0.03], k=1)[0]
        micro = random.choices(["Positive", "Negative", "NotDone", ""], weights=[0.18, 0.6, 0.18, 0.04], k=1)[0]
        if test_type == "RDT":
            micro = "NotDone"
        if test_type == "Microscopy":
            rdt = "NotDone"
        species = "NA"
        if "Positive" in [rdt, micro]:
            species = random.choices(["Pf", "Pv", "Mixed"], weights=[0.55, 0.4, 0.05], k=1)[0]

        treated = "Yes" if species in ["Pf", "Pv", "Mixed"] else random.choices(["Yes", "No"], weights=[0.05, 0.95], k=1)[0]
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.92, 0.07, 0.003, 0.007], k=1)[0]

        rows.append(
            [
                f"MAL-{i:04d}",
                str(onset),
                str(test_date),
                _epi_week(test_date),
                age,
                _age_group(age) if isinstance(age, int) and 0 <= age <= 110 else "",
                sex,
                unit.ward,
                random.choice([unit.name, unit.name + " ", ""]),
                test_type,
                rdt,
                micro,
                species,
                treated,
                outcome,
            ]
        )

    out_dir = TOPIC_ROOT / "malaria" / "datasets"
    _write_csv(out_dir / "malaria_test_line_list_synthetic.csv", header=header, rows=rows)


def clean_malaria() -> None:
    src = TOPIC_ROOT / "malaria" / "datasets" / "malaria_test_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        test_date = _norm_str(r.get("test_date"))

        test_type = _norm_str(r.get("test_type")).title()
        if test_type not in {"Rdt", "Microscopy", "Both"}:
            test_type = "Unknown"
        test_type = "RDT" if test_type == "Rdt" else test_type

        def norm_test_result(v: Any) -> str:
            s = _norm_str(v).title()
            if s.lower() == "notdone":
                return "NotDone"
            if s in {"Positive", "Negative", "NotDone"}:
                return s
            return "NotDone"

        rdt = norm_test_result(r.get("rdt_result"))
        micro = norm_test_result(r.get("microscopy_result"))

        if test_type == "RDT":
            micro = "NotDone"
        if test_type == "Microscopy":
            rdt = "NotDone"

        confirmed = 1 if (rdt == "Positive" or micro == "Positive") else 0

        species = _norm_str(r.get("species_training")).title()
        if confirmed:
            if species not in {"Pf", "Pv", "Mixed"}:
                species = "Unknown"
        else:
            species = "NA"

        treated = _norm_yes_no(r.get("treated_as_per_protocol_training"))
        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "test_date": test_date if test_date else "NA",
                "test_type": test_type,
                "rdt_result": rdt,
                "microscopy_result": micro,
                "confirmed_flag": confirmed,
                "species_training": species,
                "treated_as_per_protocol_training": treated,
                "outcome": outcome,
            }
        )

    out = TOPIC_ROOT / "malaria" / "datasets" / "malaria_test_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_je(seed: int = 107) -> None:
    random.seed(seed)
    start = date(2025, 8, 1)
    n = 140
    header = [
        "case_uid",
        "onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "aes_case_training",
        "je_vaccination_status",
        "sample_collected",
        "je_igm_result",
        "hospitalized",
        "outcome",
        "case_classification_training",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 90)
        base = _base_row(f"JE-{i:04d}", unit, onset, random.randint(0, 4))
        aes_case = random.choices(["Yes", "No", ""], weights=[0.88, 0.08, 0.04], k=1)[0]
        vacc = random.choice(["0 dose", "1 dose", "2 doses", "Unknown", ""])
        sample = random.choices(["Yes", "No", ""], weights=[0.58, 0.38, 0.04], k=1)[0]
        igm = (
            random.choices(["Positive", "Negative", "Pending"], weights=[0.18, 0.72, 0.1], k=1)[0]
            if sample == "Yes"
            else "NotDone"
        )
        hospitalized = "Yes" if (aes_case == "Yes") else random.choices(["Yes", "No"], weights=[0.1, 0.9], k=1)[0]
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.78, 0.18, 0.02, 0.02], k=1)[0]

        classification = "Not a case"
        if aes_case == "Yes":
            classification = "Suspected AES"
            if igm == "Positive":
                classification = "Confirmed JE"

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],
                base["report_date"],
                base["epi_week"],
                base["age_years"],
                base["age_group"],
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                aes_case,
                vacc,
                sample,
                igm,
                hospitalized,
                outcome,
                classification,
            ]
        )

    out_dir = TOPIC_ROOT / "je_surveillance" / "datasets"
    _write_csv(out_dir / "je_line_list_synthetic.csv", header=header, rows=rows)


def clean_je() -> None:
    src = TOPIC_ROOT / "je_surveillance" / "datasets" / "je_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("onset_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(onset, report) if onset and report else None

        aes_case = _norm_yes_no(r.get("aes_case_training"))
        vacc = _norm_str(r.get("je_vaccination_status"))
        if vacc not in {"0 dose", "1 dose", "2 doses"}:
            vacc = "Unknown"

        sample = _norm_yes_no(r.get("sample_collected"))
        igm = _norm_str(r.get("je_igm_result")).title()
        if sample != "Yes":
            igm = "NotDone"
        if igm not in {"Positive", "Negative", "Pending", "Notdone", "NotDone"}:
            igm = "NotDone"
        igm = "NotDone" if igm.lower() == "notdone" else igm

        hospitalized = _norm_yes_no(r.get("hospitalized"))
        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        classification = "Not a case"
        if aes_case == "Yes":
            classification = "Suspected AES"
            if igm == "Positive":
                classification = "Confirmed JE"

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "aes_case_training": aes_case,
                "je_vaccination_status": vacc,
                "sample_collected": sample,
                "je_igm_result": igm,
                "hospitalized": hospitalized,
                "outcome": outcome,
                "case_classification_training": classification,
                "report_delay_days": "" if report_delay is None else report_delay,
            }
        )

    out = TOPIC_ROOT / "je_surveillance" / "datasets" / "je_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def generate_ari(seed: int = 108) -> None:
    random.seed(seed)
    start = date(2025, 9, 1)
    n = 260
    header = [
        "case_uid",
        "onset_date",
        "report_date",
        "epi_week",
        "age_years",
        "age_group",
        "sex",
        "ward",
        "reporting_unit",
        "fever",
        "cough",
        "breathlessness",
        "hospitalized",
        "syndrome_training",
        "sample_collected",
        "influenza_result",
        "sarscov2_result",
        "rsv_result",
        "outcome",
    ]
    rows: list[list[object]] = []
    for i in range(1, n + 1):
        unit = random.choice(UNITS)
        onset = _pick_date(start, 90)
        base = _base_row(f"ARI-{i:04d}", unit, onset, random.randint(0, 2))
        fever = random.choices(["Yes", "No"], weights=[0.7, 0.3], k=1)[0]
        cough = random.choices(["Yes", "No"], weights=[0.88, 0.12], k=1)[0]
        breathless = random.choices(["Yes", "No"], weights=[0.28, 0.72], k=1)[0]
        hospitalized = "Yes" if breathless == "Yes" else random.choices(["Yes", "No"], weights=[0.08, 0.92], k=1)[0]
        syndrome = "SARI" if (breathless == "Yes" and hospitalized == "Yes") else "ARI"
        sample = random.choices(["Yes", "No"], weights=[0.45, 0.55], k=1)[0] if syndrome == "SARI" else random.choices(["Yes", "No"], weights=[0.18, 0.82], k=1)[0]

        def pick_res() -> str:
            return random.choices(["Positive", "Negative", "Pending"], weights=[0.12, 0.83, 0.05], k=1)[0]

        flu = pick_res() if sample == "Yes" else "NotDone"
        cov = pick_res() if sample == "Yes" else "NotDone"
        rsv = random.choices(["Positive", "Negative", "Pending"], weights=[0.18, 0.77, 0.05], k=1)[0] if sample == "Yes" else "NotDone"
        outcome = random.choices(["Recovered", "Admitted", "Death", "Unknown"], weights=[0.9, 0.085, 0.003, 0.012], k=1)[0]

        rows.append(
            [
                base["case_uid"],
                base["onset_date"],
                base["report_date"],
                base["epi_week"],
                base["age_years"],
                base["age_group"],
                base["sex"],
                base["ward"],
                base["reporting_unit"],
                fever,
                cough,
                breathless,
                hospitalized,
                syndrome,
                sample,
                flu,
                cov,
                rsv,
                outcome,
            ]
        )

    out_dir = TOPIC_ROOT / "ari_surveillance" / "datasets"
    _write_csv(out_dir / "ari_line_list_synthetic.csv", header=header, rows=rows)


def clean_ari() -> None:
    src = TOPIC_ROOT / "ari_surveillance" / "datasets" / "ari_line_list_synthetic.csv"
    _, rows = _read_csv(src)
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        age = _valid_age(r.get("age_years"))
        onset = _norm_str(r.get("onset_date"))
        report = _norm_str(r.get("report_date"))
        report_delay = _date_diff_days(onset, report) if onset and report else None

        fever = _norm_yes_no(r.get("fever"))
        cough = _norm_yes_no(r.get("cough"))
        breath = _norm_yes_no(r.get("breathlessness"))
        hospitalized = _norm_yes_no(r.get("hospitalized"))

        syndrome = _norm_str(r.get("syndrome_training")).upper()
        if syndrome not in {"ARI", "SARI"}:
            syndrome = "ARI"

        sample = _norm_yes_no(r.get("sample_collected"))

        def norm_lab(v: Any) -> str:
            s = _norm_str(v).title()
            if s.lower() == "notdone":
                return "NotDone"
            if s in {"Positive", "Negative", "Pending", "NotDone"}:
                return s
            return "NotDone"

        flu = norm_lab(r.get("influenza_result"))
        cov = norm_lab(r.get("sarscov2_result"))
        rsv = norm_lab(r.get("rsv_result"))
        if sample != "Yes":
            flu = cov = rsv = "NotDone"

        tested = 1 if (flu in {"Positive", "Negative"} or cov in {"Positive", "Negative"} or rsv in {"Positive", "Negative"}) else 0
        any_pos = 1 if ("Positive" in {flu, cov, rsv}) else 0

        outcome = _norm_str(r.get("outcome")).title()
        if outcome not in {"Recovered", "Admitted", "Death", "Unknown"}:
            outcome = "Unknown"

        cleaned.append(
            {
                **r,
                "age_years": "" if age is None else age,
                "age_group": _age_group(age) if age is not None else "NA",
                "sex": _norm_sex(r.get("sex")),
                "ward": _norm_ward(r.get("ward")),
                "reporting_unit": _norm_unit(r.get("reporting_unit")),
                "fever": fever,
                "cough": cough,
                "breathlessness": breath,
                "hospitalized": hospitalized,
                "syndrome_training": syndrome,
                "sample_collected": sample,
                "influenza_result": flu,
                "sarscov2_result": cov,
                "rsv_result": rsv,
                "tested_flag": tested,
                "any_virus_positive_flag": any_pos,
                "report_delay_days": "" if report_delay is None else report_delay,
                "outcome": outcome,
            }
        )

    out = TOPIC_ROOT / "ari_surveillance" / "datasets" / "ari_line_list_clean.csv"
    fieldnames = list(cleaned[0].keys())
    _write_dicts(out, fieldnames=fieldnames, rows=cleaned)


def main() -> None:
    generate_denominators()
    generate_measles()
    generate_leprosy()
    generate_dengue()
    generate_afp()
    generate_add()
    generate_malaria()
    generate_je()
    generate_ari()
    clean_measles()
    clean_leprosy()
    clean_dengue()
    clean_afp()
    clean_add()
    clean_malaria()
    clean_je()
    clean_ari()
    print("Generated topic practice datasets under:", TOPIC_ROOT)


if __name__ == "__main__":
    main()
