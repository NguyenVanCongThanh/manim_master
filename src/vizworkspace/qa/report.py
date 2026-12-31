import json

from vizworkspace.core.manifest import digest, source_hash, write

from .diagnostics import near_still_report
from .frames import extract, list_sheets
from .motion import player, sample_times
from .narration import load_narration, write_subtitles
from .probe import probe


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
    marks = set(p.times) | sample_times(p.events, data["duration"])
    data["motion"] = p.events
    data["frames"] = extract(video, marks, data["duration"], data["fps"])
    sheets = list_sheets(out)
    data["sheets"] = sheets
    has_subtitles = False
    if narration_spec is not None:
        if narration_spec.cues and narration_spec.cues[-1].end > data["duration"] + 0.1:
            raise ValueError(
                f"Subtitle cue '{narration_spec.cues[-1].id}' ends at "
                f"{narration_spec.cues[-1].end:.2f}s past video duration {data['duration']:.2f}s"
            )
        files = write_subtitles(narration_spec, out)
        has_subtitles = True
        data["narration"] = {
            "mode": "muxed" if narration_spec.has_audio else "subtitles-only",
            "cues": len(narration_spec.cues),
            "warnings": list(narration_spec.warnings),
            **files,
        }
    else:
        data["narration"] = {"mode": "none"}
    if motion_stats:
        data["motion_stats"] = near_still_report(video)
    player(out, p.events, sha, subtitles=has_subtitles, sheets=sheets)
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
