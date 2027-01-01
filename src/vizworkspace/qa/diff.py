"""Compare two render profiles (manifests, technical probes, motion intervals, narration)."""

from __future__ import annotations

import json
from pathlib import Path


def _read_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _diff_motion(motion_a: dict, motion_b: dict) -> dict:
    keys_a = set(motion_a)
    keys_b = set(motion_b)
    added = sorted(keys_b - keys_a)
    removed = sorted(keys_a - keys_b)
    shifted = []
    for key in sorted(keys_a & keys_b):
        sa, ea = motion_a[key]
        sb, eb = motion_b[key]
        if abs(sa - sb) > 1e-3 or abs(ea - eb) > 1e-3:
            shifted.append(
                {
                    "event": key,
                    "from": [sa, ea],
                    "to": [sb, eb],
                    "start_delta": round(sb - sa, 3),
                    "end_delta": round(eb - ea, 3),
                }
            )
    return {"added": added, "removed": removed, "shifted": shifted}


def diff_profile_dirs(dir_a: Path, dir_b: Path, *, label_a: str, label_b: str) -> dict:
    """Compute a structured diff between two rendered profile directories."""
    man_a = _read_json(dir_a / "manifest.json")
    man_b = _read_json(dir_b / "manifest.json")
    if man_a is None:
        raise ValueError(f"Missing manifest.json in {dir_a}")
    if man_b is None:
        raise ValueError(f"Missing manifest.json in {dir_b}")
    tech_a = _read_json(dir_a / "technical.json") or {}
    tech_b = _read_json(dir_b / "technical.json") or {}

    dur_a = tech_a.get("duration")
    dur_b = tech_b.get("duration")
    duration_delta = (
        round(dur_b - dur_a, 3)
        if isinstance(dur_a, (int, float)) and isinstance(dur_b, (int, float))
        else None
    )

    nar_a = tech_a.get("narration") or {}
    nar_b = tech_b.get("narration") or {}

    res_a = (
        f"{tech_a['width']}x{tech_a['height']}@{tech_a['fps']}"
        if {"width", "height", "fps"} <= tech_a.keys()
        else None
    )
    res_b = (
        f"{tech_b['width']}x{tech_b['height']}@{tech_b['fps']}"
        if {"width", "height", "fps"} <= tech_b.keys()
        else None
    )

    return {
        "from": label_a,
        "to": label_b,
        "source_changed": man_a.get("source") != man_b.get("source"),
        "video_changed": man_a.get("sha256") != man_b.get("sha256"),
        "revision_from": man_a.get("revision"),
        "revision_to": man_b.get("revision"),
        "source_from": man_a.get("source"),
        "source_to": man_b.get("source"),
        "duration_from": dur_a,
        "duration_to": dur_b,
        "duration_delta": duration_delta,
        "resolution_from": res_a,
        "resolution_to": res_b,
        "motion": _diff_motion(tech_a.get("motion") or {}, tech_b.get("motion") or {}),
        "narration": {
            "mode_from": nar_a.get("mode"),
            "mode_to": nar_b.get("mode"),
            "cues_from": nar_a.get("cues", 0),
            "cues_to": nar_b.get("cues", 0),
            "cues_delta": nar_b.get("cues", 0) - nar_a.get("cues", 0),
        },
        "technical_from": tech_a.get("technical"),
        "technical_to": tech_b.get("technical"),
    }


def diff_renders(project, profile_a: str = "preview", profile_b: str = "final") -> dict:
    """Compare two render profiles belonging to the same project."""
    return diff_profile_dirs(
        project.output / profile_a,
        project.output / profile_b,
        label_a=profile_a,
        label_b=profile_b,
    )


def diff_with_previous(project, profile: str = "preview") -> dict:
    """Compare the saved `.prev` metadata snapshot against the current render of `profile`."""
    current_dir = project.output / profile
    prev_dir = current_dir / ".prev"
    if not prev_dir.is_dir():
        raise ValueError(
            f"No previous snapshot found in {prev_dir}. Render '{profile}' again after an edit first."
        )
    return diff_profile_dirs(
        prev_dir,
        current_dir,
        label_a=f"{profile} (prev)",
        label_b=f"{profile} (current)",
    )


def format_diff_markdown(diff: dict) -> str:
    """Render a `diff_renders` dict as a concise Markdown summary suitable for `review.md`."""
    lines = [
        f"## Render Diff: `{diff['from']}` → `{diff['to']}`",
        "",
        f"- **Source changed**: {'Yes' if diff['source_changed'] else 'No'}",
        f"- **Video changed**: {'Yes' if diff['video_changed'] else 'No'}",
    ]
    if diff["duration_delta"] is not None:
        lines.append(
            f"- **Duration**: {diff['duration_from']:.3f}s → {diff['duration_to']:.3f}s "
            f"({diff['duration_delta']:+.3f}s)"
        )
    if diff["resolution_from"] or diff["resolution_to"]:
        lines.append(f"- **Format**: `{diff['resolution_from']}` → `{diff['resolution_to']}`")
    nar = diff["narration"]
    if nar["mode_from"] or nar["mode_to"]:
        lines.append(
            f"- **Narration**: `{nar['mode_from']}` ({nar['cues_from']} cues) → "
            f"`{nar['mode_to']}` ({nar['cues_to']} cues, {nar['cues_delta']:+d})"
        )
    motion = diff["motion"]
    if motion["added"] or motion["removed"] or motion["shifted"]:
        lines.append("")
        lines.append("### Motion Changes")
        for name in motion["added"]:
            lines.append(f"- Added `{name}`")
        for name in motion["removed"]:
            lines.append(f"- Removed `{name}`")
        for item in motion["shifted"]:
            lines.append(f"- Shifted `{item['event']}`: {item['from']} → {item['to']}")
    lines.append("")
    return "\n".join(lines)
