from html import escape
from pathlib import Path


def _format_ts(seconds, *, sep):
    total_ms = max(0, round(seconds * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02}{sep}{ms:03}"


def render_srt(spec):
    blocks = []
    for idx, cue in enumerate(spec.cues, start=1):
        start = _format_ts(cue.start, sep=",")
        end = _format_ts(cue.end, sep=",")
        blocks.append(f"{idx}\n{start} --> {end}\n{escape(cue.text, quote=False)}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def render_vtt(spec):
    blocks = ["WEBVTT"]
    for cue in spec.cues:
        start = _format_ts(cue.start, sep=".")
        end = _format_ts(cue.end, sep=".")
        blocks.append(f"{cue.id}\n{start} --> {end}\n{escape(cue.text, quote=False)}")
    return "\n\n".join(blocks) + "\n"


def write_subtitles(spec, folder):
    """Write subtitles.srt and subtitles.vtt into `folder` and return their names."""
    folder = Path(folder)
    (folder / "subtitles.srt").write_text(render_srt(spec), encoding="utf-8")
    (folder / "subtitles.vtt").write_text(render_vtt(spec), encoding="utf-8")
    return {"srt": "subtitles.srt", "vtt": "subtitles.vtt"}
