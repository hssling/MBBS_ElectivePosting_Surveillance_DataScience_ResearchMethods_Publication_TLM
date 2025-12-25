from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import cairosvg
from docx import Document
from docx.shared import Inches


REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_ROOT = REPO_ROOT / "materials" / "topic_projects"
DOCX_OUT_DIR = TOPIC_ROOT / "docx_real"


@dataclass(frozen=True)
class Block:
    kind: str
    lines: list[str]


def _strip_front_matter(lines: list[str]) -> list[str]:
    if not lines or lines[0].strip() != "---":
        return lines
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[i + 1 :]
    return lines


def _iter_blocks(lines: list[str]) -> Iterable[Block]:
    buf: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip("\n")
        if not line.strip():
            if buf:
                yield Block("para", buf)
                buf = []
            i += 1
            continue

        if re.match(r"^#{1,6}\s+", line):
            if buf:
                yield Block("para", buf)
                buf = []
            yield Block("heading", [line])
            i += 1
            continue

        if re.match(r"^\s*!\[.*\]\(.+\)\s*$", line):
            if buf:
                yield Block("para", buf)
                buf = []
            yield Block("image", [line.strip()])
            i += 1
            continue

        if re.match(r"^\s*[-*]\s+", line) or re.match(r"^\s*\d+\.\s+", line):
            if buf:
                yield Block("para", buf)
                buf = []
            list_lines = [line]
            i += 1
            while i < len(lines):
                nxt = lines[i].rstrip("\n")
                if re.match(r"^\s*[-*]\s+", nxt) or re.match(r"^\s*\d+\.\s+", nxt):
                    list_lines.append(nxt)
                    i += 1
                    continue
                break
            yield Block("list", list_lines)
            continue

        # Markdown pipe tables
        if "|" in line and i + 1 < len(lines):
            nxt = lines[i + 1].rstrip("\n")
            if re.match(r"^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$", nxt):
                if buf:
                    yield Block("para", buf)
                    buf = []
                table_lines = [line, nxt]
                i += 2
                while i < len(lines):
                    row = lines[i].rstrip("\n")
                    if not row.strip() or "|" not in row:
                        break
                    table_lines.append(row)
                    i += 1
                yield Block("table", table_lines)
                continue

        buf.append(line)
        i += 1

    if buf:
        yield Block("para", buf)


def _extract_image_path(line: str) -> str:
    m = re.match(r"^\s*!\[.*\]\((.+)\)\s*$", line)
    return m.group(1).strip() if m else ""


def _convert_svg_to_png(md_path: Path, image_rel: str) -> str:
    if not image_rel.lower().endswith(".svg"):
        return image_rel
    svg_path = (md_path.parent / image_rel).resolve()
    if not svg_path.exists():
        return image_rel
    png_rel = re.sub(r"\.svg$", ".png", image_rel, flags=re.IGNORECASE)
    png_path = (md_path.parent / png_rel).resolve()
    if not png_path.exists() or png_path.stat().st_mtime < svg_path.stat().st_mtime:
        png_path.parent.mkdir(parents=True, exist_ok=True)
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=1400)
    return png_rel


def _add_runs_with_superscripts(paragraph, text: str) -> None:
    parts = re.split(r"(<sup>.*?</sup>)", text)
    for part in parts:
        if not part:
            continue
        m = re.fullmatch(r"<sup>(.*?)</sup>", part)
        if m:
            run = paragraph.add_run(m.group(1))
            run.font.superscript = True
        else:
            paragraph.add_run(part)


def _add_heading(doc: Document, line: str) -> None:
    m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
    if not m:
        p = doc.add_paragraph()
        _add_runs_with_superscripts(p, line)
        return
    level = min(len(m.group(1)), 4)
    doc.add_heading(m.group(2).strip(), level=level)


def _add_paragraph(doc: Document, lines: list[str]) -> None:
    text = " ".join(s.strip() for s in lines).strip()
    if not text:
        return
    p = doc.add_paragraph()
    _add_runs_with_superscripts(p, text)


def _add_list(doc: Document, lines: list[str]) -> None:
    for line in lines:
        bullet = re.match(r"^\s*[-*]\s+(.*)$", line)
        numbered = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if bullet:
            p = doc.add_paragraph(style="List Bullet")
            _add_runs_with_superscripts(p, bullet.group(1).strip())
        elif numbered:
            p = doc.add_paragraph(style="List Number")
            _add_runs_with_superscripts(p, numbered.group(1).strip())
        else:
            _add_paragraph(doc, [line])


def _split_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def _add_table(doc: Document, lines: list[str]) -> None:
    if len(lines) < 2:
        return
    header = _split_table_row(lines[0])
    body = [_split_table_row(l) for l in lines[2:] if l.strip()]
    ncols = len(header)
    if ncols <= 0:
        return
    table = doc.add_table(rows=1, cols=ncols)
    table.style = "Table Grid"
    for j, h in enumerate(header):
        table.rows[0].cells[j].text = h
    for row in body:
        row = (row + [""] * ncols)[:ncols]
        cells = table.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = v


def export_one(md_path: Path, out_path: Path) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    lines = _strip_front_matter(lines)

    doc = Document()
    doc.add_paragraph(f"Source: {md_path.relative_to(REPO_ROOT)}")

    for block in _iter_blocks(lines):
        if block.kind == "heading":
            _add_heading(doc, block.lines[0])
        elif block.kind == "para":
            _add_paragraph(doc, block.lines)
        elif block.kind == "list":
            _add_list(doc, block.lines)
        elif block.kind == "table":
            _add_table(doc, block.lines)
        elif block.kind == "image":
            img_rel = _extract_image_path(block.lines[0])
            img_rel = _convert_svg_to_png(md_path, img_rel)
            img_path = (md_path.parent / img_rel).resolve()
            if img_path.exists() and img_path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                try:
                    doc.add_picture(str(img_path), width=Inches(6.5))
                except Exception:
                    doc.add_paragraph(f"Figure: {img_rel}")
            else:
                doc.add_paragraph(f"Figure: {img_rel}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)


def main() -> None:
    manuscripts = sorted(TOPIC_ROOT.glob("*/real_manuscript.md"))
    if not manuscripts:
        raise SystemExit("No real manuscripts found under materials/topic_projects/*/real_manuscript.md")

    DOCX_OUT_DIR.mkdir(parents=True, exist_ok=True)
    for md in manuscripts:
        topic_folder = md.parent.name
        out = DOCX_OUT_DIR / f"{topic_folder}_real_manuscript.docx"
        export_one(md, out)
        print("Wrote", out.relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()

