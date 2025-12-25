from __future__ import annotations

import csv
import math
import os
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import median
from typing import Any, Iterable


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"


def _read_dicts(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"Missing header: {path}")
        return [dict(r) for r in reader]


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fieldnames})


def _norm(s: Any) -> str:
    return "" if s is None else str(s).strip()


def _to_int(s: Any) -> int | None:
    v = _norm(s)
    if not v:
        return None
    try:
        return int(float(v))
    except ValueError:
        return None


def _to_float(s: Any) -> float | None:
    v = _norm(s)
    if not v:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _safe_median(values: list[float]) -> float | None:
    vals = [v for v in values if v is not None and not math.isnan(v)]
    if not vals:
        return None
    return float(median(vals))


def _format_num(v: float | int | None, ndp: int = 2) -> str:
    if v is None:
        return "NA"
    if isinstance(v, int):
        return str(v)
    if abs(v - int(v)) < 1e-9:
        return str(int(v))
    return f"{v:.{ndp}f}"


def _pct(n: int, d: int) -> float | None:
    if d <= 0:
        return None
    return n / d * 100.0


def _date_from_iso(s: str) -> date | None:
    s = _norm(s)
    if not s or s == "NA":
        return None
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def _top_n(counter: Counter[str], n: int = 10) -> list[tuple[str, int]]:
    return counter.most_common(n)


def _as_markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    row_lines = ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join([header_line, sep_line, *row_lines])


def _svg_line_chart(
    points: list[tuple[int, int]],
    title: str,
    x_label: str,
    y_label: str,
    width: int = 760,
    height: int = 320,
    margin: int = 40,
) -> str:
    if not points:
        points = [(0, 0)]
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = 0, max(ys)
    if max_x == min_x:
        max_x += 1
    if max_y == min_y:
        max_y += 1

    def sx(x: int) -> float:
        return margin + (x - min_x) / (max_x - min_x) * (width - 2 * margin)

    def sy(y: int) -> float:
        return height - margin - (y - min_y) / (max_y - min_y) * (height - 2 * margin)

    d = "M " + " L ".join(f"{sx(x):.1f} {sy(y):.1f}" for x, y in points)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect x="0" y="0" width="{width}" height="{height}" fill="white"/>
  <text x="{margin}" y="{margin-14}" font-family="Arial" font-size="14" fill="#111">{title}</text>
  <line x1="{margin}" y1="{height-margin}" x2="{width-margin}" y2="{height-margin}" stroke="#444" stroke-width="1"/>
  <line x1="{margin}" y1="{margin}" x2="{margin}" y2="{height-margin}" stroke="#444" stroke-width="1"/>
  <path d="{d}" fill="none" stroke="#2563eb" stroke-width="2"/>
  <text x="{width/2:.1f}" y="{height-8}" font-family="Arial" font-size="12" text-anchor="middle" fill="#111">{x_label}</text>
  <text x="14" y="{height/2:.1f}" font-family="Arial" font-size="12" text-anchor="middle" fill="#111" transform="rotate(-90 14 {height/2:.1f})">{y_label}</text>
</svg>
"""


def _svg_bar_chart(
    labels_values: list[tuple[str, int]],
    title: str,
    x_label: str,
    y_label: str,
    width: int = 760,
    height: int = 320,
    margin: int = 40,
) -> str:
    if not labels_values:
        labels_values = [("NA", 0)]
    max_y = max(v for _, v in labels_values) or 1
    n = len(labels_values)
    plot_w = width - 2 * margin
    plot_h = height - 2 * margin
    bar_w = plot_w / max(n, 1)

    def sy(y: int) -> float:
        return height - margin - (y / max_y) * plot_h

    rects: list[str] = []
    texts: list[str] = []
    for i, (label, value) in enumerate(labels_values):
        x = margin + i * bar_w + bar_w * 0.1
        w = bar_w * 0.8
        y = sy(value)
        h = height - margin - y
        rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#16a34a"/>')
        texts.append(
            f'<text x="{x + w/2:.1f}" y="{height - margin + 14}" font-family="Arial" font-size="10" text-anchor="middle" fill="#111">{label}</text>'
        )
        texts.append(
            f'<text x="{x + w/2:.1f}" y="{y - 6:.1f}" font-family="Arial" font-size="10" text-anchor="middle" fill="#111">{value}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect x="0" y="0" width="{width}" height="{height}" fill="white"/>
  <text x="{margin}" y="{margin-14}" font-family="Arial" font-size="14" fill="#111">{title}</text>
  <line x1="{margin}" y1="{height-margin}" x2="{width-margin}" y2="{height-margin}" stroke="#444" stroke-width="1"/>
  <line x1="{margin}" y1="{margin}" x2="{margin}" y2="{height-margin}" stroke="#444" stroke-width="1"/>
  {''.join(rects)}
  {''.join(texts)}
  <text x="{width/2:.1f}" y="{height-8}" font-family="Arial" font-size="12" text-anchor="middle" fill="#111">{x_label}</text>
  <text x="14" y="{height/2:.1f}" font-family="Arial" font-size="12" text-anchor="middle" fill="#111" transform="rotate(-90 14 {height/2:.1f})">{y_label}</text>
</svg>
"""


def _fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    # Two-sided Fisher exact p-value for 2x2, computed by enumerating tables
    # with same margins; suitable for small-to-moderate sizes here.
    row1 = a + b
    row2 = c + d
    col1 = a + c
    col2 = b + d
    n = row1 + row2

    def hypergeom_p(x: int) -> float:
        return (math.comb(col1, x) * math.comb(col2, row1 - x)) / math.comb(n, row1)

    min_x = max(0, row1 - col2)
    max_x = min(row1, col1)
    observed = hypergeom_p(a)
    p = 0.0
    for x in range(min_x, max_x + 1):
        px = hypergeom_p(x)
        if px <= observed + 1e-12:
            p += px
    return min(1.0, p)


def _or_ci95(a: int, b: int, c: int, d: int) -> tuple[float, float, float]:
    # Haldane-Anscombe correction
    a2, b2, c2, d2 = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    or_ = (a2 * d2) / (b2 * c2)
    se = math.sqrt(1 / a2 + 1 / b2 + 1 / c2 + 1 / d2)
    lo = math.exp(math.log(or_) - 1.96 * se)
    hi = math.exp(math.log(or_) + 1.96 * se)
    return or_, lo, hi


@dataclass(frozen=True)
class Manuscript:
    topic_id: str
    topic_name: str
    folder: Path
    cleaned_dataset: Path


MANUSCRIPTS: list[Manuscript] = [
    Manuscript("measles", "Measles (fever with rash)", TOPIC_ROOT / "measles_fever_rash", TOPIC_ROOT / "measles_fever_rash" / "datasets" / "measles_line_list_clean.csv"),
    Manuscript("leprosy", "Leprosy", TOPIC_ROOT / "leprosy", TOPIC_ROOT / "leprosy" / "datasets" / "leprosy_register_clean.csv"),
    Manuscript("dengue", "Dengue", TOPIC_ROOT / "dengue", TOPIC_ROOT / "dengue" / "datasets" / "dengue_line_list_clean.csv"),
    Manuscript("afp", "Acute flaccid paralysis (AFP) surveillance", TOPIC_ROOT / "afp_surveillance", TOPIC_ROOT / "afp_surveillance" / "datasets" / "afp_line_list_clean.csv"),
    Manuscript("add", "Acute diarrhoeal disease (ADD) surveillance", TOPIC_ROOT / "add_surveillance", TOPIC_ROOT / "add_surveillance" / "datasets" / "add_line_list_clean.csv"),
    Manuscript("malaria", "Malaria testing surveillance", TOPIC_ROOT / "malaria", TOPIC_ROOT / "malaria" / "datasets" / "malaria_test_line_list_clean.csv"),
    Manuscript("je", "Japanese encephalitis (JE) surveillance", TOPIC_ROOT / "je_surveillance", TOPIC_ROOT / "je_surveillance" / "datasets" / "je_line_list_clean.csv"),
    Manuscript("ari", "Acute respiratory infection (ARI) surveillance", TOPIC_ROOT / "ari_surveillance", TOPIC_ROOT / "ari_surveillance" / "datasets" / "ari_line_list_clean.csv"),
]


def _basic_time_place_person(rows: list[dict[str, str]], week_key: str = "epi_week") -> dict[str, Any]:
    week_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()
    ward_counts: Counter[str] = Counter()
    age_counts: Counter[str] = Counter()
    sex_counts: Counter[str] = Counter()

    for r in rows:
        week_counts[_norm(r.get(week_key)) or "NA"] += 1
        unit_counts[_norm(r.get("reporting_unit")) or "Unknown"] += 1
        ward_counts[_norm(r.get("ward")) or "Unknown"] += 1
        age_counts[_norm(r.get("age_group")) or "NA"] += 1
        sex_counts[_norm(r.get("sex")) or "Unknown"] += 1

    def to_sorted(counter: Counter[str]) -> list[tuple[str, int]]:
        # Prefer numeric sorting for weeks.
        items = list(counter.items())
        if all((_to_int(k) is not None or k == "NA") for k, _ in items):
            return sorted(items, key=lambda kv: (_to_int(kv[0]) is None, _to_int(kv[0]) or 0))
        return sorted(items, key=lambda kv: (-kv[1], kv[0]))

    return {
        "week_counts": to_sorted(week_counts),
        "unit_counts": unit_counts,
        "ward_counts": ward_counts,
        "age_counts": age_counts,
        "sex_counts": sex_counts,
    }


def _week_points(week_counts: list[tuple[str, int]]) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    for w, c in week_counts:
        wi = _to_int(w)
        if wi is None:
            continue
        pts.append((wi, c))
    return pts


def _write_basic_outputs(m: Manuscript, rows: list[dict[str, str]], outputs_dir: Path) -> dict[str, Any]:
    summary = _basic_time_place_person(rows)

    week_rows = [{"epi_week": w, "n": c} for w, c in summary["week_counts"] if w != "NA"]
    _write_csv(outputs_dir / "table_weekly_counts.csv", ["epi_week", "n"], week_rows)

    unit_top = _top_n(summary["unit_counts"], n=10)
    unit_rows = [{"reporting_unit": u, "n": n} for u, n in unit_top]
    _write_csv(outputs_dir / "table_top_units.csv", ["reporting_unit", "n"], unit_rows)

    age_rows = [{"age_group": k, "n": v} for k, v in summary["age_counts"].most_common()]
    _write_csv(outputs_dir / "table_age_group_counts.csv", ["age_group", "n"], age_rows)

    sex_rows = [{"sex": k, "n": v} for k, v in summary["sex_counts"].most_common()]
    _write_csv(outputs_dir / "table_sex_counts.csv", ["sex", "n"], sex_rows)

    pts = _week_points(summary["week_counts"])
    (outputs_dir / "fig_weekly_trend.svg").write_text(
        _svg_line_chart(pts, f"{m.topic_name}: weekly cases", "Epi week", "Cases"),
        encoding="utf-8",
    )

    (outputs_dir / "fig_top_units.svg").write_text(
        _svg_bar_chart(unit_top[:8], f"{m.topic_name}: top reporting units", "Reporting unit", "Cases"),
        encoding="utf-8",
    )

    age_top = [(k, v) for k, v in summary["age_counts"].items() if k != "NA"]
    age_top_sorted = sorted(age_top, key=lambda kv: (kv[0]))
    (outputs_dir / "fig_age_groups.svg").write_text(
        _svg_bar_chart(age_top_sorted, f"{m.topic_name}: age distribution", "Age group", "Cases"),
        encoding="utf-8",
    )

    return {
        "week_top": max((c, w) for w, c in summary["week_counts"] if w != "NA") if week_rows else (0, "NA"),
        "unit_top": unit_top[0] if unit_top else ("Unknown", 0),
        "total": len(rows),
    }


def _indicator_rows(m: Manuscript, rows: list[dict[str, str]]) -> list[dict[str, str]]:
    delays = [_to_float(r.get("report_delay_days")) for r in rows]
    delay_median = _safe_median([d for d in delays if d is not None])

    out: list[dict[str, str]] = []
    if delay_median is not None:
        out.append({"indicator": "Median reporting delay (days)", "value": _format_num(delay_median, 1)})

    if m.topic_id == "measles":
        specimen_yes = sum(1 for r in rows if _norm(r.get("specimen_collected")) == "Yes")
        tested = sum(1 for r in rows if _norm(r.get("igm_result")) in {"Positive", "Negative"})
        pos = sum(1 for r in rows if _norm(r.get("igm_result")) == "Positive")
        vacc_unknown = sum(1 for r in rows if _norm(r.get("vaccination_status_mcv")) == "Unknown")
        out.append({"indicator": "Specimen collected (%)", "value": _format_num(_pct(specimen_yes, len(rows)))})
        out.append({"indicator": "IgM positivity among tested (%)", "value": _format_num(_pct(pos, tested))})
        out.append({"indicator": "Unknown vaccination status (%)", "value": _format_num(_pct(vacc_unknown, len(rows)))})

    if m.topic_id == "dengue":
        confirmed = sum(1 for r in rows if _to_int(r.get("confirmed_flag")) == 1)
        tested = sum(1 for r in rows if _to_int(r.get("tested_flag")) == 1)
        severe = sum(1 for r in rows if _to_int(r.get("severity_flag")) == 1)
        platelet = [_to_float(r.get("platelet_count")) for r in rows]
        platelet_med = _safe_median([p for p in platelet if p is not None])
        out.append({"indicator": "Confirmed among total (%)", "value": _format_num(_pct(confirmed, len(rows)))})
        out.append({"indicator": "Tested among total (%)", "value": _format_num(_pct(tested, len(rows)))})
        out.append({"indicator": "Severe flag among total (%)", "value": _format_num(_pct(severe, len(rows)))})
        out.append({"indicator": "Median platelet count", "value": _format_num(platelet_med, 0)})

    if m.topic_id == "leprosy":
        mb = sum(1 for r in rows if _norm(r.get("case_type_pb_mb")) == "MB")
        g2 = sum(1 for r in rows if _norm(r.get("disability_grade_at_dx")) == "2")
        child = sum(1 for r in rows if _norm(r.get("child_case_under15")) == "Yes")
        tx_started = sum(1 for r in rows if _norm(r.get("treatment_started_training")) == "Yes")
        out.append({"indicator": "MB among total (%)", "value": _format_num(_pct(mb, len(rows)))})
        out.append({"indicator": "Grade-2 disability at diagnosis (%)", "value": _format_num(_pct(g2, len(rows)))})
        out.append({"indicator": "Child cases (<15y) (%)", "value": _format_num(_pct(child, len(rows)))})
        out.append({"indicator": "Treatment started (training) (%)", "value": _format_num(_pct(tx_started, len(rows)))})

    if m.topic_id == "afp":
        under15 = sum(1 for r in rows if _to_int(r.get("under15_flag")) == 1)
        adequate = sum(1 for r in rows if _norm(r.get("stool_adequate_training")) == "Yes")
        followup = sum(1 for r in rows if _norm(r.get("followup_60d_done")) == "Yes")
        residual = sum(1 for r in rows if _norm(r.get("residual_paralysis_60d")) == "Yes")
        out.append({"indicator": "Under-15 cases (%)", "value": _format_num(_pct(under15, len(rows)))})
        out.append({"indicator": "Adequate stool (%)", "value": _format_num(_pct(adequate, len(rows)))})
        out.append({"indicator": "60-day follow-up done (%)", "value": _format_num(_pct(followup, len(rows)))})
        out.append({"indicator": "Residual paralysis at 60d (%)", "value": _format_num(_pct(residual, followup))})

    if m.topic_id == "add":
        severe = sum(1 for r in rows if _to_int(r.get("severe_flag")) == 1)
        ors = sum(1 for r in rows if _norm(r.get("ors_given")) == "Yes")
        water_high = sum(1 for r in rows if _norm(r.get("water_source_risk_training")) == "High")
        out.append({"indicator": "Severe flag among total (%)", "value": _format_num(_pct(severe, len(rows)))})
        out.append({"indicator": "ORS given (%)", "value": _format_num(_pct(ors, len(rows)))})
        out.append({"indicator": "High-risk water source flag (%)", "value": _format_num(_pct(water_high, len(rows)))})

    if m.topic_id == "malaria":
        confirmed = sum(1 for r in rows if _to_int(r.get("confirmed_flag")) == 1)
        treated = sum(1 for r in rows if _norm(r.get("treated_as_per_protocol_training")) == "Yes")
        pf = sum(1 for r in rows if _norm(r.get("species_training")) == "Pf")
        pv = sum(1 for r in rows if _norm(r.get("species_training")) == "Pv")
        out.append({"indicator": "Confirmed among tested (%)", "value": _format_num(_pct(confirmed, len(rows)))})
        out.append({"indicator": "Treated as per protocol (training) (%)", "value": _format_num(_pct(treated, confirmed))})
        out.append({"indicator": "Pf among confirmed (%)", "value": _format_num(_pct(pf, confirmed))})
        out.append({"indicator": "Pv among confirmed (%)", "value": _format_num(_pct(pv, confirmed))})

    if m.topic_id == "je":
        aes = sum(1 for r in rows if _norm(r.get("aes_case_training")) == "Yes")
        sample = sum(1 for r in rows if _norm(r.get("sample_collected")) == "Yes")
        tested = sum(1 for r in rows if _norm(r.get("je_igm_result")) in {"Positive", "Negative"})
        pos = sum(1 for r in rows if _norm(r.get("je_igm_result")) == "Positive")
        vacc_unknown = sum(1 for r in rows if _norm(r.get("je_vaccination_status")) == "Unknown")
        deaths = sum(1 for r in rows if _norm(r.get("outcome")) == "Death")
        out.append({"indicator": "AES among total (%)", "value": _format_num(_pct(aes, len(rows)))})
        out.append({"indicator": "Specimen collected (%)", "value": _format_num(_pct(sample, aes))})
        out.append({"indicator": "JE IgM positivity among tested (%)", "value": _format_num(_pct(pos, tested))})
        out.append({"indicator": "Unknown JE vaccination status (%)", "value": _format_num(_pct(vacc_unknown, len(rows)))})
        out.append({"indicator": "Case fatality (training) (%)", "value": _format_num(_pct(deaths, len(rows)))})

    if m.topic_id == "ari":
        sari = sum(1 for r in rows if _norm(r.get("syndrome_training")) == "SARI")
        sample = sum(1 for r in rows if _norm(r.get("sample_collected")) == "Yes")
        tested = sum(1 for r in rows if _to_int(r.get("tested_flag")) == 1)
        any_pos = sum(1 for r in rows if _to_int(r.get("any_virus_positive_flag")) == 1)
        out.append({"indicator": "SARI among total (%)", "value": _format_num(_pct(sari, len(rows)))})
        out.append({"indicator": "Sample collected (%)", "value": _format_num(_pct(sample, len(rows)))})
        out.append({"indicator": "Any-virus positivity among tested (%)", "value": _format_num(_pct(any_pos, tested))})

    if not out:
        out.append({"indicator": "Total records", "value": str(len(rows))})
    return out


def _association_table(m: Manuscript, rows: list[dict[str, str]]) -> list[dict[str, str]]:
    # Optional 2x2 association for each topic; keep simple and transparent.
    # Returns rows with a,b,c,d mapping:
    # a = exposed & outcome, b = exposed & no outcome, c = unexposed & outcome, d = unexposed & no outcome
    if m.topic_id == "dengue":
        # Exposure: warning_signs_present == Yes; Outcome: hospitalized == Yes
        a = b = c = d = 0
        for r in rows:
            exp = _norm(r.get("warning_signs_present")) == "Yes"
            outc = _norm(r.get("hospitalized")) == "Yes"
            if exp and outc:
                a += 1
            elif exp and not outc:
                b += 1
            elif (not exp) and outc:
                c += 1
            else:
                d += 1
        or_, lo, hi = _or_ci95(a, b, c, d)
        p = _fisher_exact_two_sided(a, b, c, d)
        return [
            {
                "exposure": "Warning signs present",
                "outcome": "Hospitalized",
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "odds_ratio": _format_num(or_, 2),
                "ci95": f"{_format_num(lo,2)}–{_format_num(hi,2)}",
                "fisher_p": _format_num(p, 4),
            }
        ]

    if m.topic_id == "je":
        # Exposure: JE vaccination status (0 dose vs >=1 dose); Outcome: Death
        a = b = c = d = 0
        for r in rows:
            vacc = _norm(r.get("je_vaccination_status"))
            exp = vacc == "0 dose"
            outc = _norm(r.get("outcome")) == "Death"
            if exp and outc:
                a += 1
            elif exp and not outc:
                b += 1
            elif (not exp) and outc:
                c += 1
            else:
                d += 1
        or_, lo, hi = _or_ci95(a, b, c, d)
        p = _fisher_exact_two_sided(a, b, c, d)
        return [
            {
                "exposure": "JE 0-dose vaccination",
                "outcome": "Death",
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "odds_ratio": _format_num(or_, 2),
                "ci95": f"{_format_num(lo,2)}–{_format_num(hi,2)}",
                "fisher_p": _format_num(p, 4),
            }
        ]

    if m.topic_id == "ari":
        # Exposure: SARI vs ARI; Outcome: any virus positive (among tested only)
        a = b = c = d = 0
        for r in rows:
            if _to_int(r.get("tested_flag")) != 1:
                continue
            exp = _norm(r.get("syndrome_training")) == "SARI"
            outc = _to_int(r.get("any_virus_positive_flag")) == 1
            if exp and outc:
                a += 1
            elif exp and not outc:
                b += 1
            elif (not exp) and outc:
                c += 1
            else:
                d += 1
        or_, lo, hi = _or_ci95(a, b, c, d)
        p = _fisher_exact_two_sided(a, b, c, d)
        return [
            {
                "exposure": "SARI (vs ARI)",
                "outcome": "Any virus positive",
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "odds_ratio": _format_num(or_, 2),
                "ci95": f"{_format_num(lo,2)}–{_format_num(hi,2)}",
                "fisher_p": _format_num(p, 4),
            }
        ]

    return []


def _reference_block(refs: list[str]) -> str:
    lines = ["## References (metadata verification pending)"]
    for i, r in enumerate(refs, start=1):
        lines.append(f"{i}. {r}")
    return "\n".join(lines)


def _default_refs(topic_id: str) -> list[str]:
    common = [
        "World Health Organization. Public health surveillance: a tool for targeting and monitoring interventions. WHO; 2012.",
        "World Health Organization. Communicable disease surveillance and response systems: guide to monitoring and evaluating. WHO; 2006.",
    ]
    disease = {
        "measles": [
            "World Health Organization. Measles surveillance standards (WHO vaccine-preventable diseases surveillance standards). WHO; latest available edition.",
        ],
        "leprosy": [
            "World Health Organization. Guidelines for the diagnosis, treatment and prevention of leprosy. WHO; 2018.",
        ],
        "dengue": [
            "World Health Organization. Dengue: guidelines for diagnosis, treatment, prevention and control. WHO; 2009.",
        ],
        "afp": [
            "World Health Organization. Polio surveillance manual / AFP surveillance guidance (latest available edition). WHO.",
        ],
        "add": [
            "World Health Organization. Diarrhoea: why children are still dying and what can be done. WHO/UNICEF; 2009.",
        ],
        "malaria": [
            "World Health Organization. World malaria report (latest available edition). WHO.",
        ],
        "je": [
            "World Health Organization. Japanese encephalitis vaccines: WHO position paper (latest available edition). Weekly Epidemiological Record.",
        ],
        "ari": [
            "World Health Organization. Global Influenza Surveillance and Response System (GISRS) guidance / respiratory surveillance resources. WHO.",
        ],
    }
    return [*common, *disease.get(topic_id, [])]


def build_one(m: Manuscript) -> None:
    rows = _read_dicts(m.cleaned_dataset)
    outputs_dir = m.folder / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    basic = _write_basic_outputs(m, rows, outputs_dir)

    indicators = _indicator_rows(m, rows)
    _write_csv(outputs_dir / "table_indicators.csv", ["indicator", "value"], indicators)

    assoc = _association_table(m, rows)
    if assoc:
        _write_csv(
            outputs_dir / "table_association_2x2.csv",
            ["exposure", "outcome", "a", "b", "c", "d", "odds_ratio", "ci95", "fisher_p"],
            assoc,
        )

    # Small, embeddable tables
    top_week_n, top_week = basic["week_top"]
    top_unit, top_unit_n = basic["unit_top"]

    md_week = _as_markdown_table(
        ["Epi week", "Cases"],
        [[r["epi_week"], r["n"]] for r in _read_dicts(outputs_dir / "table_weekly_counts.csv")[:8]],
    )
    md_units = _as_markdown_table(
        ["Reporting unit", "Cases"],
        [[r["reporting_unit"], r["n"]] for r in _read_dicts(outputs_dir / "table_top_units.csv")[:8]],
    )
    md_ind = _as_markdown_table(
        ["Indicator", "Value"],
        [[r["indicator"], r["value"]] for r in indicators[:8]],
    )

    assoc_block = ""
    if assoc:
        a = assoc[0]
        assoc_block = (
            "\n\n### Association (2×2)\n"
            + _as_markdown_table(
                ["Exposure", "Outcome", "OR (95% CI)", "Fisher p"],
                [[a["exposure"], a["outcome"], f'{a["odds_ratio"]} ({a["ci95"]})', a["fisher_p"]]],
            )
            + f"\n\nFull table: `outputs/table_association_2x2.csv`"
        )

    # Research question: keep feasible and aligned with surveillance analyses.
    rq = (
        f"Among routinely reported cases in the {m.topic_name} line list, what were the time–place–person patterns, "
        "key programmatic indicators (timeliness/completeness/positivity as applicable), and a selected association relevant to action planning?"
    )

    manuscript = f"""---
title: "Time–place–person analysis of {m.topic_name}: a retrospective surveillance dataset study"
topic_id: "{m.topic_id}"
data_source: "{m.cleaned_dataset.relative_to(REPO_ROOT)}"
generated_by: "scripts/build_research_manuscripts.py"
---

# Time–place–person analysis of {m.topic_name}: a retrospective surveillance dataset study

## Abstract
**Background:** Routine surveillance datasets can support rapid situational awareness by describing burden over time, geographic clustering, and affected groups. <sup>1,2</sup>  
**Objective:** To describe time–place–person patterns and key surveillance indicators for {m.topic_name}.  
**Methods:** Retrospective analysis of an anonymized synthetic line list (training dataset). Weekly counts, unit-wise counts, and demographic distributions were summarized; topic-specific indicators were computed.  
**Results:** The dataset contained **n={basic["total"]}** records. The highest weekly count occurred in **epi week {top_week} (n={top_week_n})** and the highest reporting unit was **{top_unit} (n={top_unit_n})**. Key indicators are summarized in Table 3.  
**Conclusions:** The analysis identifies actionable patterns and data quality gaps suitable for short-cycle improvements in reporting completeness, timeliness, and response readiness.

## Introduction
Surveillance systems enable timely detection of increases, characterization of affected populations, and programmatic decision-making. <sup>1,2</sup> Using a structured time–place–person approach supports rapid interpretation and prioritization. <sup>1</sup>

## Research question
{rq}

## Methods
### Study design
Retrospective descriptive analysis of a surveillance line list (synthetic training dataset) within four reporting units and wards.

### Data source and extraction
Cleaned dataset used: `{m.cleaned_dataset.relative_to(REPO_ROOT)}`. Variables used included epi week, reporting unit, ward, age group, sex, and topic-specific program variables. No personal identifiers were present.

### Outcomes and indicators
Primary outputs were weekly case counts, reporting-unit burden, and demographic distribution. Topic-specific indicators (e.g., specimen collection, positivity, disability grade, severe flags) were calculated as proportions with denominators defined in `outputs/table_indicators.csv`.

### Statistical analysis
Counts and proportions were computed. Where shown, a single 2×2 association is reported as an odds ratio (Haldane–Anscombe correction) with Fisher’s exact p-value.

## Results
### Figure 1. Weekly trend
![](outputs/fig_weekly_trend.svg)

### Figure 2. Top reporting units
![](outputs/fig_top_units.svg)

### Figure 3. Age distribution
![](outputs/fig_age_groups.svg)

### Table 1. Weekly counts (first 8 weeks shown)
{md_week}

Full table: `outputs/table_weekly_counts.csv`

### Table 2. Top reporting units
{md_units}

Full table: `outputs/table_top_units.csv`

### Table 3. Key indicators
{md_ind}

Full indicator table: `outputs/table_indicators.csv`{assoc_block}

## Interpretation
The peak week and top reporting unit suggest where verification, field review, or intensified response actions would be most efficient. The indicator summary highlights likely data-quality or workflow issues (e.g., specimen collection or documentation completeness) that can bias interpretation if not addressed.

## Discussion
This time–place–person analysis provides a reproducible snapshot of surveillance performance and epidemiologic patterns. Programmatic interpretation should consider changes in reporting behavior, access to testing, and potential duplicate or incomplete records. <sup>1,2</sup>

### Limitations
- Synthetic training dataset; results are illustrative and should not be generalized to real populations.
- Case classifications are training definitions and may not reflect official program algorithms.
- Missingness and misclassification can affect indicators and any association estimates.

## Conclusions and recommendations
1. Prioritize verification in high-burden units and peak weeks (line list review, deduplication, completeness checks).
2. Improve timeliness and completeness for key fields driving indicators (dates, classification/testing, outcomes).
3. Use a short feedback loop (weekly review) to monitor whether reporting and response metrics improve.

## Literature search plan (for real-world manuscript)
Planned sources: PubMed/MEDLINE, WHO IRIS, national program guidelines, and surveillance manuals.  
Example query (PubMed): `({m.topic_name} OR {m.topic_id}) AND (surveillance OR outbreak OR \"time series\" OR \"epidemic curve\") AND (district OR community OR routine)`.

{_reference_block(_default_refs(m.topic_id))}
"""

    (m.folder / "manuscript.md").write_text(manuscript, encoding="utf-8")


def main() -> None:
    # Allow limiting execution: TOPICS=measles,dengue
    only = _norm(os.environ.get("TOPICS"))
    selected = {t.strip() for t in only.split(",") if t.strip()} if only else None

    for m in MANUSCRIPTS:
        if selected and m.topic_id not in selected:
            continue
        if not m.cleaned_dataset.exists():
            raise FileNotFoundError(f"Missing cleaned dataset: {m.cleaned_dataset}")
        build_one(m)

    print("Wrote manuscripts and outputs under:", TOPIC_ROOT)


if __name__ == "__main__":
    main()

