"""Unit tests for LaTeX validation, deterministic timing, presets, bundle, notes, diff, and PDF draft."""

from __future__ import annotations

import json
import zipfile
from argparse import Namespace

import pytest
from manim import MathTex, Square, Text, VGroup, tempconfig

from vizworkspace.choreography import (
    elastic_scale,
    fade_slide_in,
    focus_pulse,
    pop_in,
    typewriter_reveal,
)
from vizworkspace.cli import run
from vizworkspace.core.bundle import export_bundle
from vizworkspace.core.lesson_notes import generate_lesson_notes
from vizworkspace.core.manifest import source_hash
from vizworkspace.core.narration import Cue, NarrationSpec
from vizworkspace.core.pdf_draft import format_storyboard_draft, parse_slide_pages
from vizworkspace.core.timing import Beat, resolve_beats, suggest_cue_durations
from vizworkspace.design import timing as design_timing
from vizworkspace.qa.diff import diff_profile_dirs, diff_with_previous, format_diff_markdown
from vizworkspace.qa.latex import check_project_latex, sanitize_latex, validate_latex


def test_latex_sanitize_and_validate():
    assert sanitize_latex(r"$$ \dfrac{1}{2} \ldots $$") == r"\frac{1}{2} \cdots"
    assert sanitize_latex(r"\[ x^2 + y^2 \]") == "x^2 + y^2"
    assert sanitize_latex("x + y \\") == "x + y"
    assert validate_latex(r"\frac{a}{b} + c") == []
    assert validate_latex(r"\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix}") == []
    assert validate_latex("")
    assert any("braces" in m for m in validate_latex(r"\frac{1}{2"))
    assert any("parentheses" in m for m in validate_latex(r"(a + b"))
    assert any("brackets" in m for m in validate_latex(r"[a, b"))
    assert any("Disallowed" in m for m in validate_latex(r"\input{secret.tex}"))
    assert any("Disallowed" in m for m in validate_latex(r"\write18{ls}"))
    assert any("'$'" in m for m in validate_latex(r"$x$"))
    assert validate_latex(r"Energy is $E = mc^2$", allow_dollar=True) == []
    assert any("backslash" in m for m in validate_latex("x + \\"))


def test_check_project_latex(tmp_path):
    good = tmp_path / "good.py"
    good.write_text('from manim import MathTex\na = MathTex(r"\\frac{1}{2}")\n')
    assert check_project_latex(tmp_path) == []

    bad = tmp_path / "bad.py"
    bad.write_text(
        'from manim import MathTex\nb = MathTex(r"\\frac{1}{2")\nc = MathTex(r"\\input{foo}")\n'
    )
    issues = check_project_latex(tmp_path)
    assert len(issues) == 2
    assert {item["file"] for item in issues} == {"bad.py"}


def test_resolve_beats_and_sync():
    beats = [
        Beat("intro", duration=2.0),
        Beat("explain", duration=1.5, audio_duration=2.5),
        Beat("outro", duration=1.0, audio_duration=0.8, locked=True),
    ]
    plan = resolve_beats(beats, fps=60, gap=0.5)
    assert plan.beats[0].start == pytest.approx(0.0)
    assert plan.beats[0].duration == pytest.approx(2.0)
    assert plan.beats[1].expanded_for_audio is True
    assert plan.beats[1].duration == pytest.approx(2.5)
    assert plan.beats[1].start == pytest.approx(2.5)
    assert plan.beats[2].duration == pytest.approx(1.0)
    assert plan.total_duration == pytest.approx(6.5)

    # Identical inputs produce identical deterministic hash
    assert resolve_beats(beats, fps=60, gap=0.5).timing_hash == plan.timing_hash

    with pytest.raises(ValueError, match="Locked beat"):
        resolve_beats([Beat("clip", duration=1.0, audio_duration=2.0, locked=True)])
    with pytest.raises(ValueError, match="duplicate"):
        resolve_beats([Beat("a", 1.0), Beat("a", 2.0)])


def test_suggest_cue_durations():
    spec = NarrationSpec(
        cues=(
            Cue("c1", 0.0, 1.0, "This is a fairly long narration line to read aloud."),
            Cue("c2", 1.0, 3.0, "Short."),
        )
    )
    res = suggest_cue_durations(spec, audio_durations={"c2": 2.5}, max_cps=18.0, fps=60)
    assert res["overruns"] == ["c2"]
    assert res["cues"][0]["needs_expand"] is True
    assert res["cues"][1]["recommended"] == pytest.approx(2.5)
    assert len(res["timing_hash"]) == 16


def test_motion_presets(tmp_path):
    assert design_timing.MICRO < design_timing.FAST < design_timing.REVEAL < design_timing.SLOW
    with tempconfig({"media_dir": str(tmp_path)}):
        sq = Square()
        txt = Text("Hello")
        grp = VGroup(Square(), Square())
        mtex = MathTex("x + 1")

        a1 = fade_slide_in(sq)
        a2 = pop_in(sq)
        a3 = elastic_scale(sq)
        a4 = typewriter_reveal(txt)
        a5 = typewriter_reveal(grp)
        a6 = typewriter_reveal(mtex)
        a7 = focus_pulse(sq)

        for anim in (a1, a2, a3, a4, a5, a6, a7):
            assert anim.run_time > 0


def test_bundle_export_and_notes(demo, tmp_path):
    (demo.path / "narration.toml").write_text(
        '[[cues]]\nid = "open"\nstart = 0.0\nend = 2.0\ntext = "Welcome to the demo."\n'
    )
    from vizworkspace.core.project import load

    proj = load(demo.path)
    out_dir = proj.output / "preview"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest.json").write_text('{"project": "demo"}')

    bundle_path = export_bundle(proj, tmp_path / "demo.viz.zip", include_outputs=True)
    assert bundle_path.is_file()
    with zipfile.ZipFile(bundle_path) as zf:
        names = set(zf.namelist())
        assert "bundle.json" in names
        assert "project/project.toml" in names
        assert "project/scene.py" in names
        assert "outputs/preview/manifest.json" in names
        meta = json.loads(zf.read("bundle.json"))
        assert meta["project"] == proj.path.name
        assert meta["files"]["project/project.toml"]

    md, notes_path = generate_lesson_notes(proj, tmp_path / "notes.md")
    assert notes_path.is_file()
    assert "# Lesson Notes:" in md
    assert "Welcome to the demo." in md
    assert "## Study Checklist" in md


def test_diff_profile_dirs(tmp_path):
    dir_a = tmp_path / "preview"
    dir_b = tmp_path / "final"
    dir_a.mkdir()
    dir_b.mkdir()
    (dir_a / "manifest.json").write_text(
        json.dumps({"source": "s1", "sha256": "h1", "revision": "r1"})
    )
    (dir_b / "manifest.json").write_text(
        json.dumps({"source": "s2", "sha256": "h2", "revision": "r2"})
    )
    (dir_a / "technical.json").write_text(
        json.dumps(
            {
                "width": 854,
                "height": 480,
                "fps": 15,
                "duration": 4.0,
                "motion": {"slide": [1.0, 2.0], "old": [0.5, 1.0]},
                "narration": {"mode": "subtitles-only", "cues": 2},
                "technical": "Passed",
            }
        )
    )
    (dir_b / "technical.json").write_text(
        json.dumps(
            {
                "width": 1920,
                "height": 1080,
                "fps": 60,
                "duration": 5.5,
                "motion": {"slide": [1.0, 2.5], "new": [3.0, 4.0]},
                "narration": {"mode": "muxed", "cues": 3},
                "technical": "Passed",
            }
        )
    )
    diff = diff_profile_dirs(dir_a, dir_b, label_a="preview", label_b="final")
    assert diff["source_changed"] is True
    assert diff["duration_delta"] == pytest.approx(1.5)
    assert diff["motion"]["added"] == ["new"]
    assert diff["motion"]["removed"] == ["old"]
    assert diff["motion"]["shifted"][0]["event"] == "slide"
    assert diff["narration"]["cues_delta"] == 1
    md = format_diff_markdown(diff)
    assert "## Render Diff:" in md
    assert "Added `new`" in md


def test_pdf_slide_parser_and_cli_check(demo):
    raw = (
        "Gradient Descent\n"
        "- Move opposite the gradient\n"
        "x_{t+1} = x_t - lr * grad\n"
        "\f"
        "Convergence\n"
        "1. Convex losses reach global minimum\n"
    )
    slides = parse_slide_pages(raw)
    assert len(slides) == 2
    assert slides[0]["heading"] == "Gradient Descent"
    assert "x_{t+1} = x_t - lr * grad" in slides[0]["equations"]
    assert slides[0]["bullets"] == ["Move opposite the gradient"]
    md = format_storyboard_draft(slides, title="Opt", source_name="opt.pdf")
    assert "## Beat 1: Gradient Descent" in md
    assert "## Beat 2: Convergence" in md

    res = run(Namespace(command="check", name=demo.path))
    assert res["valid"] is True
    assert res["latex_valid"] is True


def test_source_hash_scopes_shared_assets(demo, tmp_path, monkeypatch):
    from vizworkspace.core import manifest as man_mod

    fake_assets = tmp_path / "assets"
    fake_assets.mkdir()
    asset_file = fake_assets / "sample.npz"
    asset_file.write_bytes(b"v1")

    orig_root = man_mod.ROOT
    monkeypatch.setattr(man_mod, "ROOT", tmp_path)
    # Without asset markers, changing shared assets must not affect source_hash
    h1 = source_hash(demo)
    asset_file.write_bytes(b"v2")
    h2 = source_hash(demo)
    assert h1 == h2

    # Once the project references load_ct_sample, changing shared assets changes source_hash
    demo.entry.write_text(demo.entry.read_text() + "\n# uses load_ct_sample\n")
    h3 = source_hash(demo)
    asset_file.write_bytes(b"v3")
    h4 = source_hash(demo)
    assert h3 != h4
    assert orig_root.exists()


def test_diff_with_previous(demo):
    with pytest.raises(ValueError, match="No previous snapshot"):
        diff_with_previous(demo, "preview")
    cur = demo.output / "preview"
    prev = cur / ".prev"
    prev.mkdir(parents=True)
    (prev / "manifest.json").write_text(json.dumps({"source": "s1", "sha256": "h1"}))
    (cur / "manifest.json").write_text(json.dumps({"source": "s2", "sha256": "h2"}))
    (prev / "technical.json").write_text(json.dumps({"duration": 3.0, "motion": {}}))
    (cur / "technical.json").write_text(json.dumps({"duration": 4.2, "motion": {}}))
    diff = diff_with_previous(demo, "preview")
    assert diff["from"] == "preview (prev)"
    assert diff["to"] == "preview (current)"
    assert diff["duration_delta"] == pytest.approx(1.2)
