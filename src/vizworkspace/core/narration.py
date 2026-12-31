from __future__ import annotations

import tomllib
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from vizworkspace.core.paths import confined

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
        if "-->" in cue_id or "\n" in cue_id or "\r" in cue_id or not cue_id or cue_id in seen_ids:
            raise ValueError(f"Invalid or duplicate cue id: {cue_id!r}")
        seen_ids.add(cue_id)
        start = float(item["start"])
        end = float(item["end"])
        if not (isfinite(start) and isfinite(end) and 0.0 <= start < end <= max_duration):
            raise ValueError(
                f"Invalid cue interval {cue_id}: [{start}, {end}] for max duration {max_duration}"
            )
        if round(end * 1000) <= round(start * 1000):
            raise ValueError("Cue shorter than timestamp precision")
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


def validate_duration(spec, duration):
    if spec and spec.cues and spec.cues[-1].end > duration + 0.001:
        raise ValueError(
            f"Subtitle cue {spec.cues[-1].id} ends past video duration {duration:.3f}s"
        )
