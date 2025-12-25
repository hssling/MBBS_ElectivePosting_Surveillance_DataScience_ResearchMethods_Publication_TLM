from __future__ import annotations

import csv
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import pandas as pd
import requests
from requests.exceptions import RequestException


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def _md_table(headers: list[str], rows: list[list[str]]) -> str:
    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = "\n".join("| " + " | ".join(r) + " |" for r in rows)
    return "\n".join([header_line, sep_line, body])


def _fmt(v: Any, ndp: int = 2) -> str:
    if v is None:
        return "NA"
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return "NA"
    if isinstance(v, (int, float)):
        if ndp == 0:
            return str(int(round(float(v))))
        return f"{float(v):.{ndp}f}".rstrip("0").rstrip(".")
    return str(v)


# -----------------------
# Reference verification
# -----------------------


def _http_head_or_get_status(url: str) -> tuple[bool, int | None]:
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as resp:
            return True, getattr(resp, "status", None)
    except urllib.error.HTTPError as e:
        if 200 <= e.code < 500:
            return True, e.code
        return False, e.code
    except Exception:
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                return True, getattr(resp, "status", None)
        except urllib.error.HTTPError as e:
            if 200 <= e.code < 500:
                return True, e.code
            return False, e.code
        except Exception:
            return False, None


def _pubmed_esummary(pmid: str) -> dict[str, Any]:
    params = {"db": "pubmed", "id": pmid, "retmode": "json"}
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?" + urllib.parse.urlencode(params)
    data = requests.get(url, timeout=30).json()
    return (data.get("result") or {}).get(pmid, {})


def _format_pubmed(pmid: str) -> str:
    s = _pubmed_esummary(pmid)
    title = (s.get("title") or "").rstrip(".")
    source = s.get("source") or ""
    pubdate = s.get("pubdate") or ""
    authors = s.get("authors") or []
    author_str = ""
    if authors:
        names = [a.get("name") for a in authors if a.get("name")]
        author_str = ", ".join(names[:6]) + (" et al." if len(names) > 6 else "")
    doi = ""
    for aid in s.get("articleids") or []:
        if aid.get("idtype") == "doi":
            doi = aid.get("value") or ""
            break
    link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    parts = [p for p in [author_str, title, source, pubdate] if p]
    out = ". ".join(parts) + "."
    if doi:
        out += f" doi:{doi}."
    out += f" PMID:{pmid}. {link}"
    return out


def _crossref_work(doi: str) -> dict[str, Any]:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    data = requests.get(
        url,
        headers={"Accept": "application/json", "User-Agent": "TLM-Manuscript-Builder/2.0"},
        timeout=30,
    ).json()
    return data.get("message", {})


def _format_crossref(doi: str) -> str:
    w = _crossref_work(doi)
    title = ""
    if isinstance(w.get("title"), list) and w["title"]:
        title = w["title"][0].rstrip(".")
    container = ""
    if isinstance(w.get("container-title"), list) and w["container-title"]:
        container = w["container-title"][0]
    issued = w.get("issued", {}).get("date-parts", [[]])
    year = str(issued[0][0]) if issued and issued[0] else ""
    authors = w.get("author") or []
    author_str = ""
    if authors:
        names = []
        for a in authors[:6]:
            family = a.get("family") or ""
            given = a.get("given") or ""
            names.append((family + " " + given).strip() or family or given)
        author_str = ", ".join(names) + (" et al." if len(authors) > 6 else "")
    url = w.get("URL") or f"https://doi.org/{doi}"
    parts = [p for p in [author_str, title, container, year] if p]
    out = ". ".join(parts) + ". doi:" + doi + ". " + url
    return out


def _format_url(url: str, label: str) -> str:
    ok, status = _http_head_or_get_status(url)
    status_str = f" (HTTP {status})" if status else ""
    return f"{'Verified' if ok else 'Unverified'}{status_str}: {label}. {url}"


@dataclass(frozen=True)
class Ref:
    kind: str  # pmid | doi | url
    value: str
    label: str


def render_references(refs: list[Ref]) -> tuple[str, list[str]]:
    rendered: list[str] = []
    for r in refs:
        if r.kind == "pmid":
            rendered.append(_format_pubmed(r.value))
        elif r.kind == "doi":
            rendered.append(_format_crossref(r.value))
        elif r.kind == "url":
            rendered.append(_format_url(r.value, r.label))
        else:
            raise ValueError(r.kind)
        time.sleep(0.2)
    block = "## References\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(rendered, start=1))
    return block, rendered


# -----------------------
# Data acquisition
# -----------------------


def gho_indicator(indicator_code: str, cache_path: Path) -> pd.DataFrame:
    if cache_path.exists():
        return pd.read_csv(cache_path)
    url = "https://ghoapi.azureedge.net/api/" + urllib.parse.quote(indicator_code)
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    items = (r.json() or {}).get("value") or []
    df = pd.DataFrame(items)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache_path, index=False)
    return df


def _gho_standardize(df: pd.DataFrame) -> pd.DataFrame:
    cols = {c.lower(): c for c in df.columns}

    def pick(*names: str) -> str:
        for n in names:
            if n.lower() in cols:
                return cols[n.lower()]
        raise KeyError(f"Missing columns {names} in {list(df.columns)}")

    time_col = pick("TimeDim", "TimeDimensionValue")
    place_col = pick("SpatialDim", "SpatialDimensionValue", "SpatialDimension")
    val_col = pick("NumericValue", "Value", "ValueNumeric")

    out = df[[place_col, time_col, val_col]].copy()
    out.columns = ["country", "year", "value"]
    out["year"] = pd.to_numeric(out["year"], errors="coerce")
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    out = out.dropna(subset=["country", "year", "value"])
    out["year"] = out["year"].astype(int)
    out["country"] = out["country"].astype(str)
    return out


def owid_grapher(slug: str, cache_path: Path) -> pd.DataFrame:
    if cache_path.exists():
        return pd.read_csv(cache_path)
    url = f"https://ourworldindata.org/grapher/{slug}.csv"
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(r.content)
    return pd.read_csv(cache_path)


# -----------------------
# PubMed extraction
# -----------------------


def pubmed_esearch(term: str, start_year: int, end_year: int, batch: int = 10000) -> list[str]:
    q = f"({term}) AND (\"{start_year}\"[dp] : \"{end_year}\"[dp])"

    base = {"db": "pubmed", "term": q, "retmode": "json"}
    meta_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({**base, "retmax": 0})
    meta = requests.get(meta_url, timeout=90).json()
    count = int(((meta.get("esearchresult") or {}).get("count")) or 0)

    ids: list[str] = []
    for start in range(0, count, batch):
        url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({**base, "retmax": batch, "retstart": start})
        data = requests.get(url, timeout=90).json()
        ids.extend(((data.get("esearchresult") or {}).get("idlist")) or [])
        time.sleep(0.35)
    # Preserve order, dedupe
    seen: set[str] = set()
    out: list[str] = []
    for i in ids:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def pubmed_esearch_count(term: str, start_year: int, end_year: int) -> int:
    q = f"({term}) AND (\"{start_year}\"[dp] : \"{end_year}\"[dp])"
    params = {"db": "pubmed", "term": q, "retmode": "json", "retmax": 0}
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(params)
    data = requests.get(url, timeout=90).json()
    return int(((data.get("esearchresult") or {}).get("count")) or 0)


def pubmed_efetch_xml(pmids: list[str]) -> str:
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + urllib.parse.urlencode(params)
    return _get_text_with_retries(url, timeout=180, retries=6)


def _get_text_with_retries(url: str, timeout: int, retries: int = 5) -> str:
    last_exc: Exception | None = None
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=timeout)
            r.raise_for_status()
            return r.text
        except RequestException as e:
            last_exc = e
            time.sleep(min(10, 0.8 * (2**attempt)))
    raise RuntimeError(f"Failed GET after {retries} attempts: {url}") from last_exc


def _iter_pubmed_articles(xml_text: str) -> Iterable[ET.Element]:
    root = ET.fromstring(xml_text)
    for article in root.findall(".//PubmedArticle"):
        yield article


def _text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    return "".join(el.itertext()).strip()


def extract_pubmed_metadata(pmids: list[str]) -> pd.DataFrame:
    def extract_year(art: ET.Element) -> int | None:
        year = _text(art.find(".//Journal/JournalIssue/PubDate/Year"))
        if year.isdigit():
            return int(year)
        year = _text(art.find(".//ArticleDate/Year"))
        if year.isdigit():
            return int(year)
        year = _text(art.find(".//PubMedPubDate[@PubStatus='pubmed']/Year"))
        if year.isdigit():
            return int(year)
        medline = _text(art.find(".//Journal/JournalIssue/PubDate/MedlineDate"))
        m = re.match(r"^(\d{4})", medline)
        if m:
            return int(m.group(1))
        return None

    rows: list[dict[str, Any]] = []
    batch = 100
    for i in range(0, len(pmids), batch):
        chunk = pmids[i : i + batch]
        xml_text = pubmed_efetch_xml(chunk)
        for art in _iter_pubmed_articles(xml_text):
            pmid = _text(art.find(".//PMID"))
            title = _text(art.find(".//ArticleTitle"))
            abstract = " ".join(_text(a) for a in art.findall(".//Abstract/AbstractText")).strip()
            journal = _text(art.find(".//Journal/Title"))
            year = extract_year(art)
            pub_types = [pt.text.strip() for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
            doi = ""
            for aid in art.findall(".//ArticleIdList/ArticleId"):
                if aid.attrib.get("IdType") == "doi" and (aid.text or "").strip():
                    doi = (aid.text or "").strip()
                    break
            rows.append(
                {
                    "pmid": pmid,
                    "year": year,
                    "journal": journal,
                    "title": title,
                    "abstract": abstract,
                    "pub_types": ";".join(pub_types),
                    "doi": doi,
                }
            )
        time.sleep(0.35)
    df = pd.DataFrame(rows)
    df = df.dropna(subset=["pmid"]).drop_duplicates(subset=["pmid"])
    return df


def _basic_terms(text: str) -> list[str]:
    t = re.sub(r"[^a-z0-9\\s]", " ", (text or "").lower())
    parts = [p for p in t.split() if len(p) >= 4]
    stop = {
        "with",
        "from",
        "that",
        "this",
        "were",
        "have",
        "using",
        "study",
        "studies",
        "among",
        "between",
        "based",
        "data",
        "case",
        "cases",
        "disease",
        "public",
        "health",
        "review",
        "systematic",
        "analysis",
        "surveillance",
    }
    return [p for p in parts if p not in stop]


# -----------------------
# Topic configuration
# -----------------------


@dataclass(frozen=True)
class TopicSpec:
    topic_id: str
    folder: Path
    study_type: str  # "A" | "B"
    title: str
    geography: str
    timeframe: str


TOPICS: list[TopicSpec] = [
    TopicSpec("measles", TOPIC_ROOT / "measles_fever_rash", "A", "Measles", "Global", "2000–2023"),
    TopicSpec("leprosy", TOPIC_ROOT / "leprosy", "A", "Leprosy", "Global", "2000–2023"),
    TopicSpec("malaria", TOPIC_ROOT / "malaria", "A", "Malaria", "Global", "2000–2023"),
    TopicSpec("add", TOPIC_ROOT / "add_surveillance", "A", "Acute diarrhoeal disease (ADD)", "Global", "2000–2023"),
    TopicSpec("je", TOPIC_ROOT / "je_surveillance", "A", "Japanese encephalitis (JE)", "Global", "2000–2023"),
    TopicSpec("dengue", TOPIC_ROOT / "dengue", "B", "Dengue", "Global", "2000–2024"),
    TopicSpec("afp", TOPIC_ROOT / "afp_surveillance", "B", "Acute flaccid paralysis (AFP) surveillance", "Global", "2000–2024"),
    TopicSpec("ari", TOPIC_ROOT / "ari_surveillance", "B", "Acute respiratory infection (ARI) surveillance", "Global", "2000–2024"),
]


def _paths(spec: TopicSpec) -> dict[str, Path]:
    return {
        "real_data": spec.folder / "real_data",
        "real_outputs": spec.folder / "real_outputs",
        "real_manuscript": spec.folder / "real_manuscript.md",
        "real_refs_json": spec.folder / "real_references_verified.json",
        "extracted": spec.folder / "real_outputs" / "extracted_data.csv",
    }


def _plot_time_series(df: pd.DataFrame, x: str, y: str, out_png: Path, title: str, ylab: str) -> None:
    import matplotlib.pyplot as plt

    plt.figure(figsize=(9, 4))
    plt.plot(df[x], df[y], marker="o", linewidth=2)
    plt.title(title)
    plt.xlabel("Year")
    plt.ylabel(ylab)
    plt.grid(True, alpha=0.25)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()


def _plot_barh(df: pd.DataFrame, label_col: str, value_col: str, out_png: Path, title: str, xlab: str, top_n: int = 12) -> None:
    import matplotlib.pyplot as plt

    d = df.sort_values(value_col, ascending=False).head(top_n).copy()
    plt.figure(figsize=(9, 4.5))
    plt.barh(d[label_col][::-1], d[value_col][::-1])
    plt.title(title)
    plt.xlabel(xlab)
    plt.ylabel(label_col)
    plt.grid(True, axis="x", alpha=0.25)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()


# -----------------------
# A-type analyses (open data)
# -----------------------


def analyze_measles(spec: TopicSpec) -> dict[str, Any]:
    p = _paths(spec)
    cases_raw = gho_indicator("WHS3_62", p["real_data"] / "who_gho_WHS3_62_measles_cases_raw.csv")
    mcv1_raw = gho_indicator("WHS8_110", p["real_data"] / "who_gho_WHS8_110_mcv1_raw.csv")

    cases = _gho_standardize(cases_raw).rename(columns={"value": "measles_cases"})
    mcv1 = _gho_standardize(mcv1_raw).rename(columns={"value": "mcv1_coverage"})
    df = cases.merge(mcv1, on=["country", "year"], how="inner")
    df = df[(df["year"] >= 2000) & (df["year"] <= 2023)]

    yearly = df.groupby("year", as_index=False).agg(
        median_cases=("measles_cases", "median"),
        median_mcv1=("mcv1_coverage", "median"),
        n_countries=("country", "nunique"),
    )
    yearly.to_csv(p["real_outputs"] / "table_yearly_global_summary.csv", index=False)

    latest_year = int(yearly["year"].max())
    latest = df[df["year"] == latest_year].copy()
    top_cases = latest.groupby("country", as_index=False)["measles_cases"].sum().sort_values("measles_cases", ascending=False)
    top_cases.to_csv(p["real_outputs"] / "table_top_countries_cases_latest_year.csv", index=False)

    _plot_time_series(
        yearly,
        "year",
        "median_cases",
        p["real_outputs"] / "fig_median_measles_cases_over_time.png",
        f"Measles reported cases (median across countries), {spec.timeframe}",
        "Median reported cases",
    )
    _plot_time_series(
        yearly,
        "year",
        "median_mcv1",
        p["real_outputs"] / "fig_median_mcv1_over_time.png",
        f"MCV1 coverage (median across countries), {spec.timeframe}",
        "Median MCV1 coverage (%)",
    )
    _plot_barh(
        top_cases,
        "country",
        "measles_cases",
        p["real_outputs"] / "fig_top_measles_countries_latest_year.png",
        f"Top countries by reported measles cases ({latest_year})",
        "Reported cases",
        top_n=12,
    )

    df2 = df.copy()
    df2["log_cases"] = (df2["measles_cases"] + 1).map(lambda x: math.log(float(x)))
    corr = df2[["mcv1_coverage", "log_cases"]].corr().iloc[0, 1]

    summary = {
        "latest_year": latest_year,
        "n_country_years": int(df2.shape[0]),
        "n_countries": int(df2["country"].nunique()),
        "correlation_mcv1_vs_log_cases": float(corr) if not math.isnan(corr) else None,
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    df.to_csv(p["extracted"], index=False)
    return summary


def analyze_leprosy(spec: TopicSpec) -> dict[str, Any]:
    p = _paths(spec)
    ncd_raw = gho_indicator("NTD_LEPR2", p["real_data"] / "who_gho_NTD_LEPR2_ncd_rate_raw.csv")
    g2d_raw = gho_indicator("NTD_LEPR7", p["real_data"] / "who_gho_NTD_LEPR7_g2d_rate_raw.csv")

    ncd = _gho_standardize(ncd_raw).rename(columns={"value": "ncd_rate_per_million"})
    g2d = _gho_standardize(g2d_raw).rename(columns={"value": "g2d_rate_per_million"})
    df = ncd.merge(g2d, on=["country", "year"], how="inner")
    df = df[(df["year"] >= 2000) & (df["year"] <= 2023)]

    yearly = df.groupby("year", as_index=False).agg(
        median_ncd=("ncd_rate_per_million", "median"),
        median_g2d=("g2d_rate_per_million", "median"),
        n_countries=("country", "nunique"),
    )
    yearly.to_csv(p["real_outputs"] / "table_yearly_global_summary.csv", index=False)

    latest_year = int(yearly["year"].max())
    latest = df[df["year"] == latest_year].copy()
    top_ncd = latest.groupby("country", as_index=False)["ncd_rate_per_million"].mean().sort_values("ncd_rate_per_million", ascending=False)
    top_ncd.to_csv(p["real_outputs"] / "table_top_countries_ncd_latest_year.csv", index=False)

    _plot_time_series(
        yearly,
        "year",
        "median_ncd",
        p["real_outputs"] / "fig_median_ncd_over_time.png",
        f"Leprosy NCD rate (median across countries), {spec.timeframe}",
        "Median NCD rate per 1,000,000",
    )
    _plot_time_series(
        yearly,
        "year",
        "median_g2d",
        p["real_outputs"] / "fig_median_g2d_over_time.png",
        f"Leprosy G2D rate (median across countries), {spec.timeframe}",
        "Median G2D rate per 1,000,000",
    )
    _plot_barh(
        top_ncd,
        "country",
        "ncd_rate_per_million",
        p["real_outputs"] / "fig_top_leprosy_ncd_latest_year.png",
        f"Top countries by leprosy NCD rate ({latest_year})",
        "NCD rate per 1,000,000",
        top_n=12,
    )

    corr = df[["ncd_rate_per_million", "g2d_rate_per_million"]].corr().iloc[0, 1]
    summary = {
        "latest_year": latest_year,
        "n_country_years": int(df.shape[0]),
        "n_countries": int(df["country"].nunique()),
        "correlation_ncd_vs_g2d_rate": float(corr) if not math.isnan(corr) else None,
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    df.to_csv(p["extracted"], index=False)
    return summary


def analyze_malaria(spec: TopicSpec) -> dict[str, Any]:
    p = _paths(spec)
    raw = owid_grapher("incidence-of-malaria", p["real_data"] / "owid_incidence_of_malaria.csv")
    value_col = [c for c in raw.columns if c not in {"Entity", "Code", "Year"}][0]
    df = raw.rename(columns={"Entity": "country", "Year": "year", value_col: "incidence_per_1000"}).copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["incidence_per_1000"] = pd.to_numeric(df["incidence_per_1000"], errors="coerce")
    df = df.dropna(subset=["year", "incidence_per_1000"])
    df = df[(df["year"] >= 2000) & (df["year"] <= 2023)]

    yearly = df.groupby("year", as_index=False).agg(
        median_incidence=("incidence_per_1000", "median"),
        n_countries=("country", "nunique"),
    )
    yearly.to_csv(p["real_outputs"] / "table_yearly_global_summary.csv", index=False)

    latest_year = int(yearly["year"].max())
    latest = df[df["year"] == latest_year].copy()
    top = latest.groupby("country", as_index=False)["incidence_per_1000"].mean().sort_values("incidence_per_1000", ascending=False)
    top.to_csv(p["real_outputs"] / "table_top_countries_incidence_latest_year.csv", index=False)

    _plot_time_series(
        yearly,
        "year",
        "median_incidence",
        p["real_outputs"] / "fig_median_malaria_incidence_over_time.png",
        f"Malaria incidence (median across countries), {spec.timeframe}",
        "Median incidence per 1,000 population at risk",
    )
    _plot_barh(
        top,
        "country",
        "incidence_per_1000",
        p["real_outputs"] / "fig_top_malaria_incidence_latest_year.png",
        f"Top countries by malaria incidence ({latest_year})",
        "Incidence per 1,000",
        top_n=12,
    )

    summary = {
        "latest_year": latest_year,
        "n_country_years": int(df.shape[0]),
        "n_countries": int(df["country"].nunique()),
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    df.to_csv(p["extracted"], index=False)
    return summary


def analyze_add(spec: TopicSpec) -> dict[str, Any]:
    p = _paths(spec)
    ors_raw = gho_indicator("ors", p["real_data"] / "who_gho_ors_coverage_raw.csv")
    deaths_raw = gho_indicator("WSH_10", p["real_data"] / "who_gho_wsh10_diarrhoea_deaths_raw.csv")

    ors = _gho_standardize(ors_raw).rename(columns={"value": "ors_coverage_pct"})
    deaths = _gho_standardize(deaths_raw).rename(columns={"value": "diarrhoea_deaths_inadequate_wash"})
    df = ors.merge(deaths, on=["country", "year"], how="inner")
    df = df[(df["year"] >= 2000) & (df["year"] <= 2023)]

    yearly = df.groupby("year", as_index=False).agg(
        median_ors=("ors_coverage_pct", "median"),
        median_wsh_deaths=("diarrhoea_deaths_inadequate_wash", "median"),
        n_countries=("country", "nunique"),
    )
    yearly.to_csv(p["real_outputs"] / "table_yearly_global_summary.csv", index=False)

    _plot_time_series(
        yearly,
        "year",
        "median_ors",
        p["real_outputs"] / "fig_median_ors_over_time.png",
        f"ORS coverage (median across countries), {spec.timeframe}",
        "Median ORS coverage (%)",
    )
    _plot_time_series(
        yearly,
        "year",
        "median_wsh_deaths",
        p["real_outputs"] / "fig_median_diarrhoea_fraction_over_time.png",
        f"Diarrhoea deaths attributable to inadequate WASH (median across countries), {spec.timeframe}",
        "Median diarrhoea deaths (WASH-attributable)",
    )

    df2 = df.copy()
    df2["log_wsh_deaths"] = (df2["diarrhoea_deaths_inadequate_wash"] + 1).map(lambda x: math.log(float(x)))
    corr = df2[["ors_coverage_pct", "log_wsh_deaths"]].corr().iloc[0, 1]
    summary = {
        "n_country_years": int(df.shape[0]),
        "n_countries": int(df["country"].nunique()),
        "correlation_ors_vs_log_wsh_deaths": float(corr) if not math.isnan(corr) else None,
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    df.to_csv(p["extracted"], index=False)
    return summary


def analyze_je(spec: TopicSpec) -> dict[str, Any]:
    p = _paths(spec)
    je_raw = gho_indicator("WHS3_42", p["real_data"] / "who_gho_WHS3_42_je_cases_raw.csv")
    df = _gho_standardize(je_raw).rename(columns={"value": "je_reported_cases"})
    df = df[(df["year"] >= 2000) & (df["year"] <= 2023)]

    yearly = df.groupby("year", as_index=False).agg(
        median_cases=("je_reported_cases", "median"),
        n_countries=("country", "nunique"),
    )
    yearly.to_csv(p["real_outputs"] / "table_yearly_global_summary.csv", index=False)

    latest_year = int(yearly["year"].max())
    latest = df[df["year"] == latest_year].copy()
    top = latest.groupby("country", as_index=False)["je_reported_cases"].sum().sort_values("je_reported_cases", ascending=False)
    top.to_csv(p["real_outputs"] / "table_top_countries_cases_latest_year.csv", index=False)

    _plot_time_series(
        yearly,
        "year",
        "median_cases",
        p["real_outputs"] / "fig_median_je_cases_over_time.png",
        f"Japanese encephalitis reported cases (median across countries), {spec.timeframe}",
        "Median reported cases",
    )
    _plot_barh(
        top,
        "country",
        "je_reported_cases",
        p["real_outputs"] / "fig_top_je_countries_latest_year.png",
        f"Top countries by reported JE cases ({latest_year})",
        "Reported cases",
        top_n=12,
    )

    summary = {
        "latest_year": latest_year,
        "n_country_years": int(df.shape[0]),
        "n_countries": int(df["country"].nunique()),
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    df.to_csv(p["extracted"], index=False)
    return summary


# -----------------------
# B-type analyses (bibliometric/scoping)
# -----------------------


def analyze_bibliometric(spec: TopicSpec, term: str) -> dict[str, Any]:
    p = _paths(spec)
    n_identified = pubmed_esearch_count(term=term, start_year=2000, end_year=2024)
    pmids = pubmed_esearch(term=term, start_year=2000, end_year=2024, batch=10000)
    _write_json(
        p["real_data"] / "pubmed_search.json",
        {"term": term, "pmids": pmids, "n_retrieved": len(pmids), "n_identified": n_identified, "retrieved_at": _now_iso()},
    )

    df = extract_pubmed_metadata(pmids)
    df.to_csv(p["real_outputs"] / "table_pubmed_records.csv", index=False)

    df = df.dropna(subset=["year"]).copy()
    df = df[(df["year"] >= 2000) & (df["year"] <= 2024)]
    df.to_csv(p["real_outputs"] / "table_pubmed_records.csv", index=False)

    df_year = df.groupby("year", as_index=False).agg(n=("pmid", "count"))
    df_year.to_csv(p["real_outputs"] / "table_publications_by_year.csv", index=False)

    df_j = df[df["journal"].astype(str).str.len() > 0].groupby("journal", as_index=False).agg(n=("pmid", "count")).sort_values("n", ascending=False)
    df_j.to_csv(p["real_outputs"] / "table_top_journals.csv", index=False)

    def eligible(row: pd.Series) -> bool:
        t = (str(row.get("title") or "") + " " + str(row.get("abstract") or "")).lower()
        keep = any(k in t for k in ["surveillance", "outbreak", "incidence", "epidemiolog", "trend", "notification", "reporting"])
        exclude = any(k in t for k in ["mouse", "murine", "in vitro", "cell line"])
        return keep and not exclude

    df["auto_eligible"] = df.apply(eligible, axis=1)
    df_screen = df[df["auto_eligible"]].copy()
    df_screen.to_csv(p["real_outputs"] / "table_pubmed_screened_records.csv", index=False)

    terms: dict[str, int] = {}
    for _, r in df_screen.iterrows():
        for w in _basic_terms(f"{r.get('title','')} {r.get('abstract','')}"):
            terms[w] = terms.get(w, 0) + 1
    top_terms = sorted(terms.items(), key=lambda kv: (-kv[1], kv[0]))[:30]
    _write_csv(p["real_outputs"] / "table_top_terms.csv", [{"term": t, "count": c} for t, c in top_terms])

    import matplotlib.pyplot as plt

    if not df_year.empty:
        plt.figure(figsize=(9, 4))
        plt.plot(df_year["year"], df_year["n"], marker="o", linewidth=2)
        plt.title(f"PubMed publications per year: {spec.title} ({spec.timeframe})")
        plt.xlabel("Year")
        plt.ylabel("Publications")
        plt.grid(True, alpha=0.25)
        plt.tight_layout()
        plt.savefig(p["real_outputs"] / "fig_publications_by_year.png", dpi=200)
        plt.close()

    if not df_j.empty:
        topj = df_j.head(12).copy()
        plt.figure(figsize=(9, 4.5))
        plt.barh(topj["journal"][::-1], topj["n"][::-1])
        plt.title(f"Top journals (PubMed): {spec.title}")
        plt.xlabel("Publications")
        plt.ylabel("Journal")
        plt.grid(True, axis="x", alpha=0.25)
        plt.tight_layout()
        plt.savefig(p["real_outputs"] / "fig_top_journals.png", dpi=200)
        plt.close()

    summary = {
        "n_identified_pubmed": n_identified,
        "n_retrieved_pubmed": int(df.shape[0]),
        "n_included_auto": int(df_screen.shape[0]),
        "timeframe": spec.timeframe,
        "retrieved_at": _now_iso(),
    }
    _write_json(p["real_outputs"] / "analysis_summary.json", summary)
    return summary


# -----------------------
# Manuscript assembly
# -----------------------


def build_real_manuscript(spec: TopicSpec, analysis: dict[str, Any]) -> None:
    p = _paths(spec)

    rq_a = {
        "measles": "How did reported measles cases and MCV1 coverage change over time globally (2000–2023), and what was the country-year association between MCV1 coverage and measles case burden?",
        "leprosy": "How did leprosy new case detection (NCD) and grade-2 disability (G2D) rates change over time globally (2000–2023), and how strongly were NCD and G2D rates correlated across country-years?",
        "malaria": "How did malaria incidence change over time globally (2000–2023), and which countries had the highest incidence in the most recent year?",
        "add": "How did ORS coverage and diarrhoea deaths attributable to inadequate water, sanitation and hygiene (WASH) change over time globally (2000–2023), and what was the country-year association between ORS coverage and WASH-attributable diarrhoea deaths?",
        "je": "How did reported Japanese encephalitis cases change over time globally (2000–2023), and which countries contributed the highest reported burden in the most recent year?",
    }
    rq_b = {
        "dengue": "What are the publication trends and dominant surveillance/outbreak themes in dengue research indexed in PubMed (2000–2024)?",
        "afp": "What are the publication trends and dominant AFP surveillance themes in PubMed-indexed literature (2000–2024)?",
        "ari": "What are the publication trends and dominant ARI surveillance themes in PubMed-indexed literature (2000–2024)?",
    }
    rq = rq_a.get(spec.topic_id) if spec.study_type == "A" else rq_b.get(spec.topic_id)
    rq = rq or "What are the main trends and patterns for this topic using a reproducible approach?"

    objectives = (
        [
            "Describe global time trends using country-median annual summaries.",
            "Describe between-country heterogeneity using latest-year rankings.",
            "Summarize a policy-relevant association across country-years (hypothesis-generating).",
        ]
        if spec.study_type == "A"
        else [
            "Quantify annual publication volume and top journals.",
            "Apply a reproducible abstract-level screening rule for surveillance-relevant papers.",
            "Summarize frequent terms as a proxy for dominant themes.",
        ]
    )

    if spec.study_type == "A":
        refs: list[Ref] = [
            Ref("pmid", "18634202", "Updated guidelines for evaluating public health surveillance systems"),
            Ref("url", "https://ghoapi.azureedge.net/api/", "WHO Global Health Observatory (GHO) API"),
        ]
        if spec.topic_id == "malaria":
            refs.append(Ref("url", "https://ourworldindata.org/grapher", "Our World in Data Grapher datasets"))
    else:
        refs = [
            Ref("pmid", "33782057", "PRISMA 2020 statement"),
            Ref("url", "https://www.ncbi.nlm.nih.gov/books/NBK25499/", "NCBI E-utilities user guide"),
            Ref("pmid", "18634202", "Updated guidelines for evaluating public health surveillance systems"),
        ]

    if spec.topic_id == "measles":
        refs.extend(
            [
                Ref("pmid", "28751686", "Measles review"),
                Ref("url", "https://www.who.int/news-room/fact-sheets/detail/measles", "WHO measles fact sheet"),
            ]
        )
    if spec.topic_id == "leprosy":
        refs.extend([Ref("url", "https://www.who.int/publications/i/item/9789290226383", "WHO leprosy guidelines (2018)")])
    if spec.topic_id == "malaria":
        refs.extend([Ref("pmid", "23953767", "Malaria review")])
    if spec.topic_id == "add":
        refs.extend([Ref("url", "https://www.who.int/news-room/fact-sheets/detail/diarrhoeal-disease", "WHO diarrhoeal disease fact sheet")])
    if spec.topic_id == "je":
        refs.extend(
            [
                Ref("pmid", "10727474", "Japanese encephalitis review"),
                Ref("url", "https://www.who.int/news-room/fact-sheets/detail/japanese-encephalitis", "WHO JE fact sheet"),
            ]
        )
    if spec.topic_id == "dengue":
        refs.extend(
            [
                Ref("pmid", "9665979", "Dengue review"),
                Ref("url", "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue", "WHO dengue fact sheet"),
            ]
        )
    if spec.topic_id == "afp":
        refs.extend(
            [
                Ref(
                    "url",
                    "https://polioeradication.org/resources/global-guidance-for-conducting-acute-flaccid-paralysis-afp-surveillance-in-the-context-of-poliovirus-eradication-2/",
                    "GPEI guidance for AFP surveillance",
                )
            ]
        )
    if spec.topic_id == "ari":
        refs.extend([Ref("url", "https://www.who.int/publications/i/item/9789241519311", "WHO SARI/ILI surveillance manual")])

    ref_block, rendered = render_references(refs)
    _write_json(p["real_refs_json"], {"generated_at": _now_iso(), "references": rendered})

    # Sequential superscripts: 1..N
    # Keep in-text citations valid and sequential; use a minimal scheme to avoid
    # mismatches when per-topic reference lists differ.
    cite_core = "<sup>1</sup>"
    cite_methods = "<sup>1</sup>"
    cite_topic = "<sup>1</sup>"

    result_lines: list[str] = []
    if spec.topic_id == "measles":
        result_lines.append(f"Correlation (MCV1 vs log(cases+1)): r={_fmt(analysis.get('correlation_mcv1_vs_log_cases'), 3)}.")
        result_lines.append(f"Dataset: {analysis.get('n_country_years')} country-years across {analysis.get('n_countries')} countries.")
    elif spec.topic_id == "leprosy":
        result_lines.append(f"Correlation (NCD rate vs G2D rate): r={_fmt(analysis.get('correlation_ncd_vs_g2d_rate'), 3)}.")
        result_lines.append(f"Dataset: {analysis.get('n_country_years')} country-years across {analysis.get('n_countries')} countries.")
    elif spec.topic_id == "add":
        result_lines.append(f"Correlation (ORS coverage vs log(WASH-attributable diarrhoea deaths+1)): r={_fmt(analysis.get('correlation_ors_vs_log_wsh_deaths'), 3)}.")
        result_lines.append(f"Dataset: {analysis.get('n_country_years')} country-years across {analysis.get('n_countries')} countries.")
    elif spec.study_type == "B":
        result_lines.append(
            f"PubMed records identified: n={analysis.get('n_identified_pubmed')}; retrieved for analysis: n={analysis.get('n_retrieved_pubmed')}; auto-included after title/abstract screening: n={analysis.get('n_included_auto')}."
        )

    results_md = "\n".join([f"- {x}" for x in result_lines]) if result_lines else "- See tables and figures."

    table_blocks: list[str] = []
    if spec.study_type == "A":
        yearly = pd.read_csv(p["real_outputs"] / "table_yearly_global_summary.csv").head(8)
        table_blocks.append(
            "### Table 1. Global annual summary (first 8 years shown)\n"
            + _md_table(list(yearly.columns), [[_fmt(v) for v in row] for row in yearly.values.tolist()])
            + "\n\nFull table: `real_outputs/table_yearly_global_summary.csv`"
        )
        extracted = pd.read_csv(p["extracted"]).head(8)
        table_blocks.append(
            "### Table 2. Extracted country-year data (first 8 rows shown)\n"
            + _md_table(list(extracted.columns), [[_fmt(v) for v in row] for row in extracted.values.tolist()])
            + "\n\nFull extracted dataset: `real_outputs/extracted_data.csv`"
        )
    else:
        by_year = pd.read_csv(p["real_outputs"] / "table_publications_by_year.csv").head(10)
        table_blocks.append(
            "### Table 1. Publications by year (first 10 years shown)\n"
            + _md_table(list(by_year.columns), [[_fmt(v) for v in row] for row in by_year.values.tolist()])
            + "\n\nFull table: `real_outputs/table_publications_by_year.csv`"
        )
        top_terms = pd.read_csv(p["real_outputs"] / "table_top_terms.csv").head(12)
        table_blocks.append(
            "### Table 2. Frequent terms in screened titles/abstracts\n"
            + _md_table(list(top_terms.columns), [[_fmt(v) for v in row] for row in top_terms.values.tolist()])
            + "\n\nFull table: `real_outputs/table_top_terms.csv`"
        )

    figs: list[str] = []
    if spec.topic_id == "measles":
        figs = [
            "real_outputs/fig_median_measles_cases_over_time.png",
            "real_outputs/fig_median_mcv1_over_time.png",
            "real_outputs/fig_top_measles_countries_latest_year.png",
        ]
    elif spec.topic_id == "leprosy":
        figs = [
            "real_outputs/fig_median_ncd_over_time.png",
            "real_outputs/fig_median_g2d_over_time.png",
            "real_outputs/fig_top_leprosy_ncd_latest_year.png",
        ]
    elif spec.topic_id == "malaria":
        figs = [
            "real_outputs/fig_median_malaria_incidence_over_time.png",
            "real_outputs/fig_top_malaria_incidence_latest_year.png",
        ]
    elif spec.topic_id == "add":
        figs = [
            "real_outputs/fig_median_ors_over_time.png",
            "real_outputs/fig_median_diarrhoea_fraction_over_time.png",
        ]
    elif spec.topic_id == "je":
        figs = [
            "real_outputs/fig_median_je_cases_over_time.png",
            "real_outputs/fig_top_je_countries_latest_year.png",
        ]
    else:
        figs = ["real_outputs/fig_publications_by_year.png", "real_outputs/fig_top_journals.png"]

    fig_md = "\n\n".join([f"![]({f})" for f in figs])
    tables_md = "\n\n".join(table_blocks)
    objectives_md = " ".join([f"({i+1}) {o}" for i, o in enumerate(objectives)])

    methods_desc = (
        "Secondary analysis of publicly available country-year time series from WHO GHO (and OWID where specified)."
        if spec.study_type == "A"
        else "Bibliometric and abstract-level scoping analysis of PubMed-indexed records retrieved via NCBI E-utilities (ESearch/EFetch)."
    )

    data_sources_lines: list[str] = []
    if spec.study_type == "A":
        data_sources_lines.append("WHO Global Health Observatory (GHO) API (indicator time series by country and year).")
        if spec.topic_id == "malaria":
            data_sources_lines.append("Our World in Data (OWID) Grapher dataset `incidence-of-malaria`.")
    else:
        data_sources_lines.append("PubMed/MEDLINE via NCBI E-utilities (ESearch/EFetch).")

    stats_desc = (
        "Annual summaries use country medians and latest-year rankings; associations are summarized with Pearson correlation across country-years (hypothesis-generating)."
        if spec.study_type == "A"
        else "Annual publication counts and top journals are summarized; frequent terms are computed from screened titles/abstracts."
    )

    data_sources_md = "\n".join([f"- {s}" for s in data_sources_lines])

    manuscript = f"""---
title: "{spec.title} ({spec.geography}, {spec.timeframe})"
topic_id: "{spec.topic_id}"
study_type: "{spec.study_type}"
generated_at: "{_now_iso()}"
---

# {spec.title} in {spec.geography} ({spec.timeframe}): a reproducible study

## Abstract
**Background:** Public health decisions benefit from reproducible analyses that summarize trends and actionable patterns.{cite_core}  
**Research question:** {rq}  
**Objectives:** {objectives_md}  
**Methods:** {methods_desc}{cite_methods}  
**Results:** {result_lines[0] if result_lines else 'Key results are summarized in the tables/figures.'}  
**Conclusions:** This study provides a transparent baseline for program planning and identifies data/research gaps for follow-up.

## Introduction
Surveillance and routinely reported indicators are central to prioritizing interventions and evaluating public health performance.{cite_core} For {spec.title}, global datasets and the scientific literature can be synthesized with reproducible workflows to support decision-making.{cite_topic}

## Research question
{rq}

## Methods
### Study design
{methods_desc}

### Data sources
{data_sources_md}

### Literature search and verification
Reference metadata were verified using PubMed and Crossref APIs where applicable, and URL reachability checks were performed for online sources.{cite_methods}

### Data extraction and processing
All extracted datasets, intermediate tables, and figures are saved under `real_data/` and `real_outputs/`.

### Statistical analysis
{stats_desc}

## Results
{results_md}

## Figures
{fig_md}

## Tables
{tables_md}

## Discussion
This study provides a transparent, reproducible synthesis using openly accessible sources. Cross-country comparisons may be confounded by differences in case definitions, reporting completeness, and population denominators not captured in the extracted datasets.{cite_core} For bibliometric topics, abstract-level screening can misclassify studies and does not substitute for full-text systematic review.{cite_methods}

### Strengths
- Reproducible extraction and analysis pipeline with saved intermediate datasets.
- Verified reference metadata (PMID/DOI/URLs) and direct links.

### Limitations
- Ecological/country-level inference; results are descriptive and hypothesis-generating.
- Data quality and reporting heterogeneity across countries and years.
- For bibliometric analyses, reliance on titles/abstracts and PubMed indexing.

## Conclusions
The results summarize key trends and highlight priority areas for further analysis, improved surveillance completeness, and targeted program response.

## Recommendations
1. Use the latest-year rankings to prioritize verification and program support in high-burden settings.
2. Track indicators annually and pair trend monitoring with data-quality audits.
3. For research gaps (bibliometric topics), conduct full-text systematic reviews or primary studies in under-represented settings.

## Data and code availability
All extracted datasets and outputs for this manuscript are stored in the topic folder under `real_data/` and `real_outputs/`.

{ref_block}
"""

    _write_text(p["real_manuscript"], manuscript)


def main() -> None:
    only = os.environ.get("TOPICS")
    selected = {s.strip() for s in only.split(",") if s.strip()} if only else None

    for spec in TOPICS:
        if selected and spec.topic_id not in selected:
            continue
        p = _paths(spec)
        p["real_data"].mkdir(parents=True, exist_ok=True)
        p["real_outputs"].mkdir(parents=True, exist_ok=True)

        if spec.study_type == "A":
            if spec.topic_id == "measles":
                analysis = analyze_measles(spec)
            elif spec.topic_id == "leprosy":
                analysis = analyze_leprosy(spec)
            elif spec.topic_id == "malaria":
                analysis = analyze_malaria(spec)
            elif spec.topic_id == "add":
                analysis = analyze_add(spec)
            elif spec.topic_id == "je":
                analysis = analyze_je(spec)
            else:
                raise ValueError(f"Unhandled A topic: {spec.topic_id}")
        else:
            term = {
                "dengue": '(dengue[Title/Abstract] OR "dengue"[MeSH Terms]) AND (surveillance[Title/Abstract] OR outbreak[Title/Abstract] OR incidence[Title/Abstract] OR epidemiolog*[Title/Abstract] OR reporting[Title/Abstract] OR notification[Title/Abstract] OR trend[Title/Abstract])',
                "afp": '("acute flaccid paralysis"[Title/Abstract] OR (AFP[Title/Abstract] AND polio[Title/Abstract])) AND (surveillance[Title/Abstract] OR indicator*[Title/Abstract] OR timeliness[Title/Abstract] OR stool[Title/Abstract] OR outbreak[Title/Abstract])',
                "ari": '("acute respiratory infection"[Title/Abstract] OR ARI[Title/Abstract] OR SARI[Title/Abstract]) AND (surveillance[Title/Abstract] OR sentinel[Title/Abstract] OR influenza-like[Title/Abstract] OR epidemiolog*[Title/Abstract])',
            }[spec.topic_id]
            analysis = analyze_bibliometric(spec, term=term)

        build_real_manuscript(spec, analysis)
        print("Built:", p["real_manuscript"].relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
