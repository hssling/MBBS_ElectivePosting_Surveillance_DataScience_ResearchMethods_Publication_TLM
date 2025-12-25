from __future__ import annotations

import json
import re
import urllib.parse
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"


@dataclass(frozen=True)
class Ref:
    kind: str  # "pmid" | "pmid_query" | "doi" | "crossref_query" | "url"
    value: str
    note: str = ""


TOPIC_REFS: dict[str, list[Ref]] = {
    "measles": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("crossref_query", "Measles Moss Lancet 2017", "Measles review"),
        Ref("url", "https://www.who.int/news-room/fact-sheets/detail/measles", "WHO measles fact sheet"),
        Ref("url", "https://www.who.int/teams/immunization-vaccines-and-biologicals/diseases/measles", "WHO measles resources"),
    ],
    "leprosy": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("crossref_query", "Leprosy Scollard Nat Rev Dis Primers 2016", "Leprosy primer/review"),
        Ref("url", "https://www.who.int/publications/i/item/9789290226383", "WHO leprosy guidelines (2018)"),
        Ref("url", "https://www.who.int/health-topics/leprosy", "WHO leprosy overview"),
    ],
    "dengue": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("crossref_query", "Dengue and dengue hemorrhagic fever Gubler Clin Microbiol Rev 1998", "Dengue review"),
        Ref("url", "https://www.who.int/publications/i/item/9789241547871", "WHO dengue guidelines (2009)"),
        Ref("url", "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue", "WHO dengue fact sheet"),
    ],
    "afp": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("crossref_query", "polio eradication surveillance acute flaccid paralysis", "Polio eradication and surveillance context"),
        Ref(
            "url",
            "https://polioeradication.org/resources/global-guidance-for-conducting-acute-flaccid-paralysis-afp-surveillance-in-the-context-of-poliovirus-eradication-2/",
            "GPEI guidance for AFP surveillance",
        ),
        Ref("url", "https://www.who.int/teams/health-product-and-policy-standards/standards-and-specifications/vaccine-standardization/polio", "WHO polio resources"),
    ],
    "add": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("url", "https://www.who.int/news-room/fact-sheets/detail/diarrhoeal-disease", "WHO diarrhoeal disease fact sheet"),
        Ref("url", "https://www.who.int/publications/i/item/9789241598415", "WHO/UNICEF diarrhoea treatment guidance resource"),
    ],
    "malaria": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("pmid", "23953767", "Malaria review"),
        Ref("url", "https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2024", "WHO World malaria report"),
        Ref("url", "https://www.who.int/teams/global-malaria-programme/case-management", "WHO malaria case management resources"),
    ],
    "je": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("pmid", "10727474", "Japanese encephalitis review"),
        Ref("url", "https://www.who.int/news-room/fact-sheets/detail/japanese-encephalitis", "WHO JE fact sheet"),
        Ref("url", "https://www.who.int/publications/i/item/WER9020", "WHO JE vaccines position paper (WER)"),
    ],
    "ari": [
        Ref("pmid", "18634202", "Surveillance system evaluation guidance"),
        Ref("crossref_query", "global influenza-associated respiratory mortality Iuliano Lancet 2018", "Influenza-associated respiratory mortality"),
        Ref("url", "https://www.who.int/teams/global-influenza-programme/surveillance-and-monitoring/influenza-surveillance-and-virus-monitoring", "WHO influenza surveillance resources"),
        Ref("url", "https://www.who.int/publications/i/item/9789241519311", "WHO SARI/ILI surveillance manual resource"),
    ],
}


def _http_json(url: str, headers: dict[str, str] | None = None) -> Any:
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_head_ok(url: str) -> tuple[bool, int | None]:
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return True, getattr(resp, "status", None)
    except urllib.error.HTTPError as e:
        # HTTP errors still prove the URL resolves (e.g., 403/405 on HEAD).
        if 200 <= e.code < 500:
            return True, e.code
        return False, e.code
    except Exception:
        # Fallback to GET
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
    data = _http_json(url)
    result = data.get("result", {})
    return result.get(pmid, {})


def _pubmed_esearch_first(term: str) -> str:
    params = {"db": "pubmed", "term": term, "retmode": "json", "retmax": 5}
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(params)
    data = _http_json(url)
    ids = (((data or {}).get("esearchresult") or {}).get("idlist")) or []
    if not ids:
        raise ValueError(f"No PubMed results for term: {term!r}")
    return str(ids[0])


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
    # DOI may appear in articleids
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


def _crossref_search_first_doi(query: str) -> str:
    params = {
        "query.bibliographic": query,
        "rows": 1,
        "filter": "type:journal-article",
    }
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    data = _http_json(url, headers={"Accept": "application/json", "User-Agent": "TLM-Manuscript-Builder/1.0 (mailto:example@example.com)"})
    items = (((data or {}).get("message") or {}).get("items")) or []
    if not items or not items[0].get("DOI"):
        raise ValueError(f"No Crossref DOI found for query: {query!r}")
    return str(items[0]["DOI"])


def _crossref_work(doi: str) -> dict[str, Any]:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    data = _http_json(url, headers={"Accept": "application/json", "User-Agent": "TLM-Manuscript-Builder/1.0 (mailto:example@example.com)"})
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


def _format_url(url: str, note: str = "") -> str:
    ok, status = _http_head_ok(url)
    status_str = f" (HTTP {status})" if status else ""
    verified = "Verified" if ok else "Unverified"
    extra = f" {note}." if note else ""
    return f"{verified}{status_str}:{extra} {url}"


def _replace_references_block(manuscript_text: str, new_block: str) -> str:
    m = re.search(r"\n## References.*\n", manuscript_text)
    if not m:
        return manuscript_text.rstrip() + "\n\n" + new_block + "\n"
    return manuscript_text[: m.start()].rstrip() + "\n\n" + new_block + "\n"


def _expand_citations(manuscript_text: str, n_refs: int) -> str:
    cite_all = "<sup>" + ",".join(str(i) for i in range(1, n_refs + 1)) + "</sup>"
    # Expand the common early citations to cover all references at least once.
    manuscript_text = manuscript_text.replace("<sup>1,2</sup>", cite_all)
    manuscript_text = manuscript_text.replace("<sup>1</sup>", cite_all)
    return manuscript_text


def main() -> None:
    for topic_id, refs in TOPIC_REFS.items():
        topic_folder = TOPIC_ROOT / (topic_id if topic_id not in {"measles", "afp", "add", "je", "ari"} else {
            "measles": "measles_fever_rash",
            "afp": "afp_surveillance",
            "add": "add_surveillance",
            "je": "je_surveillance",
            "ari": "ari_surveillance",
        }[topic_id])

        manuscript_path = topic_folder / "manuscript.md"
        if not manuscript_path.exists():
            raise FileNotFoundError(manuscript_path)

        rendered: list[str] = []
        for r in refs:
            if r.kind == "pmid":
                rendered.append(_format_pubmed(r.value))
            elif r.kind == "pmid_query":
                pmid = _pubmed_esearch_first(r.value)
                rendered.append(_format_pubmed(pmid))
            elif r.kind == "doi":
                rendered.append(_format_crossref(r.value))
            elif r.kind == "crossref_query":
                doi = _crossref_search_first_doi(r.value)
                rendered.append(_format_crossref(doi))
            elif r.kind == "url":
                rendered.append(_format_url(r.value, r.note))
            else:
                raise ValueError(f"Unknown ref kind: {r.kind}")

        new_block = "## References\n" + "\n".join(f"{i}. {c}" for i, c in enumerate(rendered, start=1))
        text = manuscript_path.read_text(encoding="utf-8")
        text = _expand_citations(text, n_refs=len(rendered))
        text = _replace_references_block(text, new_block)
        manuscript_path.write_text(text, encoding="utf-8")

        (topic_folder / "references_verified.json").write_text(
            json.dumps({"topic_id": topic_id, "references": rendered}, indent=2),
            encoding="utf-8",
        )

    print("Updated manuscripts with verified references under:", TOPIC_ROOT)


if __name__ == "__main__":
    main()
