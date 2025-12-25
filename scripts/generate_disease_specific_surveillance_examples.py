import os
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd


OUTPUT_DIR = os.path.join(
    "materials",
    "hands_on",
    "datasets",
    "disease_specific_surveillance",
)


DISTRICTS = ["North", "South", "East", "West", "Central"]
REPORTING_UNITS = [
    "PHC-A",
    "PHC-B",
    "PHC-C",
    "CHC-1",
    "CHC-2",
    "UPHC-1",
    "UPHC-2",
    "DH-1",
]


def epi_week(d: pd.Series) -> pd.Series:
    return pd.to_datetime(d).dt.isocalendar().week.astype(int)


def random_dates(rng: np.random.Generator, start: date, end: date, n: int) -> pd.Series:
    start_dt = datetime.combine(start, datetime.min.time())
    end_dt = datetime.combine(end, datetime.min.time())
    days = (end_dt - start_dt).days
    offsets = rng.integers(0, days + 1, size=n)
    return pd.Series(pd.to_datetime([start_dt + timedelta(days=int(x)) for x in offsets])).dt.normalize()


def clamp_int(x: np.ndarray, lo: int, hi: int) -> np.ndarray:
    return np.clip(x.astype(int), lo, hi)


def yes_no(rng: np.random.Generator, n: int, p_yes: float) -> np.ndarray:
    return np.where(rng.random(n) < p_yes, "Yes", "No")


def sex(rng: np.random.Generator, n: int) -> np.ndarray:
    return rng.choice(["M", "F"], size=n, p=[0.52, 0.48])


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def to_csv(df: pd.DataFrame, filename: str) -> str:
    ensure_dir(OUTPUT_DIR)
    path = os.path.join(OUTPUT_DIR, filename)
    df.to_csv(path, index=False)
    return path


def add_common_location_cols(rng: np.random.Generator, n: int) -> dict:
    return {
        "district": rng.choice(DISTRICTS, size=n),
        "reporting_unit": rng.choice(REPORTING_UNITS, size=n),
        "subarea": rng.choice([f"Area-{i}" for i in range(1, 11)], size=n),
    }


def make_afp(rng: np.random.Generator, n: int = 80) -> pd.DataFrame:
    paralysis_onset = random_dates(rng, date(2025, 1, 1), date(2025, 12, 15), n)
    report_delay = clamp_int(rng.normal(loc=2.2, scale=2.0, size=n), 0, 14)
    report_date = (pd.to_datetime(paralysis_onset) + pd.to_timedelta(report_delay, unit="D")).dt.date
    investigated_delay = clamp_int(rng.normal(loc=1.0, scale=1.2, size=n), 0, 10)
    investigated_date = (pd.to_datetime(report_date) + pd.to_timedelta(investigated_delay, unit="D")).dt.date

    opv_doses = clamp_int(rng.normal(loc=3.0, scale=1.5, size=n), 0, 5)
    stool_collected = yes_no(rng, n, p_yes=0.88)
    stool1_delay = clamp_int(rng.normal(loc=6.0, scale=4.0, size=n), 0, 20)
    stool1_date = (pd.to_datetime(paralysis_onset) + pd.to_timedelta(stool1_delay, unit="D")).dt.date
    stool2_date = (pd.to_datetime(stool1_date) + pd.to_timedelta(rng.integers(1, 4, size=n), unit="D")).dt.date

    within_14d = (pd.to_datetime(stool2_date) - pd.to_datetime(paralysis_onset)).dt.days <= 14
    stool_adequate = np.where((stool_collected == "Yes") & within_14d & (rng.random(n) < 0.92), "Yes", "No")

    lab_result = rng.choice(
        ["Negative", "Sabin-like", "VDPV2", "WPV1", "Pending"],
        size=n,
        p=[0.78, 0.16, 0.03, 0.01, 0.02],
    )
    final_classification = np.where(
        lab_result == "WPV1",
        "Confirmed polio",
        np.where(lab_result == "VDPV2", "Confirmed polio", "Non-polio AFP"),
    )
    final_classification = np.where(
        (stool_adequate == "No") & (rng.random(n) < 0.12),
        "Polio compatible",
        final_classification,
    )

    followup_60d_done = yes_no(rng, n, p_yes=0.86)
    residual_paralysis_60d = np.where(
        followup_60d_done == "Yes",
        np.where(rng.random(n) < 0.18, "Yes", "No"),
        "Unknown",
    )

    age_months = clamp_int(rng.normal(loc=48, scale=36, size=n), 0, 179)

    df = pd.DataFrame(
        {
            "case_id": [f"AFP-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_months": age_months,
            "sex": sex(rng, n),
            "paralysis_onset_date": paralysis_onset,
            "report_date": report_date,
            "investigation_date": investigated_date,
            "opv_doses_reported": opv_doses,
            "stool_collected": stool_collected,
            "stool_1_date": np.where(stool_collected == "Yes", stool1_date, pd.NaT),
            "stool_2_date": np.where(stool_collected == "Yes", stool2_date, pd.NaT),
            "stool_adequate": stool_adequate,
            "lab_result": lab_result,
            "final_classification": final_classification,
            "followup_60d_done": followup_60d_done,
            "residual_paralysis_60d": residual_paralysis_60d,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["paralysis_onset_date"])).dt.days
    df["investigation_delay_days"] = (
        pd.to_datetime(df["investigation_date"]) - pd.to_datetime(df["report_date"])
    ).dt.days
    return df


def make_measles(rng: np.random.Generator, n: int = 120) -> pd.DataFrame:
    rash_onset = random_dates(rng, date(2025, 1, 1), date(2025, 12, 20), n)
    report_delay = clamp_int(rng.normal(loc=1.8, scale=1.8, size=n), 0, 10)
    report_date = (pd.to_datetime(rash_onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    vax_doses = rng.choice([0, 1, 2], size=n, p=[0.25, 0.45, 0.30])
    specimen_collected = yes_no(rng, n, p_yes=0.82)
    specimen_delay = clamp_int(rng.normal(loc=2.0, scale=1.6, size=n), 0, 7)
    specimen_date = (pd.to_datetime(report_date) + pd.to_timedelta(specimen_delay, unit="D")).dt.date

    igm_result = rng.choice(["Positive", "Negative", "Equivocal", "Pending"], size=n, p=[0.22, 0.68, 0.04, 0.06])
    igm_result = np.where(specimen_collected == "No", "Not done", igm_result)

    epi_linked = np.where(rng.random(n) < 0.12, "Yes", "No")
    outbreak_id = np.where(epi_linked == "Yes", rng.choice(["OB-01", "OB-02", "OB-03"], size=n), "")
    confirmed = (igm_result == "Positive") | (epi_linked == "Yes")
    final_classification = np.where(confirmed, "Confirmed", np.where(igm_result == "Negative", "Discarded", "Compatible"))

    df = pd.DataFrame(
        {
            "case_id": [f"MR-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_years": clamp_int(rng.normal(loc=9, scale=12, size=n), 0, 80),
            "sex": sex(rng, n),
            "fever_present": yes_no(rng, n, p_yes=0.95),
            "rash_onset_date": rash_onset,
            "report_date": report_date,
            "mr_vaccine_doses": vax_doses,
            "specimen_collected": specimen_collected,
            "specimen_date": np.where(specimen_collected == "Yes", specimen_date, pd.NaT),
            "measles_igm_result": igm_result,
            "epi_linked": epi_linked,
            "outbreak_id": outbreak_id,
            "vitamin_a_given": yes_no(rng, n, p_yes=0.72),
            "final_classification": final_classification,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["rash_onset_date"])).dt.days
    return df


def make_add(rng: np.random.Generator, n: int = 180) -> pd.DataFrame:
    onset = random_dates(rng, date(2025, 1, 1), date(2025, 12, 25), n)
    report_delay = clamp_int(rng.normal(loc=1.2, scale=1.6, size=n), 0, 10)
    report_date = (pd.to_datetime(onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    age_years = clamp_int(rng.lognormal(mean=1.2, sigma=1.0, size=n), 0, 80)
    dehydration = rng.choice(["None", "Some", "Severe"], size=n, p=[0.55, 0.38, 0.07])
    admitted = np.where(dehydration == "Severe", yes_no(rng, n, p_yes=0.75), yes_no(rng, n, p_yes=0.18))

    stool_collected = yes_no(rng, n, p_yes=0.28)
    culture_result = rng.choice(["V. cholerae", "Other pathogen", "Negative", "Pending"], size=n, p=[0.12, 0.18, 0.58, 0.12])
    culture_result = np.where(stool_collected == "No", "Not done", culture_result)

    outcome = rng.choice(["Recovered", "Recovered", "Recovered", "Referred", "Death"], size=n, p=[0.72, 0.1, 0.1, 0.07, 0.01])
    outcome = np.where((dehydration == "Severe") & (rng.random(n) < 0.04), "Death", outcome)

    df = pd.DataFrame(
        {
            "case_id": [f"ADD-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_years": age_years,
            "sex": sex(rng, n),
            "onset_date": onset,
            "report_date": report_date,
            "dehydration_status": dehydration,
            "admitted": admitted,
            "stool_sample_collected": stool_collected,
            "culture_result": culture_result,
            "ors_given": yes_no(rng, n, p_yes=0.91),
            "iv_fluids_given": np.where(dehydration == "Severe", yes_no(rng, n, p_yes=0.85), yes_no(rng, n, p_yes=0.08)),
            "water_source": rng.choice(["Piped", "Handpump", "Well", "Tanker"], size=n, p=[0.38, 0.34, 0.16, 0.12]),
            "outcome": outcome,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["onset_date"])).dt.days
    return df


def make_ari(rng: np.random.Generator, n: int = 220) -> pd.DataFrame:
    onset = random_dates(rng, date(2025, 1, 1), date(2025, 12, 25), n)
    report_delay = clamp_int(rng.normal(loc=0.9, scale=1.4, size=n), 0, 7)
    report_date = (pd.to_datetime(onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    age_years = clamp_int(rng.lognormal(mean=1.0, sigma=1.1, size=n), 0, 85)
    classification = rng.choice(
        ["No pneumonia", "Pneumonia", "Severe pneumonia"],
        size=n,
        p=[0.58, 0.34, 0.08],
    )

    spo2 = clamp_int(rng.normal(loc=96, scale=3.2, size=n), 78, 100)
    spo2 = np.where(classification == "Severe pneumonia", clamp_int(rng.normal(loc=90, scale=4.0, size=n), 70, 98), spo2)

    referred = np.where(classification == "Severe pneumonia", yes_no(rng, n, p_yes=0.62), yes_no(rng, n, p_yes=0.08))
    outcome = rng.choice(["Recovered", "Recovered", "Admitted", "Referred", "Death"], size=n, p=[0.7, 0.12, 0.1, 0.07, 0.01])
    outcome = np.where((classification == "Severe pneumonia") & (rng.random(n) < 0.03), "Death", outcome)

    df = pd.DataFrame(
        {
            "case_id": [f"ARI-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_years": age_years,
            "sex": sex(rng, n),
            "onset_date": onset,
            "report_date": report_date,
            "cough_present": yes_no(rng, n, p_yes=0.96),
            "fast_breathing": yes_no(rng, n, p_yes=0.62),
            "chest_indrawing": np.where(classification == "No pneumonia", "No", yes_no(rng, n, p_yes=0.35)),
            "spo2_percent": spo2,
            "pneumonia_classification": classification,
            "antibiotic_given": np.where(classification == "No pneumonia", yes_no(rng, n, p_yes=0.25), yes_no(rng, n, p_yes=0.81)),
            "referred": referred,
            "outcome": outcome,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["onset_date"])).dt.days
    return df


def make_je(rng: np.random.Generator, n: int = 90) -> pd.DataFrame:
    onset = random_dates(rng, date(2025, 4, 1), date(2025, 11, 30), n)
    report_delay = clamp_int(rng.normal(loc=1.4, scale=1.8, size=n), 0, 10)
    report_date = (pd.to_datetime(onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    age_years = clamp_int(rng.normal(loc=14, scale=14, size=n), 0, 80)
    serum_collected = yes_no(rng, n, p_yes=0.78)
    csf_collected = np.where(serum_collected == "Yes", yes_no(rng, n, p_yes=0.55), yes_no(rng, n, p_yes=0.25))
    specimen_date = (pd.to_datetime(report_date) + pd.to_timedelta(clamp_int(rng.normal(loc=1.0, scale=1.5, size=n), 0, 7), unit="D")).dt.date

    igm = rng.choice(["Positive", "Negative", "Pending"], size=n, p=[0.14, 0.76, 0.10])
    igm = np.where(serum_collected == "No", "Not done", igm)
    final_class = np.where(igm == "Positive", "JE", np.where(igm == "Negative", "AES-other", "Pending"))
    outcome = rng.choice(["Recovered", "Recovered", "Recovered", "Referred", "Death"], size=n, p=[0.58, 0.12, 0.12, 0.12, 0.06])

    df = pd.DataFrame(
        {
            "case_id": [f"AES-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_years": age_years,
            "sex": sex(rng, n),
            "onset_date": onset,
            "report_date": report_date,
            "fever_present": yes_no(rng, n, p_yes=0.97),
            "altered_sensorium": yes_no(rng, n, p_yes=0.74),
            "seizures": yes_no(rng, n, p_yes=0.52),
            "serum_collected": serum_collected,
            "csf_collected": csf_collected,
            "specimen_date": np.where((serum_collected == "Yes") | (csf_collected == "Yes"), specimen_date, pd.NaT),
            "je_igm_result": igm,
            "final_classification": final_class,
            "outcome": outcome,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["onset_date"])).dt.days
    df["report_month"] = pd.to_datetime(df["report_date"]).dt.to_period("M").astype(str)
    return df


def make_leprosy(rng: np.random.Generator, n: int = 140) -> pd.DataFrame:
    detection = random_dates(rng, date(2024, 10, 1), date(2025, 12, 31), n)
    report_delay = clamp_int(rng.normal(loc=7.0, scale=8.0, size=n), 0, 60)
    report_date = (pd.to_datetime(detection) + pd.to_timedelta(report_delay, unit="D")).dt.date

    age_years = clamp_int(rng.normal(loc=32, scale=16, size=n), 0, 85)
    child_case = np.where(age_years < 15, "Yes", "No")
    case_type = rng.choice(["PB", "MB"], size=n, p=[0.36, 0.64])
    disability_grade = rng.choice([0, 1, 2], size=n, p=[0.78, 0.14, 0.08])
    disability_grade = np.where((report_delay > 30) & (rng.random(n) < 0.15), 2, disability_grade)

    start_delay = clamp_int(rng.normal(loc=4.0, scale=5.0, size=n), 0, 45)
    treatment_start = (pd.to_datetime(report_date) + pd.to_timedelta(start_delay, unit="D")).dt.date
    started_within_7d = np.where(start_delay <= 7, "Yes", "No")

    df = pd.DataFrame(
        {
            "case_id": [f"LEP-{i:04d}" for i in range(1, n + 1)],
            "district": rng.choice(DISTRICTS, size=n),
            "block": rng.choice([f"Block-{i}" for i in range(1, 9)], size=n),
            "sex": sex(rng, n),
            "age_years": age_years,
            "child_case": child_case,
            "detection_date": detection,
            "report_date": report_date,
            "new_or_relapse": rng.choice(["New", "Relapse"], size=n, p=[0.92, 0.08]),
            "case_type_pb_mb": case_type,
            "disability_grade": disability_grade,
            "nerve_involvement_count": clamp_int(rng.poisson(lam=1.2, size=n), 0, 6),
            "smear_result": np.where(case_type == "MB", rng.choice(["Positive", "Negative", "Not done"], size=n, p=[0.42, 0.45, 0.13]), "Not done"),
            "treatment_start_date": treatment_start,
            "treatment_started_within_7d": started_within_7d,
            "household_contacts_listed": clamp_int(rng.poisson(lam=3.4, size=n), 0, 12),
            "reaction_present": yes_no(rng, n, p_yes=0.12),
        }
    )
    df["report_month"] = pd.to_datetime(df["report_date"]).dt.to_period("M").astype(str)
    df["report_quarter"] = pd.to_datetime(df["report_date"]).dt.to_period("Q").astype(str)
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["detection_date"])).dt.days
    return df


def make_dengue(rng: np.random.Generator, n: int = 240) -> pd.DataFrame:
    # Stronger monsoon signal: more onsets in Jun–Oct
    dates = []
    while len(dates) < n:
        d = random_dates(rng, date(2025, 1, 1), date(2025, 12, 31), 1).iloc[0]
        if 6 <= d.month <= 10:
            if rng.random() < 0.75:
                dates.append(d)
        else:
            if rng.random() < 0.25:
                dates.append(d)

    onset = pd.Series(dates)
    report_delay = clamp_int(rng.normal(loc=1.2, scale=1.4, size=n), 0, 10)
    report_date = (pd.to_datetime(onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    ns1 = rng.choice(["Positive", "Negative", "Not done"], size=n, p=[0.34, 0.46, 0.20])
    igm = rng.choice(["Positive", "Negative", "Not done"], size=n, p=[0.18, 0.56, 0.26])
    lab_confirmed = np.where((ns1 == "Positive") | (igm == "Positive"), "Yes", "No")

    warning = np.where(lab_confirmed == "Yes", yes_no(rng, n, p_yes=0.22), yes_no(rng, n, p_yes=0.12))
    platelet = clamp_int(rng.normal(loc=165_000, scale=55_000, size=n), 20_000, 450_000)
    platelet = np.where(warning == "Yes", clamp_int(rng.normal(loc=95_000, scale=35_000, size=n), 10_000, 280_000), platelet)

    classification = np.where(warning == "Yes", rng.choice(["DF", "DHF", "DSS"], size=n, p=[0.65, 0.30, 0.05]), "DF")
    admitted = np.where(warning == "Yes", yes_no(rng, n, p_yes=0.62), yes_no(rng, n, p_yes=0.18))
    outcome = np.where(
        admitted == "Yes",
        rng.choice(["Recovered", "Admitted", "Referred"], size=n, p=[0.75, 0.18, 0.07]),
        "Recovered",
    )
    outcome = np.where((classification == "DSS") & (rng.random(n) < 0.06), "Death", outcome)

    df = pd.DataFrame(
        {
            "case_id": [f"DENG-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "age_years": clamp_int(rng.normal(loc=24, scale=16, size=n), 0, 85),
            "sex": sex(rng, n),
            "onset_date": onset,
            "report_date": report_date,
            "fever_days_at_presentation": clamp_int(rng.normal(loc=3.1, scale=1.3, size=n), 1, 10),
            "warning_signs": warning,
            "platelet_count": platelet,
            "ns1_result": ns1,
            "igm_result": igm,
            "lab_confirmed": lab_confirmed,
            "clinical_classification": classification,
            "admitted": admitted,
            "outcome": outcome,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["onset_date"])).dt.days
    df["report_month"] = pd.to_datetime(df["report_date"]).dt.to_period("M").astype(str)
    return df


def make_malaria(rng: np.random.Generator, n: int = 260) -> pd.DataFrame:
    # More cases post-monsoon (Aug–Nov)
    dates = []
    while len(dates) < n:
        d = random_dates(rng, date(2025, 1, 1), date(2025, 12, 31), 1).iloc[0]
        if 8 <= d.month <= 11:
            if rng.random() < 0.70:
                dates.append(d)
        else:
            if rng.random() < 0.30:
                dates.append(d)
    onset = pd.Series(dates)

    report_delay = clamp_int(rng.normal(loc=1.0, scale=1.5, size=n), 0, 10)
    report_date = (pd.to_datetime(onset) + pd.to_timedelta(report_delay, unit="D")).dt.date

    rdt = rng.choice(["Positive", "Negative"], size=n, p=[0.38, 0.62])
    species = rng.choice(["Pf", "Pv", "Mixed", "Negative", "Not done"], size=n, p=[0.22, 0.14, 0.03, 0.48, 0.13])
    species = np.where(rdt == "Positive", rng.choice(["Pf", "Pv", "Mixed"], size=n, p=[0.55, 0.38, 0.07]), species)
    species = np.where(rdt == "Negative", rng.choice(["Negative", "Not done"], size=n, p=[0.82, 0.18]), species)

    confirmed = np.where((rdt == "Positive") | (np.isin(species, ["Pf", "Pv", "Mixed"])), "Yes", "No")
    severe = np.where(confirmed == "Yes", yes_no(rng, n, p_yes=0.09), yes_no(rng, n, p_yes=0.02))

    treatment = np.where(
        confirmed == "Yes",
        np.where(species == "Pv", "CQ+PQ", np.where(species == "Pf", "ACT", "ACT")),
        "None",
    )
    admitted = np.where(severe == "Yes", yes_no(rng, n, p_yes=0.65), yes_no(rng, n, p_yes=0.12))
    outcome = rng.choice(["Recovered", "Recovered", "Referred", "Death"], size=n, p=[0.83, 0.1, 0.06, 0.01])
    outcome = np.where((severe == "Yes") & (rng.random(n) < 0.05), "Death", outcome)

    df = pd.DataFrame(
        {
            "case_id": [f"MAL-{i:04d}" for i in range(1, n + 1)],
            **add_common_location_cols(rng, n),
            "village": rng.choice([f"Village-{i}" for i in range(1, 21)], size=n),
            "age_years": clamp_int(rng.normal(loc=21, scale=17, size=n), 0, 85),
            "sex": sex(rng, n),
            "onset_date": onset,
            "report_date": report_date,
            "travel_history_14d": yes_no(rng, n, p_yes=0.12),
            "rdt_result": rdt,
            "microscopy_species": species,
            "lab_confirmed": confirmed,
            "severe_malaria": severe,
            "treatment_given": treatment,
            "admitted": admitted,
            "outcome": outcome,
        }
    )
    df["epi_week"] = epi_week(df["report_date"])
    df["report_delay_days"] = (pd.to_datetime(df["report_date"]) - pd.to_datetime(df["onset_date"])).dt.days
    df["report_month"] = pd.to_datetime(df["report_date"]).dt.to_period("M").astype(str)
    return df


def analysis_afp(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("district", dropna=False)
    out = g.agg(
        total_afp_cases=("case_id", "count"),
        investigated_within_48h_pct=("investigation_delay_days", lambda x: round(100 * (x <= 2).mean(), 1)),
        adequate_stool_pct=("stool_adequate", lambda x: round(100 * (x == "Yes").mean(), 1)),
        stool_collected_pct=("stool_collected", lambda x: round(100 * (x == "Yes").mean(), 1)),
        confirmed_polio=("final_classification", lambda x: int((x == "Confirmed polio").sum())),
        polio_compatible=("final_classification", lambda x: int((x == "Polio compatible").sum())),
        followup_60d_done_pct=("followup_60d_done", lambda x: round(100 * (x == "Yes").mean(), 1)),
        residual_paralysis_pct=("residual_paralysis_60d", lambda x: round(100 * (x == "Yes").mean(), 1)),
    ).reset_index()
    out["notes"] = "Synthetic example indicators for training."
    return out


def analysis_measles(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "epi_week"], dropna=False)
    out = g.agg(
        suspected_cases=("case_id", "count"),
        specimens_collected_pct=("specimen_collected", lambda x: round(100 * (x == "Yes").mean(), 1)),
        igm_positive=("measles_igm_result", lambda x: int((x == "Positive").sum())),
        confirmed_cases=("final_classification", lambda x: int((x == "Confirmed").sum())),
        reported_within_48h_pct=("report_delay_days", lambda x: round(100 * (x <= 2).mean(), 1)),
        vitamin_a_given_pct=("vitamin_a_given", lambda x: round(100 * (x == "Yes").mean(), 1)),
    ).reset_index()
    out["positivity_rate_pct"] = np.where(out["suspected_cases"] > 0, (100 * out["igm_positive"] / out["suspected_cases"]).round(1), 0)
    return out.sort_values(["district", "epi_week"]).reset_index(drop=True)


def analysis_add(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "epi_week"], dropna=False)
    out = g.agg(
        add_cases=("case_id", "count"),
        severe_dehydration_pct=("dehydration_status", lambda x: round(100 * (x == "Severe").mean(), 1)),
        admitted_pct=("admitted", lambda x: round(100 * (x == "Yes").mean(), 1)),
        stool_tested_pct=("stool_sample_collected", lambda x: round(100 * (x == "Yes").mean(), 1)),
        cholera_positive=("culture_result", lambda x: int((x == "V. cholerae").sum())),
        deaths=("outcome", lambda x: int((x == "Death").sum())),
    ).reset_index()
    out["cfr_pct"] = np.where(out["add_cases"] > 0, (100 * out["deaths"] / out["add_cases"]).round(2), 0)
    return out.sort_values(["district", "epi_week"]).reset_index(drop=True)


def analysis_ari(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "epi_week"], dropna=False)
    out = g.agg(
        ari_cases=("case_id", "count"),
        pneumonia_pct=("pneumonia_classification", lambda x: round(100 * (x != "No pneumonia").mean(), 1)),
        severe_pneumonia_pct=("pneumonia_classification", lambda x: round(100 * (x == "Severe pneumonia").mean(), 1)),
        spo2_lt_90_pct=("spo2_percent", lambda x: round(100 * (x < 90).mean(), 1)),
        referred_pct=("referred", lambda x: round(100 * (x == "Yes").mean(), 1)),
        deaths=("outcome", lambda x: int((x == "Death").sum())),
    ).reset_index()
    out["cfr_pct"] = np.where(out["ari_cases"] > 0, (100 * out["deaths"] / out["ari_cases"]).round(2), 0)
    return out.sort_values(["district", "epi_week"]).reset_index(drop=True)


def analysis_je(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "report_month"], dropna=False)
    out = g.agg(
        aes_cases=("case_id", "count"),
        specimen_collected_pct=("specimen_date", lambda x: round(100 * x.notna().mean(), 1)),
        je_igm_positive=("je_igm_result", lambda x: int((x == "Positive").sum())),
        je_cases=("final_classification", lambda x: int((x == "JE").sum())),
        deaths=("outcome", lambda x: int((x == "Death").sum())),
        reported_within_48h_pct=("report_delay_days", lambda x: round(100 * (x <= 2).mean(), 1)),
    ).reset_index()
    out["cfr_pct"] = np.where(out["aes_cases"] > 0, (100 * out["deaths"] / out["aes_cases"]).round(2), 0)
    return out.sort_values(["district", "report_month"]).reset_index(drop=True)


def analysis_leprosy(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "report_quarter"], dropna=False)
    out = g.agg(
        cases_reported=("case_id", "count"),
        new_cases=("new_or_relapse", lambda x: int((x == "New").sum())),
        mb_pct=("case_type_pb_mb", lambda x: round(100 * (x == "MB").mean(), 1)),
        child_case_pct=("child_case", lambda x: round(100 * (x == "Yes").mean(), 1)),
        g2d_pct=("disability_grade", lambda x: round(100 * (x == 2).mean(), 1)),
        started_within_7d_pct=("treatment_started_within_7d", lambda x: round(100 * (x == "Yes").mean(), 1)),
        median_report_delay_days=("report_delay_days", lambda x: int(np.median(x))),
    ).reset_index()
    return out.sort_values(["district", "report_quarter"]).reset_index(drop=True)


def analysis_dengue(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "report_month"], dropna=False)
    out = g.agg(
        suspected_cases=("case_id", "count"),
        confirmed_cases=("lab_confirmed", lambda x: int((x == "Yes").sum())),
        warning_signs_pct=("warning_signs", lambda x: round(100 * (x == "Yes").mean(), 1)),
        admitted_pct=("admitted", lambda x: round(100 * (x == "Yes").mean(), 1)),
        deaths=("outcome", lambda x: int((x == "Death").sum())),
        reported_within_48h_pct=("report_delay_days", lambda x: round(100 * (x <= 2).mean(), 1)),
    ).reset_index()
    out["positivity_rate_pct"] = np.where(
        out["suspected_cases"] > 0, (100 * out["confirmed_cases"] / out["suspected_cases"]).round(1), 0
    )
    out["cfr_pct"] = np.where(out["suspected_cases"] > 0, (100 * out["deaths"] / out["suspected_cases"]).round(2), 0)
    return out.sort_values(["district", "report_month"]).reset_index(drop=True)


def analysis_malaria(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["district", "report_month"], dropna=False)
    out = g.agg(
        suspected_cases=("case_id", "count"),
        lab_confirmed_cases=("lab_confirmed", lambda x: int((x == "Yes").sum())),
        rdt_positive=("rdt_result", lambda x: int((x == "Positive").sum())),
        pf_cases=("microscopy_species", lambda x: int((x == "Pf").sum())),
        pv_cases=("microscopy_species", lambda x: int((x == "Pv").sum())),
        mixed_cases=("microscopy_species", lambda x: int((x == "Mixed").sum())),
        severe_pct=("severe_malaria", lambda x: round(100 * (x == "Yes").mean(), 1)),
        deaths=("outcome", lambda x: int((x == "Death").sum())),
    ).reset_index()
    out["pf_pct_among_confirmed"] = np.where(
        out["lab_confirmed_cases"] > 0, (100 * out["pf_cases"] / out["lab_confirmed_cases"]).round(1), 0
    )
    out["cfr_pct"] = np.where(out["suspected_cases"] > 0, (100 * out["deaths"] / out["suspected_cases"]).round(2), 0)
    return out.sort_values(["district", "report_month"]).reset_index(drop=True)


@dataclass(frozen=True)
class DatasetSpec:
    name: str
    raw_filename: str
    analysis_filename: str
    make_fn: callable
    analysis_fn: callable


SPECS = [
    DatasetSpec("afp_surveillance", "afp_surveillance_raw.csv", "afp_surveillance_analysis_output.csv", make_afp, analysis_afp),
    DatasetSpec(
        "measles_fever_rash_surveillance",
        "measles_fever_rash_raw.csv",
        "measles_fever_rash_analysis_output.csv",
        make_measles,
        analysis_measles,
    ),
    DatasetSpec("add_surveillance", "add_surveillance_raw.csv", "add_surveillance_analysis_output.csv", make_add, analysis_add),
    DatasetSpec("ari_surveillance", "ari_surveillance_raw.csv", "ari_surveillance_analysis_output.csv", make_ari, analysis_ari),
    DatasetSpec("je_aes_surveillance", "je_aes_raw.csv", "je_aes_analysis_output.csv", make_je, analysis_je),
    DatasetSpec("leprosy_surveillance", "leprosy_raw.csv", "leprosy_analysis_output.csv", make_leprosy, analysis_leprosy),
    DatasetSpec("dengue_surveillance", "dengue_raw.csv", "dengue_analysis_output.csv", make_dengue, analysis_dengue),
    DatasetSpec("malaria_surveillance", "malaria_raw.csv", "malaria_analysis_output.csv", make_malaria, analysis_malaria),
]


def main() -> None:
    rng = np.random.default_rng(42)
    ensure_dir(OUTPUT_DIR)

    index_rows = []
    for spec in SPECS:
        raw_df = spec.make_fn(rng)
        analysis_df = spec.analysis_fn(raw_df)

        raw_path = to_csv(raw_df, spec.raw_filename)
        analysis_path = to_csv(analysis_df, spec.analysis_filename)

        index_rows.append(
            {
                "surveillance_area": spec.name,
                "raw_file": raw_path.replace("\\", "/"),
                "analysis_output_file": analysis_path.replace("\\", "/"),
                "raw_rows": int(raw_df.shape[0]),
                "analysis_rows": int(analysis_df.shape[0]),
            }
        )

    index_df = pd.DataFrame(index_rows)
    to_csv(index_df, "README_index.csv")


if __name__ == "__main__":
    main()
