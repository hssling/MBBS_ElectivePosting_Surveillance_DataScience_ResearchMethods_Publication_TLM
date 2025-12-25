from __future__ import annotations

import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"

MANUSCRIPT_PATHS = [
    TOPIC_ROOT / "measles_fever_rash" / "manuscript.md",
    TOPIC_ROOT / "leprosy" / "manuscript.md",
    TOPIC_ROOT / "dengue" / "manuscript.md",
    TOPIC_ROOT / "afp_surveillance" / "manuscript.md",
    TOPIC_ROOT / "add_surveillance" / "manuscript.md",
    TOPIC_ROOT / "malaria" / "manuscript.md",
    TOPIC_ROOT / "je_surveillance" / "manuscript.md",
    TOPIC_ROOT / "ari_surveillance" / "manuscript.md",
]


def _extract_pubmed_query(text: str) -> str:
    m = re.search(r"Example query \\(PubMed\\): `([^`]+)`\\.", text)
    return m.group(1) if m else "(topic terms) AND (surveillance OR outbreak OR time series)"


def _replace_section(text: str) -> str:
    query = _extract_pubmed_query(text)
    new_block = (
        "## Literature search strategy and data extraction\n"
        "**Sources planned:** PubMed/MEDLINE (peer‑reviewed evidence), WHO technical resources (guidelines/fact sheets), and (topic‑specific) program resources (e.g., GPEI for polio/AFP). Crossref is used to resolve DOI metadata when needed.\n"
        "\n"
        "**Search approach:**\n"
        "- Database searches with Boolean queries, then snowballing from reference lists of key guidelines/reviews.\n"
        f"- Core PubMed query example: `{query}`.\n"
        "\n"
        "**Eligibility (adapt per topic):**\n"
        "- Include: surveillance manuals/guidelines, surveillance evaluations, outbreak reports, and high‑quality reviews relevant to time–place–person analysis.\n"
        "- Exclude: non-health settings, non-human studies, and articles without sufficient methods/outcomes for surveillance interpretation.\n"
        "\n"
        "**Screening and extraction plan:**\n"
        "- Title/abstract screening → full‑text screening.\n"
        "- Extract: setting, population, case definition, time period, core indicators (timeliness/completeness/positivity where applicable), and actionable recommendations.\n"
        "\n"
        "**APIs and verification executed in this project:**\n"
        "- PubMed E-utilities and Crossref APIs were used to extract/verify reference metadata (PMID/DOI, title, venue, year).\n"
        "- URL reachability was checked for key online guidance pages.\n"
        "- MCP resources: none were available in this environment at runtime.\n"
    )

    # Replace any existing literature search section (old name) with the new one.
    pattern = re.compile(r"\n## Literature search plan.*?\n(?=\n## References\n)", re.DOTALL)
    if not pattern.search(text):
        return text
    return pattern.sub("\n" + new_block + "\n", text)


def main() -> None:
    for path in MANUSCRIPT_PATHS:
        if not path.exists():
            raise FileNotFoundError(path)
        text = path.read_text(encoding="utf-8")
        updated = _replace_section(text)
        path.write_text(updated, encoding="utf-8")
    print("Updated literature search sections in manuscripts.")


if __name__ == "__main__":
    main()

