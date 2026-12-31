"""Declarative narration cue sheets, SRT/VTT export, and ffmpeg audio muxing.

Works completely offline with zero external Python packages or API keys:
- Subtitles are always validated and rendered to SRT and WebVTT when `narration.toml` exists.
- Audio muxing activates automatically when a single `[audio] source` file or per-cue
  `audio` clips are provided.
"""

import subprocess
import tomllib
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from vizworkspace.core.paths import confined

from .probe import tool

MAX_READING_CPS = 22.0


@dataclass(frozen=True)
class Cue:
    id: str
    start: float
    end: float
    text: str
    audio: Path | None = None


@dataclass(frozen=True)
class NarrationSpec:
    cues: tuple[Cue, ...]
    audio_source: Path | None = None
    volume: float = 1.0
    warnings: tuple[str, ...] = ()

    @property
    def has_audio(self):
        return self.audio_source is not None or any(cue.audio is not None for cue in self.cues)


def _format_ts(seconds, *, sep):
    total_ms = max(0, round(seconds * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02}{sep}{ms:03}"


def load_narration(path, project_root, max_duration):
    """Parse and strictly validate a project's `narration.toml`."""
    data = tomllib.loads(Path(path).read_text())
    audio_cfg = data.get("audio", {})
    if not isinstance(audio_cfg, dict):
        raise TypeError("Expected [audio] table in narration.toml")
    volume = float(audio_cfg.get("volume", 1.0))
    if not (isfinite(volume) and 0.0 < volume <= 4.0):
        raise ValueError("audio.volume must be in (0, 4]")
    audio_source = None
    if raw_source := audio_cfg.get("source"):
        audio_source = confined(project_root, project_root / raw_source)
        if not audio_source.is_file():
            raise ValueError(f"Missing narration audio source: {raw_source}")

    raw_cues = data.get("cues", [])
    if not isinstance(raw_cues, list) or (not raw_cues and audio_source is None):
        raise ValueError("Expected non-empty [[cues]] or [audio].source in narration.toml")

    cues = []
    seen_ids = set()
    warnings = []
    prev_end = 0.0
    for idx, item in enumerate(raw_cues):
        if not isinstance(item, dict):
            raise TypeError(f"Cue #{idx} must be a table")
        cue_id = str(item.get("id", f"cue-{idx + 1:02}")).strip()
        if not cue_id or cue_id in seen_ids:
            raise ValueError(f"Invalid or duplicate cue id: {cue_id!r}")
        seen_ids.add(cue_id)
        start = float(item["start"])
        end = float(item["end"])
        if not (isfinite(start) and isfinite(end) and 0.0 <= start < end <= max_duration):
            raise ValueError(
                f"Invalid cue interval {cue_id}: [{start}, {end}] for max duration {max_duration}"
            )
        if start < prev_end - 1e-6:
            raise ValueError(f"Overlapping cue {cue_id}: starts at {start} before {prev_end}")
        prev_end = end
        text = " ".join(str(item.get("text", "")).split())
        if not text:
            raise ValueError(f"Empty subtitle text for cue {cue_id}")
        cps = len(text) / (end - start)
        if cps > MAX_READING_CPS:
            warnings.append(f"Fast reading speed ({cps:.1f} chars/s) in cue '{cue_id}'")
        cue_audio = None
        if raw_clip := item.get("audio"):
            if audio_source is not None:
                raise ValueError("Use either [audio].source or per-cue audio clips, not both")
            cue_audio = confined(project_root, project_root / raw_clip)
            if not cue_audio.is_file():
                raise ValueError(f"Missing cue audio clip: {raw_clip}")
        cues.append(Cue(cue_id, start, end, text, cue_audio))

    return NarrationSpec(tuple(cues), audio_source, volume, tuple(warnings))


def render_srt(spec):
    blocks = []
    for idx, cue in enumerate(spec.cues, start=1):
        start = _format_ts(cue.start, sep=",")
        end = _format_ts(cue.end, sep=",")
        blocks.append(f"{idx}\n{start} --> {end}\n{cue.text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def render_vtt(spec):
    blocks = ["WEBVTT"]
    for cue in spec.cues:
        start = _format_ts(cue.start, sep=".")
        end = _format_ts(cue.end, sep=".")
        blocks.append(f"{cue.id}\n{start} --> {end}\n{cue.text}")
    return "\n\n".join(blocks) + "\n"


def write_subtitles(spec, folder):
    """Write subtitles.srt and subtitles.vtt into `folder` and return their names."""
    folder = Path(folder)
    (folder / "subtitles.srt").write_text(render_srt(spec), encoding="utf-8")
    (folder / "subtitles.vtt").write_text(render_vtt(spec), encoding="utf-8")
    return {"srt": "subtitles.srt", "vtt": "subtitles.vtt"}


def mux_audio(video_in, video_out, spec, duration):
    """Mux a single track or timestamped per-cue audio clips into `video_out`."""
    if not spec.has_audio:
        raise ValueError("Narration spec has no audio tracks to mux")
    ffmpeg = tool("ffmpeg")
    if not ffmpeg:
        raise ValueError("ffmpeg is required for audio muxing")
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(video_in)]
    if spec.audio_source is not None:
        cmd.extend(
            [
                "-i",
                str(spec.audio_source),
                "-filter_complex",
                f"[1:a]volume={spec.volume},apad,atrim=0:{duration:.6f}[aout]",
                "-map",
                "0:v:0",
                "-map",
                "[aout]",
            ]
        )
    else:
        clips = [cue for cue in spec.cues if cue.audio is not None]
        for cue in clips:
            cmd.extend(["-i", str(cue.audio)])
        filters = []
        labels = []
        for idx, cue in enumerate(clips, start=1):
            delay_ms = max(0, round(cue.start * 1000))
            lbl = f"a{idx}"
            filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume={spec.volume}[{lbl}]")
            labels.append(f"[{lbl}]")
        if len(labels) == 1:
            filters.append(f"{labels[0]}apad,atrim=0:{duration:.6f}[aout]")
        else:
            joined = "".join(labels)
            filters.append(
                f"{joined}amix=inputs={len(labels)}:duration=longest:"
                f"dropout_transition=0:normalize=0,apad,atrim=0:{duration:.6f}[aout]"
            )
        cmd.extend(["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[aout]"])
    cmd.extend(
        [
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-t",
            f"{duration:.6f}",
            str(video_out),
        ]
    )
    subprocess.run(cmd, check=True)
    return {
        "mode": "muxed",
        "codec": "aac",
        "clips": 1 if spec.audio_source else sum(1 for c in spec.cues if c.audio),
    }
