import json

from vizworkspace.core.locking import writer
from vizworkspace.core.manifest import digest, source_hash, write
from vizworkspace.core.narration import validate_duration

from .frames import extract, list_sheets
from .motion import player, sample_times
from .narration import load_narration, write_subtitles
from .probe import probe


@writer
def inspect(p, profile, *, motion_stats=False):
    out = p.output / profile
    video = out / "video.mp4"
    manifest = json.loads((out / "manifest.json").read_text())
    sha = digest(video)
    if sha != manifest["sha256"] or source_hash(p) != manifest["source"]:
        raise ValueError("Stale review: video or source changed. Render again.")
    narration_spec = load_narration(p.narration, p.path, p.duration[1]) if p.narration else None
    data = probe(
        video,
        profile,
        p.duration,
        require_audio=bool(narration_spec and narration_spec.has_audio),
    )
    validate_duration(narration_spec, data["duration"])
    marks = set(p.times) | sample_times(p.events, data["duration"])
    data["motion"] = p.events
    stats = {} if motion_stats else None
    data["frames"] = extract(video, marks, data["duration"], data["fps"], stats=stats)
    sheets = list_sheets(out)
    data["sheets"] = sheets
    has_subtitles = False
    if narration_spec is not None:
        has_subtitles = bool(narration_spec.cues)
        files = write_subtitles(narration_spec, out) if has_subtitles else {}
        data["narration"] = {
            "mode": "muxed" if narration_spec.has_audio else "subtitles-only",
            "cues": len(narration_spec.cues),
            "warnings": list(narration_spec.warnings),
            **files,
        }
    else:
        data["narration"] = {"mode": "none"}
    if motion_stats:
        data["motion_stats"] = stats
    player(
        out,
        p.events,
        sha,
        subtitles=has_subtitles,
        sheets=sheets,
        fps=data["fps"],
        language=p.language,
    )
    layout = out / "layout.json"
    data["layout"] = json.loads(layout.read_text()) if layout.exists() else None
    data.update(technical="Passed", sha256=sha)
    write(out / "technical.json", data)
    review = out / "review.md"
    if not review.exists() or sha not in review.read_text():
        review.write_text(
            f"# {p.path.name} · {profile}\n\nSHA-256 `{sha}`\n\nTechnical: Passed\n\nVisual: Unverified\n\nMotion: Unverified\n\nContent: Unverified\n"
        )
    return data
