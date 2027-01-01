"""Deterministic 3Blue1Brown-inspired procedural sound-design cues for Manim scenes.

Pure NumPy + stdlib `wave` synthesizer (no downloads, API keys, or copyright restrictions).
All generated WAV clips are 48 kHz, 16-bit mono PCM with smooth envelopes to prevent clicks,
and are cached deterministically under `outputs/.cache/sfx/`.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

from vizworkspace.core.paths import ROOT

SAMPLE_RATE = 48_000
DEFAULT_SFX_DIR = ROOT / "outputs" / ".cache" / "sfx"

CUE_NAMES = ("tick", "pop", "whoosh", "chime", "pulse", "resolve", "ambient_pad")


def _write_wav(path: Path, samples: np.ndarray, sample_rate: int = SAMPLE_RATE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak > 0.98:
        samples = samples * (0.98 / peak)
    pcm = np.clip(np.rint(samples * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return path


def _smooth_envelope(t: np.ndarray, duration: float, attack: float, release: float) -> np.ndarray:
    env = np.ones_like(t)
    if attack > 0:
        mask = t < attack
        env[mask] = 0.5 - 0.5 * np.cos(np.pi * t[mask] / attack)
    if release > 0:
        start = max(0.0, duration - release)
        mask = t > start
        env[mask] = 0.5 + 0.5 * np.cos(np.pi * np.clip((t[mask] - start) / release, 0.0, 1.0))
    return env


def _synth_cue(name: str, *, duration: float | None = None, seed: int = 0) -> np.ndarray:
    if name not in CUE_NAMES:
        raise ValueError(f"Unknown SFX cue {name!r}; expected one of {CUE_NAMES}")
    sr = SAMPLE_RATE
    rng = np.random.default_rng(seed)

    if name == "tick":
        dur = 0.09 if duration is None else float(duration)
        t = np.arange(round(sr * dur)) / sr
        env = _smooth_envelope(t, dur, 0.004, dur * 0.85) * np.exp(-36.0 * t)
        sig = 0.42 * np.sin(2 * np.pi * 1180 * t) + 0.16 * np.sin(2 * np.pi * 2360 * t)
        return sig * env

    if name == "pop":
        dur = 0.16 if duration is None else float(duration)
        t = np.arange(round(sr * dur)) / sr
        freq = 320.0 + 260.0 * np.exp(-22.0 * t)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        env = _smooth_envelope(t, dur, 0.008, dur * 0.8) * np.exp(-18.0 * t)
        return 0.45 * np.sin(phase) * env

    if name == "whoosh":
        dur = 1.2 if duration is None else float(duration)
        n = round(sr * dur)
        t = np.arange(n) / sr
        # Band-smoothed noise swept gently via raised cosine loudness envelope.
        raw = rng.normal(0.0, 1.0, size=n)
        window = max(7, int(sr * 0.0022))
        kernel = np.hanning(window)
        kernel /= kernel.sum()
        low = np.convolve(raw, kernel, mode="same")
        sweep = np.sin(np.pi * t / dur) ** 1.4
        tonal = 0.08 * np.sin(2 * np.pi * (140.0 + 120.0 * (t / dur)) * t)
        return (0.48 * low + tonal) * sweep

    if name == "pulse":
        dur = 0.48 if duration is None else float(duration)
        t = np.arange(round(sr * dur)) / sr
        env = _smooth_envelope(t, dur, 0.03, dur * 0.72)
        sig = (
            0.34 * np.sin(2 * np.pi * 220.0 * t)
            + 0.22 * np.sin(2 * np.pi * 330.0 * t)
            + 0.08 * np.sin(2 * np.pi * 440.0 * t)
        )
        return sig * env * np.exp(-3.2 * t)

    if name == "chime":
        dur = 1.35 if duration is None else float(duration)
        t = np.arange(round(sr * dur)) / sr
        env = _smooth_envelope(t, dur, 0.015, dur * 0.82) * np.exp(-2.8 * t)
        # Warm C5-G5-D6 fifth-based shimmer (3B1B-style calm harmonic cue).
        sig = (
            0.34 * np.sin(2 * np.pi * 523.25 * t)
            + 0.22 * np.sin(2 * np.pi * 783.99 * t)
            + 0.11 * np.sin(2 * np.pi * 1174.66 * t)
        )
        return sig * env

    if name == "resolve":
        dur = 2.6 if duration is None else float(duration)
        t = np.arange(round(sr * dur)) / sr
        env = _smooth_envelope(t, dur, 0.22, 1.35)
        # Soft Cadd9 chord (C3, G3, D4, E4, G4)
        freqs = (130.81, 196.00, 293.66, 329.63, 392.00)
        weights = (0.24, 0.19, 0.14, 0.12, 0.09)
        sig = np.zeros_like(t)
        for idx, (f, w) in enumerate(zip(freqs, weights, strict=True)):
            detune = 1.0 + 0.0012 * (idx - 2)
            sig += w * np.sin(2 * np.pi * f * detune * t)
        return sig * env

    # ambient_pad: ultra-minimal warm breathing drone for background beds.
    dur = 30.0 if duration is None else float(duration)
    t = np.arange(round(sr * dur)) / sr
    env = _smooth_envelope(t, dur, min(2.0, dur * 0.15), min(2.8, dur * 0.18))
    lfo = 0.72 + 0.28 * np.sin(2 * np.pi * 0.08 * t)
    lfo2 = 0.78 + 0.22 * np.sin(2 * np.pi * 0.05 * t + 1.1)
    pad = (
        0.26 * np.sin(2 * np.pi * 65.41 * t)  # C2
        + 0.20 * np.sin(2 * np.pi * 98.00 * t) * lfo  # G2
        + 0.16 * np.sin(2 * np.pi * 146.83 * t) * lfo2  # D3
        + 0.11 * np.sin(2 * np.pi * 164.81 * t) * lfo  # E3
    )
    return pad * env


def generate_cue(
    name: str,
    *,
    out_dir: Path | str = DEFAULT_SFX_DIR,
    duration: float | None = None,
    seed: int = 0,
) -> Path:
    """Synthesize (or reuse cached) deterministic WAV cue and return its path."""
    dur_tag = "def" if duration is None else f"{round(float(duration) * 1000)}ms"
    target = Path(out_dir) / f"{name}-{dur_tag}-s{seed}.wav"
    if not target.is_file():
        samples = _synth_cue(name, duration=duration, seed=seed)
        _write_wav(target, samples)
    return target


def cue(scene, name: str, *, gain: float = -14.0, time_offset: float = 0.0, duration=None) -> Path:
    """Attach a procedural sound cue at the current scene timeline position."""
    wav_path = generate_cue(name, duration=duration)
    scene.add_sound(str(wav_path), time_offset=time_offset, gain=gain)
    return wav_path


def ambient_bed(scene, duration: float, *, gain: float = -24.0, time_offset: float = 0.0) -> Path:
    """Lay a whisper-quiet minimal harmonic pad across `duration` seconds."""
    wav_path = generate_cue("ambient_pad", duration=duration)
    scene.add_sound(str(wav_path), time_offset=time_offset, gain=gain)
    return wav_path
