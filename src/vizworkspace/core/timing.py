"""Deterministic timing helpers, beat resolution, and voiceover-duration sync."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite


def sample_times(events, duration):
    times = set()
    for name, bounds in events.items():
        start, end = bounds
        if not (isfinite(start) and isfinite(end) and 0 <= start < end < duration):
            raise ValueError(f"Invalid movement interval: {name}")
        times.update([start, (start + end) / 2, end])
    return times


@dataclass(frozen=True)
class Beat:
    """Single planned animation beat with optional voiceover duration and lock flag."""

    id: str
    duration: float
    audio_duration: float = 0.0
    locked: bool = False


@dataclass(frozen=True)
class ResolvedBeat:
    """Frame-quantized beat interval emitted by `resolve_beats`."""

    id: str
    start: float
    end: float
    duration: float
    expanded_for_audio: bool


@dataclass(frozen=True)
class TimingPlan:
    """Deterministic sequential timeline with an integrity hash."""

    beats: tuple[ResolvedBeat, ...]
    total_duration: float
    timing_hash: str


def _quantize(seconds: float, fps: int) -> float:
    frames = round(seconds * fps)
    return frames / fps


def _hash_beats(beats: Sequence[ResolvedBeat], fps: int) -> str:
    payload = [
        {
            "id": b.id,
            "start_frame": round(b.start * fps),
            "end_frame": round(b.end * fps),
            "duration_frame": round(b.duration * fps),
        }
        for b in beats
    ]
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def resolve_beats(beats: Sequence[Beat], *, fps: int = 60, gap: float = 0.0) -> TimingPlan:
    """Compute a deterministic, frame-quantized timeline respecting audio and locks."""
    if fps <= 0:
        raise ValueError("fps must be positive")
    if not isfinite(gap) or gap < 0:
        raise ValueError("gap must be a non-negative finite number")
    seen_ids: set[str] = set()
    resolved: list[ResolvedBeat] = []
    cursor_frames = 0
    gap_frames = round(gap * fps)
    for beat in beats:
        if not beat.id or beat.id in seen_ids:
            raise ValueError(f"Invalid or duplicate beat id: {beat.id!r}")
        seen_ids.add(beat.id)
        if not (isfinite(beat.duration) and beat.duration > 0):
            raise ValueError(f"Beat '{beat.id}' duration must be positive")
        if not (isfinite(beat.audio_duration) and beat.audio_duration >= 0):
            raise ValueError(f"Beat '{beat.id}' audio_duration must be non-negative")
        expanded = False
        target = beat.duration
        if beat.audio_duration > beat.duration + 1e-6:
            if beat.locked:
                raise ValueError(
                    f"Locked beat '{beat.id}' ({beat.duration:.3f}s) is shorter than "
                    f"audio ({beat.audio_duration:.3f}s)"
                )
            target = beat.audio_duration
            expanded = True
        dur_frames = max(1, round(target * fps))
        start_frames = cursor_frames
        end_frames = start_frames + dur_frames
        resolved.append(
            ResolvedBeat(
                id=beat.id,
                start=round(start_frames / fps, 6),
                end=round(end_frames / fps, 6),
                duration=round(dur_frames / fps, 6),
                expanded_for_audio=expanded,
            )
        )
        cursor_frames = end_frames + gap_frames
    total_frames = max(0, cursor_frames - (gap_frames if resolved else 0))
    beats_tuple = tuple(resolved)
    return TimingPlan(
        beats=beats_tuple,
        total_duration=round(total_frames / fps, 6),
        timing_hash=_hash_beats(beats_tuple, fps),
    )


def suggest_cue_durations(
    spec,
    audio_durations: dict[str, float] | None = None,
    *,
    max_cps: float = 18.0,
    fps: int = 60,
) -> dict:
    """Compute recommended cue durations from reading speed and optional audio lengths."""
    if not (isfinite(max_cps) and max_cps > 0):
        raise ValueError("max_cps must be positive")
    measured = audio_durations or {}
    suggestions = []
    overruns = []
    for cue in spec.cues:
        current = round(cue.end - cue.start, 6)
        reading = len(cue.text) / max_cps
        audio = float(measured.get(cue.id, 0.0))
        if not (isfinite(audio) and audio >= 0):
            raise ValueError(f"Invalid audio duration for cue '{cue.id}'")
        recommended = round(_quantize(max(current, reading, audio), fps), 6)
        needs_expand = recommended > current + (1.0 / fps)
        entry = {
            "id": cue.id,
            "current": current,
            "reading_min": round(reading, 3),
            "audio": round(audio, 3),
            "recommended": recommended,
            "needs_expand": needs_expand,
        }
        suggestions.append(entry)
        if audio > current + 0.001:
            overruns.append(cue.id)
    digest_payload = json.dumps(
        [{"id": s["id"], "recommended": s["recommended"]} for s in suggestions],
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return {
        "cues": suggestions,
        "overruns": overruns,
        "timing_hash": hashlib.sha256(digest_payload).hexdigest()[:16],
    }
