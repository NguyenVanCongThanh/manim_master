import pytest

from vizworkspace.engines.manim.runner import render
from vizworkspace.qa.probe import probe
from vizworkspace.qa.report import inspect


def test_render(demo):
    p = demo
    video = render(p, "smoke")
    data = inspect(p, "smoke")
    assert data["technical"] == "Passed"
    assert data["layout"] and not data["layout"][0]["issues"]
    assert (video.parent / "contact-sheet.png").exists()
    with pytest.raises(ValueError, match="resolution"):
        probe(video, "preview", p.duration)
    p.entry.write_text(p.entry.read_text() + "\n# revised")
    with pytest.raises(ValueError, match="Stale"):
        inspect(p, "smoke")
