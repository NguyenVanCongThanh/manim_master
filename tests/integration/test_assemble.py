import subprocess

from vizworkspace.core.manifest import digest, write
from vizworkspace.core.paths import ROOT
from vizworkspace.media.assemble import assemble_series
from vizworkspace.media.tools import tool


def _make_tiny_mp4(path, color, duration=1.0, audio=False):
    ffmpeg = tool("ffmpeg")
    cmd = [
        ffmpeg,
        "-y",
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c={color}:s=426x240:r=10:d={duration}",
    ]
    if audio:
        cmd.extend(["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={duration}"])
    cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p"])
    if audio:
        cmd.extend(["-c:a", "aac", "-shortest"])
    cmd.append(str(path))
    subprocess.run(cmd, check=True)


def test_assemble_series_with_shifted_subtitles(tmp_path, monkeypatch):
    # Create two isolated fake project folders inside tmp_path via monkeypatch on load() + ROOT.
    fake_root = tmp_path
    (fake_root / "projects/seg-a").mkdir(parents=True)
    (fake_root / "projects/seg-b").mkdir(parents=True)
    for name, dur, txt in [("seg-a", 1.0, "First clip."), ("seg-b", 1.5, "Second clip.")]:
        pdir = fake_root / "projects" / name
        (pdir / "project.toml").write_text(
            f'schema_version = 1\n[project]\nid = "{name}"\nengine = "manim"\n'
            '[output]\naspect_ratio = "16:9"\n'
            '[manim]\nentrypoint = "scene.py"\nscene = "Main"\n'
            "[qa]\nkeyframes = [0.5]\nduration = [0.5, 5.0]\n"
        )
        (pdir / "scene.py").write_text("class Main:\n    pass\n")
        (pdir / "narration.toml").write_text(
            f'[[cues]]\nid = "c1"\nstart = 0.0\nend = 0.8\ntext = "{txt}"\n'
        )
        out_dir = fake_root / "outputs/projects" / name / "smoke"
        out_dir.mkdir(parents=True)
        _make_tiny_mp4(out_dir / "video.mp4", "blue" if name == "seg-a" else "red", duration=dur)
        write(
            out_dir / "manifest.json",
            {"sha256": digest(out_dir / "video.mp4"), "source": f"src-{name}"},
        )

    series_toml = fake_root / "series.toml"
    series_toml.write_text(
        '[series]\nid = "demo-series"\ntitle = "Demo Series"\n'
        '[[segments]]\nproject = "projects/seg-a"\ntitle = "Part A"\n'
        '[[segments]]\nproject = "projects/seg-b"\ntitle = "Part B"\n'
    )

    from vizworkspace.core import manifest as man_mod
    from vizworkspace.core import paths as paths_mod
    from vizworkspace.core import project as proj_mod
    from vizworkspace.media import assemble as asm_mod

    monkeypatch.setattr(paths_mod, "ROOT", fake_root)
    monkeypatch.setattr(proj_mod, "ROOT", fake_root)
    monkeypatch.setattr(asm_mod, "ROOT", fake_root)
    monkeypatch.setattr(man_mod, "ROOT", fake_root)

    # First verify stale segment manifests are rejected by default
    import pytest

    with pytest.raises(ValueError, match="Stale segment"):
        assemble_series(series_toml, profile="smoke")

    # Refresh segment manifests with real source_hash and re-run cleanly
    for name in ("seg-a", "seg-b"):
        proj = proj_mod.load(f"projects/{name}")
        out_dir = fake_root / "outputs/projects" / name / "smoke"
        write(
            out_dir / "manifest.json",
            {"sha256": digest(out_dir / "video.mp4"), "source": man_mod.source_hash(proj)},
        )

    res = assemble_series(series_toml, profile="smoke")
    assert res["series"] == "demo-series"
    assert res["duration"] >= 2.4
    assert (fake_root / "outputs/series/demo-series/smoke/video.mp4").is_file()
    chapters = (fake_root / "outputs/series/demo-series/smoke/chapters.txt").read_text()
    assert "00:00 Part A" in chapters
    assert "00:01 Part B" in chapters
    srt = (fake_root / "outputs/series/demo-series/smoke/subtitles.srt").read_text()
    assert "First clip." in srt and "Second clip." in srt
    assert "00:00:01," in srt
    assert ROOT.exists()
