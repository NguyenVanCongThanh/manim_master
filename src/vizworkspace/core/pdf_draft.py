"""Lightweight PDF slide-to-storyboard draft converter using system `pdftotext`."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from .paths import ROOT

_EQUATION_RE = re.compile(r"(=|∑|∫|√|≤|≥|≈|→|⇒|λ|θ|σ|π|\\frac|\\sum|\\int|\^[0-9a-zA-Z({])")
_BULLET_RE = re.compile(r"^(?:[-*•◦▪‣]|\d+[.)])\s+")


def parse_slide_pages(raw_text: str) -> list[dict]:
    """Classify extracted page text (form-feed separated) into headings, bullets, equations."""
    pages = raw_text.split("\f")
    slides: list[dict] = []
    for idx, page in enumerate(pages, start=1):
        lines = [" ".join(line.split()) for line in page.splitlines()]
        lines = [line for line in lines if line]
        if not lines:
            continue
        heading = lines[0][:120]
        bullets: list[str] = []
        equations: list[str] = []
        for line in lines[1:]:
            if _EQUATION_RE.search(line) and len(line) <= 140:
                equations.append(line)
            else:
                cleaned = _BULLET_RE.sub("", line).strip()
                if cleaned:
                    bullets.append(cleaned)
        slides.append(
            {
                "page": idx,
                "heading": heading,
                "bullets": bullets,
                "equations": equations,
            }
        )
    return slides


def extract_pdf_slides(pdf_path: Path | str) -> list[dict]:
    """Extract slide-like structure from a local PDF via `pdftotext` (no shell execution)."""
    path = Path(pdf_path)
    if not path.is_file() or path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected an existing .pdf file: {path}")
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("`pdftotext` is required for PDF draft extraction but was not found")
    result = subprocess.run(
        [pdftotext, "-layout", str(path), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    return parse_slide_pages(result.stdout)


def format_storyboard_draft(slides: list[dict], *, title: str, source_name: str) -> str:
    """Format parsed PDF slide dicts into a clean `storyboard.md` draft."""
    lines = [
        f"# Storyboard Draft: {title}",
        "",
        (
            f"> Auto-extracted from `{source_name}`. Review accuracy, simplify text, "
            "and define continuous visual handoffs before editing `scene.py`."
        ),
        "",
    ]
    if not slides:
        lines.append("_No extractable text found in the PDF._")
        lines.append("")
        return "\n".join(lines)

    for slide in slides:
        lines.append(f"## Beat {slide['page']}: {slide['heading']}")
        lines.append("- **Trigger**: Transition smoothly from the previous anchor.")
        lines.append("- **Stable Anchor**: TBD")
        lines.append("- **Predicted Outcome**: TBD")
        if slide["equations"]:
            lines.append("- **Equation Hints**:")
            for eq in slide["equations"][:6]:
                lines.append(f"  - `{eq}`")
        if slide["bullets"]:
            lines.append("- **Content Points**:")
            for bullet in slide["bullets"][:8]:
                lines.append(f"  - {bullet}")
        lines.append("")
    return "\n".join(lines)


def draft_storyboard_from_pdf(
    pdf_path: Path | str,
    *,
    title: str | None = None,
    output_path: Path | str | None = None,
) -> tuple[str, Path]:
    """Extract a PDF into a draft `storyboard.md` file."""
    src = Path(pdf_path)
    slides = extract_pdf_slides(src)
    doc_title = title or src.stem.replace("-", " ").replace("_", " ").title()
    markdown = format_storyboard_draft(slides, title=doc_title, source_name=src.name)
    if output_path is None:
        dest = ROOT / "outputs" / "drafts" / f"{src.stem}.storyboard.md"
    else:
        raw = Path(output_path)
        dest = raw if raw.is_absolute() else (ROOT / raw)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.is_symlink():
        raise ValueError(f"Refusing to overwrite symlink: {dest}")
    dest.write_text(markdown, encoding="utf-8")
    return markdown, dest
