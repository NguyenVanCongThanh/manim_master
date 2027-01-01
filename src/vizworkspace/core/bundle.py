"""Portable ZIP archive exporter for vizworkspace projects."""

from __future__ import annotations

import json
import zipfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from .manifest import digest, source_hash
from .paths import ROOT, confined

BUNDLE_FORMAT_VERSION = 1

_OPTIONAL_OUTPUT_FILES = (
    "manifest.json",
    "technical.json",
    "layout.json",
    "subtitles.srt",
    "subtitles.vtt",
)


def _iter_project_files(project_root: Path) -> list[Path]:
    files: list[Path] = []
    for item in sorted(project_root.rglob("*")):
        if not item.is_file() or item.is_symlink():
            continue
        if "__pycache__" in item.parts or item.suffix == ".pyc":
            continue
        files.append(confined(project_root, item))
    return files


def export_bundle(
    project,
    output_path: Path | str | None = None,
    *,
    include_outputs: bool = False,
) -> Path:
    """Package a project (source, metadata, docs, assets, optional QA files) into a ZIP."""
    if output_path is None:
        dest = ROOT / "outputs" / "bundles" / f"{project.path.name}.viz.zip"
    else:
        raw = Path(output_path)
        dest = raw if raw.is_absolute() else (ROOT / raw)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.is_symlink():
        raise ValueError(f"Refusing to overwrite symlink: {dest}")

    entries: list[tuple[str, Path]] = []
    for file in _iter_project_files(project.path):
        arcname = f"project/{file.relative_to(project.path).as_posix()}"
        entries.append((arcname, file))

    if include_outputs and project.output.is_dir():
        for profile_dir in sorted(project.output.iterdir()):
            if not profile_dir.is_dir() or profile_dir.name == "cache":
                continue
            for filename in _OPTIONAL_OUTPUT_FILES:
                candidate = profile_dir / filename
                if candidate.is_file() and not candidate.is_symlink():
                    safe_candidate = confined(project.output, candidate)
                    arcname = f"outputs/{profile_dir.name}/{filename}"
                    entries.append((arcname, safe_candidate))

    manifest = {
        "format": "vizworkspace-bundle",
        "format_version": BUNDLE_FORMAT_VERSION,
        "project": project.path.name,
        "scene": project.scene,
        "language": project.language,
        "manim": version("manim"),
        "created": datetime.now(UTC).isoformat(),
        "source_hash": source_hash(project),
        "files": {arcname: digest(path) for arcname, path in entries},
    }

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("bundle.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        for arcname, path in entries:
            zf.write(path, arcname=arcname)

    return dest
