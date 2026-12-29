import pytest

from vizworkspace.core import manifest, project
from vizworkspace.core.paths import ROOT


@pytest.fixture
def demo(tmp_path, monkeypatch):
    monkeypatch.setattr(project, "ROOT", tmp_path)

    monkeypatch.setattr(manifest, "ROOT", tmp_path)
    for name in ("uv.lock", "manim.cfg"):
        (tmp_path / name).symlink_to(ROOT / name)
    (tmp_path / "templates").symlink_to(ROOT / "templates")
    return project.load(project.create("demo"))
