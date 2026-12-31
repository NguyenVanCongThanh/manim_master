import json
import subprocess

import pytest

from vizworkspace.core import project
from vizworkspace.core.manifest import digest, write
from vizworkspace.core.paths import ROOT
from vizworkspace.engines.manim.runner import render
from vizworkspace.qa.probe import probe
from vizworkspace.qa.report import inspect


def test_cli():
    names = json.loads(subprocess.check_output(["viz", "list", "--json"]))
    assert {
        "projects/attention-dot-product",
        "projects/search-window",
        "projects/tensor-slice",
        "projects/render-journey",
    } <= set(names)
    for name in names:
        if name.startswith("projects/"):
            assert project.load(name).scene.isidentifier()
    assert subprocess.run(["viz", "check", "../outside"], check=False).returncode == 1


def test_new(demo):
    with pytest.raises(FileExistsError):
        project.create("demo")
    with pytest.raises(ValueError):
        project.create("../bad")
    (demo.path / "project.toml").write_text("[")
    with pytest.raises(ValueError):
        project.load(demo.path)


def test_stale_and_failure(demo):
    out = demo.output / "final"
    out.mkdir(parents=True)
    video = out / "video.mp4"
    video.write_bytes(b"preserved")
    write(out / "manifest.json", {"sha256": digest(video), "source": "old"})
    with pytest.raises(ValueError, match="Stale"):
        inspect(demo, "final")
    demo.entry.write_text("raise RuntimeError('fixture')")
    with pytest.raises(ValueError, match="Render failed"):
        render(demo, "final")
    assert video.read_bytes() == b"preserved"


def test_bad_mp4(tmp_path):
    file = tmp_path / "invalid.mp4"
    file.touch()
    with pytest.raises(ValueError):
        probe(file, "smoke", [1, 5])
    file.write_bytes(b"invalid")
    with pytest.raises(subprocess.CalledProcessError):
        probe(file, "preview", [1, 5])


def test_skills():
    skills = list((ROOT / ".agents/skills").iterdir())
    assert len(skills) == 4
    for skill in skills:
        text = (skill / "SKILL.md").read_text()
        assert text.startswith(f"---\nname: {skill.name}\ndescription: ")
        assert (ROOT / ".claude/skills" / skill.name).resolve() == skill
        assert (skill / "references/guide.md").is_file()


def test_cache_clean_keeps_deliverables(demo):
    from argparse import Namespace

    from vizworkspace.cli import run

    for name in ("cache", "preview", "final"):
        (demo.output / name).mkdir(parents=True)
        (demo.output / name / "video.mp4").write_bytes(b"fixture")
    run(Namespace(command="clean", name=demo.path))
    assert not (demo.output / "cache").exists()
    for name in ("preview", "final"):
        assert (demo.output / name / "video.mp4").read_bytes() == b"fixture"


def test_invalid_scene(demo):
    demo.entry.write_text("class WrongName: pass")
    with pytest.raises(ValueError, match="Missing scene"):
        project.load(demo.path)
    demo.entry.write_text("def invalid(")
    with pytest.raises(SyntaxError):
        project.load(demo.path)


def test_entry_cannot_escape_project(demo):
    demo.entry.unlink()
    demo.entry.symlink_to(ROOT / "templates/manim/scene.py")
    with pytest.raises(ValueError, match="Unsafe path"):
        project.load(demo.path)


def test_docs_links():
    import re

    for folder in (ROOT / ".agents", ROOT / "docs", ROOT / "projects"):
        for file in folder.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                if not link.startswith(("https://", "http://", "#")):
                    target = (file.parent / link.split("#")[0]).resolve()
                    if target.is_relative_to(ROOT / "outputs"):
                        # Render artifacts are intentionally absent in a fresh checkout.
                        continue
                    assert target.exists(), (file, link)
