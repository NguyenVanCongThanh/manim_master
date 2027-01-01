"""Deterministic Markdown lesson-note generator (no external LLM required)."""

from __future__ import annotations

import tomllib
from pathlib import Path

from .narration import load_narration
from .paths import ROOT


def _format_timestamp(seconds: float) -> str:
    total_ms = round(seconds * 1000)
    minutes, rem_ms = divmod(total_ms, 60_000)
    secs = rem_ms / 1000.0
    return f"{minutes:02d}:{secs:05.2f}"


def _extract_markdown_sections(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


def generate_lesson_notes(
    project,
    output_path: Path | str | None = None,
) -> tuple[str, Path]:
    """Build structured Markdown lesson notes from project metadata, storyboard, and narration."""
    toml_data = tomllib.loads((project.path / "project.toml").read_text(encoding="utf-8"))
    proj_meta = toml_data.get("project", {})
    title = proj_meta.get("title") or project.path.name.replace("-", " ").title()
    audience = proj_meta.get("audience")
    goal = proj_meta.get("goal")

    lines: list[str] = [f"# Lesson Notes: {title}", ""]
    lines.extend(
        [
            "## Overview",
            f"- **Project**: `{project.path.name}`",
            f"- **Scene**: `{project.scene}`",
            f"- **Language**: `{project.language}`",
            f"- **Duration Bounds**: {project.duration[0]:.1f}s – {project.duration[1]:.1f}s",
        ]
    )
    if audience:
        lines.append(f"- **Audience**: {audience}")
    if goal:
        lines.append(f"- **Learning Goal**: {goal}")
    lines.append("")

    lines.append("## Timeline & Keyframes")
    lines.append("- **Inspection Keyframes (s)**: " + ", ".join(f"`{t:g}s`" for t in project.times))
    if project.events:
        lines.append("")
        lines.append("| Motion Event | Start (s) | End (s) | Duration (s) |")
        lines.append("|---|---:|---:|---:|")
        for name, (start, end) in sorted(project.events.items(), key=lambda kv: kv[1][0]):
            lines.append(f"| `{name}` | {start:.2f} | {end:.2f} | {end - start:.2f} |")
    lines.append("")

    storyboard = _extract_markdown_sections(project.path / "storyboard.md")
    if storyboard:
        lines.append("## Visual Storyboard")
        lines.append(storyboard)
        lines.append("")

    if project.narration is not None:
        spec = load_narration(project.narration, project.path, project.duration[1])
        if spec.cues:
            lines.append("## Narration Script")
            lines.append("| Cue | Time | Narration |")
            lines.append("|---|---|---|")
            for cue in spec.cues:
                window = f"{_format_timestamp(cue.start)}–{_format_timestamp(cue.end)}"
                escaped_text = cue.text.replace("|", r"\|")
                lines.append(f"| `{cue.id}` | {window} | {escaped_text} |")
            lines.append("")
            if spec.warnings:
                lines.append("### Pacing Warnings")
                for warning in spec.warnings:
                    lines.append(f"- {warning}")
                lines.append("")

    research = _extract_markdown_sections(project.path / "research.md")
    if research:
        lines.append("## Background & References")
        lines.append(research)
        lines.append("")

    lines.extend(
        [
            "## Study Checklist",
            "- Identify the primary visual object introduced in the opening keyframe.",
            "- Trace each motion event above and verify what quantity or invariant it illustrates.",
            "- Compare the spoken/subtitle script against the on-screen equations.",
            "",
        ]
    )

    markdown = "\n".join(lines)
    if output_path is None:
        dest = project.output / "lesson-notes.md"
    else:
        raw = Path(output_path)
        dest = raw if raw.is_absolute() else (ROOT / raw)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.is_symlink():
        raise ValueError(f"Refusing to overwrite symlink: {dest}")
    dest.write_text(markdown, encoding="utf-8")
    return markdown, dest
