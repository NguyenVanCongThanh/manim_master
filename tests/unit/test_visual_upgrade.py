"""Unit tests for global 3B1B theme tokens, font registration, SFX synthesis, and 3D rigs."""

import subprocess
import wave

import pytest
from manim import tempconfig

from vizworkspace.choreography import (
    ELEVATED_HERO,
    FRONT,
    HERO_ISO,
    MeterBar,
    glow_stroke,
    hud_header,
    passing_pulse,
    subtle_floor_grid,
)
from vizworkspace.components.spatial import PrismBlock3D, UNet3D, volume_dims_from_shape
from vizworkspace.design.theme import (
    CLASSIC_3B1B,
    MIDNIGHT_THEME,
    TS,
    S,
    available_fonts,
    get_theme,
    register_bundled_fonts,
)
from vizworkspace.media.audio import has_audio_stream, mux_audio
from vizworkspace.media.sfx import CUE_NAMES, generate_cue
from vizworkspace.qa.narration import load_narration
from vizworkspace.qa.probe import tool


def test_theme_tokens_and_fonts():
    assert CLASSIC_3B1B.bg == "#000000"
    assert S.hairline < S.thin < S.normal < S.connector < S.emphasis < S.halo
    assert TS.micro < TS.label <= TS.caption <= TS.body < TS.section < TS.title
    assert get_theme("3b1b") == CLASSIC_3B1B
    assert get_theme("midnight") == MIDNIGHT_THEME
    with pytest.raises(ValueError, match="Unknown theme"):
        get_theme("nonexistent")

    register_bundled_fonts()
    fonts = available_fonts()
    assert "Latin Modern Roman" in fonts
    assert "Latin Modern Mono" in fonts


def test_sfx_synthesis_and_mixed_mux(tmp_path):
    for name in CUE_NAMES:
        dur = 0.5 if name == "ambient_pad" else None
        wav_path = generate_cue(name, out_dir=tmp_path, duration=dur)
        assert wav_path.is_file()
        with wave.open(str(wav_path), "rb") as wf:
            assert wf.getnchannels() == 1
            assert wf.getframerate() == 48_000
            assert wf.getnframes() > 0

    with pytest.raises(ValueError, match="Unknown SFX cue"):
        generate_cue("nope", out_dir=tmp_path)

    # Verify mux_audio preserves baked scene audio instead of dropping it.
    ffmpeg = tool("ffmpeg")
    baked = tmp_path / "baked.mp4"
    nar_wav = generate_cue("chime", out_dir=tmp_path, duration=0.8)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=#000000:s=426x240:r=10:d=1.5",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=220:duration=1.5",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            str(baked),
        ],
        check=True,
    )
    assert has_audio_stream(baked)
    nar_toml = tmp_path / "narration.toml"
    nar_toml.write_text(
        f'[[cues]]\nid="c1"\nstart=0.0\nend=1.0\ntext="Test"\naudio="{nar_wav.name}"\n'
    )
    spec = load_narration(nar_toml, tmp_path, max_duration=2.0)
    mixed = tmp_path / "mixed.mp4"
    res = mux_audio(baked, mixed, spec, 1.5)
    assert res["scene_audio_mixed"] is True
    assert res["mode"] == "muxed+scene-audio"
    assert has_audio_stream(mixed)


def test_3d_network_and_effects(tmp_path):
    assert FRONT.phi_deg == 0.0
    assert HERO_ISO.phi_deg > 0.0
    assert ELEVATED_HERO.eye_vector().shape == (3,)
    assert volume_dims_from_shape(32, 16, 64, 64)[0] < volume_dims_from_shape(256, 2, 8, 8)[0]

    with tempconfig({"media_dir": str(tmp_path)}):
        blk = PrismBlock3D(0.5, 1.2, 0.8, color=CLASSIC_3B1B.blue)
        assert blk.animate_focus(False) is not None

        net = UNet3D(
            stages=[(32, 16, 64, 64), (64, 8, 32, 32), (128, 4, 16, 16)],
            bottleneck=(256, 2, 8, 8),
        )
        assert len(net.down_paths) == 3
        assert len(net.up_paths) == 3
        assert len(net.skip_paths) == 3
        assert net.animate_focus(["enc_0", "bottleneck"]) is not None
        assert net.animate_restore_all() is not None

        hdr = hud_header("Test 3D", right_label="Shape")
        assert hdr.width > 0
        bar = MeterBar("Where", CLASSIC_3B1B.blue, 0.8)
        assert bar.animate_to(0.3) is not None
        grid = subtle_floor_grid(width=8.0, height=4.0)
        assert len(grid) > 0
        halo = glow_stroke(net.skip_paths[0], color=CLASSIC_3B1B.green)
        assert len(halo) == 3
        assert passing_pulse(net.skip_paths[0]) is not None
