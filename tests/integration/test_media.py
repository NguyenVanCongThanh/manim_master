import fcntl
import math
import struct
import subprocess
import wave

import pytest

from vizworkspace.qa.diagnostics import near_still_report
from vizworkspace.qa.frames import MAX_SHEET_TILES, extract, list_sheets
from vizworkspace.qa.narration import (
    load_narration,
    mux_audio,
    render_srt,
    render_vtt,
    write_subtitles,
)
from vizworkspace.qa.probe import probe


def _write_sine_wav(path, duration=1.0, freq=440.0, rate=16000):
    samples = int(duration * rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        frames = [
            struct.pack("<h", int(8000 * math.sin(2.0 * math.pi * freq * i / rate)))
            for i in range(samples)
        ]
        wf.writeframes(b"".join(frames))


def test_narration_validation_and_muxing(tmp_path):
    clip1 = tmp_path / "c1.wav"
    clip2 = tmp_path / "c2.wav"
    _write_sine_wav(clip1, duration=0.4, freq=440)
    _write_sine_wav(clip2, duration=0.4, freq=660)
    toml_path = tmp_path / "narration.toml"
    toml_path.write_text(
        """
[[cues]]
id = "intro"
start = 0.0
end = 1.0
text = "Watch this edge."
audio = "c1.wav"

[[cues]]
id = "next"
start = 1.1
end = 2.0
text = "This text is intentionally quite fast for reading speed check."
audio = "c2.wav"
"""
    )
    spec = load_narration(toml_path, tmp_path, max_duration=3.0)
    assert spec.has_audio
    assert spec.warnings  # fast reading speed flagged
    assert "00:00:00,000 --> 00:00:01,000" in render_srt(spec)
    assert render_vtt(spec).startswith("WEBVTT")
    write_subtitles(spec, tmp_path)
    assert (tmp_path / "subtitles.srt").is_file()
    assert (tmp_path / "subtitles.vtt").is_file()

    # Overlap must fail loudly.
    bad = tmp_path / "bad.toml"
    bad.write_text(
        '[[cues]]\nid="a"\nstart=0\nend=2\ntext="A"\n[[cues]]\nid="b"\nstart=1.5\nend=2.5\ntext="B"\n'
    )
    with pytest.raises(ValueError, match="Overlapping"):
        load_narration(bad, tmp_path, max_duration=3.0)

    # Create a tiny synthetic 2-second smoke-size silent MP4 and test real ffmpeg mux + probe.
    silent = tmp_path / "silent.mp4"
    muxed = tmp_path / "muxed.mp4"
    from vizworkspace.qa.probe import tool

    ffmpeg = tool("ffmpeg")
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=#0b1020:s=426x240:r=10:d=2.0",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(silent),
        ],
        check=True,
    )
    mux_audio(silent, muxed, spec, 2.0)
    info = probe(muxed, "smoke", [1.5, 2.5], full=True, require_audio=True)
    assert info["audio"]["codec"] == "aac"
    # Verify pagination and near-still diagnostic on the real synthetic clip.
    marks = [i * (1.8 / (MAX_SHEET_TILES + 3)) for i in range(MAX_SHEET_TILES + 4)]
    extract(muxed, marks, info["duration"], info["fps"])
    sheets = list_sheets(tmp_path)
    assert len(sheets) == 2 and sheets[0] == "contact-sheet-01.png"
    assert not (tmp_path / "contact-sheet.png").exists()
    diag = near_still_report(muxed)
    assert diag["frames_decoded"] > 0 and diag["intervals"]


def test_runner_lock_blocks_concurrent_render(demo):
    from vizworkspace.engines.manim.runner import render

    lock = demo.output / "logs" / "smoke.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open("w") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ValueError, match="already active"):
            render(demo, "smoke")


@pytest.mark.parametrize("mode", ["track", "clip"])
def test_audio_overrun(tmp_path, mode):
    from vizworkspace.media.audio import validate_audio

    _write_sine_wav(tmp_path / "long.wav", duration=2)
    path = tmp_path / "narration.toml"
    path.write_text(
        '[audio]\nsource="long.wav"'
        if mode == "track"
        else '[[cues]]\nstart=0\nend=1\ntext="A"\naudio="long.wav"'
    )
    spec = load_narration(path, tmp_path, 3)
    with pytest.raises(ValueError, match="exceeds"):
        validate_audio(spec, 1 if mode == "track" else 3)


def test_conflicting_writers(demo):
    from argparse import Namespace

    from vizworkspace.cli import run
    from vizworkspace.core.locking import writing
    from vizworkspace.qa.report import inspect

    (demo.output / "cache").mkdir(parents=True)
    with writing(demo, "preview"):
        with pytest.raises(ValueError, match="active"):
            inspect(demo, "preview")
        with pytest.raises(ValueError, match="active"):
            run(Namespace(command="clean", name=demo.path))
        with writing(demo, "final"):
            pass
    with writing(demo), pytest.raises(ValueError, match="active"), writing(demo, "final"):
        pass


@pytest.mark.parametrize("failure", ["late", "mux", "subtitle"])
def test_preserves_last_movie(demo, monkeypatch, failure):
    from vizworkspace.core.project import load
    from vizworkspace.engines.manim import runner

    movie = demo.output / "smoke" / "video.mp4"
    movie.parent.mkdir(parents=True)
    movie.write_bytes(b"previous")
    _write_sine_wav(demo.path / "a.wav")
    audio = 'audio="a.wav"' if failure == "mux" else ""
    end = 4.9 if failure == "late" else 2
    (demo.path / "narration.toml").write_text(f'[[cues]]\nstart=0\nend={end}\ntext="test"\n{audio}')

    def fail(*args):
        raise ValueError("forced failure")

    monkeypatch.setattr(runner, "mux_audio", fail)
    monkeypatch.setattr(runner, "write_subtitles", fail)
    monkeypatch.setattr(runner, "probe", lambda *args, **kw: {"duration": 4})
    monkeypatch.setattr(
        runner.subprocess, "run", lambda *args, **kw: subprocess.CompletedProcess([], 0)
    )
    with pytest.raises(ValueError, match="past video" if failure == "late" else "forced"):
        runner.render(load(demo.path), "smoke")
    assert movie.read_bytes() == b"previous"


def test_audio_only_and_subtitle_only(demo):
    from vizworkspace.core.project import load
    from vizworkspace.engines.manim.runner import render
    from vizworkspace.qa.report import inspect

    _write_sine_wav(demo.path / "voice.wav")
    for config, has_audio in [
        ('[audio]\nsource="voice.wav"', True),
        ('[[cues]]\nstart=0\nend=1\ntext="a < b"', False),
    ]:
        (demo.path / "narration.toml").write_text(config)
        p = load(demo.path)
        out = render(p, "smoke").parent
        report = inspect(p, "smoke", motion_stats=True)
        assert ("audio" in report) == has_audio
        assert report["motion_stats"]["frames_decoded"] > 0
        assert (out / "subtitles.vtt").exists() != has_audio
        assert not (out / "review.html").exists()
        assert not (out / "review.md").exists()
        assert report["language"] == "en"
