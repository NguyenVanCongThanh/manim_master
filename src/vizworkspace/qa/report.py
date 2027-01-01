import json

from vizworkspace.core.locking import writer
from vizworkspace.core.manifest import digest, source_hash, write
from vizworkspace.core.narration import validate_duration

from .frames import extract, list_sheets
from .motion import sample_times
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
        full=profile == "final",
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
    has_audio_track = "audio" in data
    if narration_spec is not None:
        has_subtitles = bool(narration_spec.cues)
        if has_subtitles:
            srt_file = out / "subtitles.srt"
            vtt_file = out / "subtitles.vtt"
            if srt_file.is_file() and vtt_file.is_file():
                files = {"srt": srt_file.name, "vtt": vtt_file.name}
            else:
                files = write_subtitles(narration_spec, out)
        else:
            files = {}
        if narration_spec.has_audio:
            mode = "muxed"
        elif has_audio_track:
            mode = "subtitles+scene-audio" if has_subtitles else "scene-audio"
        else:
            mode = "subtitles-only"
        data["narration"] = {
            "mode": mode,
            "cues": len(narration_spec.cues),
            "warnings": list(narration_spec.warnings),
            **files,
        }
    else:
        data["narration"] = {"mode": "scene-audio" if has_audio_track else "none"}
    if motion_stats:
        data["motion_stats"] = stats
    layout = out / "layout.json"
    data["layout"] = json.loads(layout.read_text()) if layout.exists() else None
    data.update(technical="Passed", sha256=sha, language=p.language)
    write(out / "technical.json", data)
    return data
