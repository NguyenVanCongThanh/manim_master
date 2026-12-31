import fcntl
import math
import struct
import subprocess
import wave

import numpy as np
import pytest
from manim import OUT, Scene, tempconfig

from vizworkspace.components.cv import (
    convolve2d,
    correlate2d,
    sample_edge_image,
    sobel_kernels,
)
from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.math.tensor import TensorStack
from vizworkspace.components.operators import SlidingWindowSpec, output_shape, window_positions
from vizworkspace.components.spatial import (
    ColorbarScale,
    ImageCoords,
    ImageRaster,
    RasterStack,
    ZoomLocator,
)
from vizworkspace.design.colormaps import contrast_ratio, map_values
from vizworkspace.design.theme import label
from vizworkspace.qa.checkpoints import checkpoint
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


def test_image_coords_asymmetric():
    coords = ImageCoords(rows=4, cols=6, pitch=0.5, center=(1.0, -0.5, 0.0))
    assert coords.width == pytest.approx(3.0)
    assert coords.height == pytest.approx(2.0)
    tl = coords.pixel_center(0, 0)
    tr = coords.pixel_center(0, 5)
    bl = coords.pixel_center(3, 0)
    assert tl[0] < tr[0] and tl[1] > bl[1]
    assert coords.patch_size(3, 2) == pytest.approx((1.0, 1.5))
    with pytest.raises(IndexError):
        coords.pixel_center(4, 0)


def test_colormaps_and_contrast():
    data = np.array([[-4.0, 0.0], [2.0, 4.0]])
    gray = map_values(data, mode="gray")
    seq = map_values(data, mode="sequential")
    div = map_values(data, mode="diverging")
    for img in (gray, seq, div):
        assert img.shape == (2, 2, 3) and img.dtype == np.uint8
    assert contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21.0, abs=0.1)
    assert not np.array_equal(div[0, 0], div[1, 1])
    with pytest.raises(ValueError, match="NaN"):
        map_values(np.array([[np.nan, 0.0]]))


def test_sliding_window_and_cv_ops():
    # Asymmetric image & asymmetric kernel expose transpose or flip bugs.
    img = np.arange(1, 21, dtype=float).reshape(4, 5)
    kernel = np.array([[1, 2, 0], [-1, 0, 3]])
    assert output_shape((4, 5), (2, 3), stride=1, padding=0, dilation=1) == (3, 3)
    assert output_shape((4, 5), (2, 3), stride=2, padding=1, dilation=1) == (3, 3)
    spec = SlidingWindowSpec((4, 5), (2, 3), stride=1, padding=1, dilation=1)
    positions = list(window_positions(spec))
    assert len(positions) == spec.out_shape[0] * spec.out_shape[1]
    taps = spec.taps(0, 0)
    assert any(is_pad for _, _, is_pad in taps)

    corr = correlate2d(img, kernel)
    conv = convolve2d(img, kernel)
    assert corr.shape == conv.shape == (3, 3)
    assert not np.allclose(corr, conv)
    # Cross-correlation at (0, 0) vs independent loop:
    expected = sum(img[r, c] * kernel[r, c] for r in range(2) for c in range(3))
    assert corr[0, 0] == pytest.approx(expected)
    # Sobel Gx is antisymmetric under 180-degree rotation.
    sample = sample_edge_image(10)
    gx, _ = sobel_kernels()
    np.testing.assert_allclose(correlate2d(sample, gx), -convolve2d(sample, gx))


def test_spatial_and_grid_components(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        arr = sample_edge_image(10)
        raster = ImageRaster(arr, pitch=0.3, colormap="gray", vmin=0, vmax=9)
        patch = raster.extract_numeric_patch(4, 4, 3, 3, size=20, renderer="text")
        np.testing.assert_allclose(
            patch.cell(1, 1).get_center(), raster.pixel_center(5, 5), atol=1e-6
        )
        locator = ZoomLocator(raster, 4, 4, 3, 3, width=1.2)
        assert locator.move_focus(2, 2, 3, 3) is not None
        bar = ColorbarScale(-28, 28, mode="diverging", title="Gx")
        assert bar.width > 0

        padded = IndexedGrid(
            [[0, 1], [2, 3]],
            pitch=0.6,
            size=20,
            brackets=False,
            renderer="text",
            fills=[["#112233", "#445566"], ["#778899", "#AABBCC"]],
            padding_mask=[[True, False], [False, False]],
        )
        assert len(padded.ghost_borders) == 1

        stack = RasterStack(np.stack([arr, arr * 0.5]), pitch=0.25, spacing=0.6)
        assert stack.depth_order([0, 0, 5]) == [1, 0]
        assert stack.depth_order([0, 0, -5]) == [0, 1]

        tstack = TensorStack(np.arange(16).reshape(2, 2, 4), ["#ffffff", "#00ffff"])
        assert tstack.depth_order(OUT * 10) == [1, 0]


def test_shrink_warning_in_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setenv("VIZ_LAYOUT", str(tmp_path / "layout.json"))
    with tempconfig({"media_dir": str(tmp_path)}):
        scene = Scene()
        tiny = label("A very long label that definitely exceeds limit", 32, limit=2.0)
        assert hasattr(tiny, "_viz_shrunk")
        checkpoint(scene, "shrink", fixed={"tiny": tiny})
        assert scene.pose_records[0]["text_warnings"][0]["group"] == "tiny"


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
