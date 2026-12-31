import runpy

import numpy as np
import pytest
from manim import RIGHT, Scene, Square, tempconfig

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.math.tensor import TensorStack
from vizworkspace.core.paths import ROOT
from vizworkspace.qa.checkpoints import checkpoint
from vizworkspace.qa.motion import player, sample_times


def test_indexed_cells(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        grid = IndexedGrid([[1, 1, 2], [5, 1, 3]])
        assert grid.cell(0, 1) is grid.column(1)[0] is grid.row(0)[1]
        assert grid.cell(0, 1) is not grid.cell(0, 0)
        assert grid.slot(0, 1).width == pytest.approx(grid.slot(0, 1).height)
        grid.scale(0.7).shift(RIGHT)
        np.testing.assert_allclose(
            grid.slot(1, 2).get_center(), grid.cell(1, 2).get_center(), atol=1e-7
        )
        with pytest.raises(IndexError):
            grid.slot(0, 3)
        with pytest.raises(ValueError):
            IndexedGrid([[1], [1, 2]])
        with pytest.raises(ValueError):
            IndexedGrid([])


def test_tensor(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        data = np.arange(24).reshape(2, 3, 4)
        stack = TensorStack(data, ["#ffffff", "#00ffff"])
        assert stack[1].cell(1, 2).get_tex_string() == "18"
        assert stack[1].shape == (3, 4)
        for step in stack.separate(2.3):
            anim = step.build()
            anim.begin()
            anim.finish()
        assert stack[0].get_z() - stack[1].get_z() == pytest.approx(2.7)
        np.testing.assert_allclose(
            stack[1].cell(0, 1).get_center() - stack[1].cell(0, 0).get_center(),
            0.95 * RIGHT,
            atol=1e-7,
        )
        with pytest.raises(ValueError):
            TensorStack(data, ["red"])


def test_pilot_and_asymmetric_inputs():
    baseline = runpy.run_path(str(ROOT / "examples/self-attention/logic.py"))
    d = runpy.run_path(str(ROOT / "projects/attention-dot-product/logic.py"))
    q, k, _, scores, *_ = baseline["attention"]()
    np.testing.assert_equal(d["Q"], q)
    np.testing.assert_equal(d["K"], k)
    assert d["products"](q, k, 1, 2) == (0, 2)
    np.testing.assert_equal(scores, d["Q"] @ d["K"].T)
    for a, b in [
        (q, k),
        (
            np.array([[1, 3, 2], [-1, 0, 4]]),
            np.array([[2, 1, 4], [3, 0, 2], [0, -2, 5], [1, 0, 0]]),
        ),
    ]:
        actual = [[sum(d["products"](a, b, i, j)) for j in range(len(b))] for i in range(len(a))]
        np.testing.assert_equal(actual, a @ b.T)


def test_events_and_player(tmp_path):
    events = {"<test>": [1, 3]}
    assert sample_times(events, 4) == {1, 2, 3}
    with pytest.raises(ValueError):
        sample_times(events, 3)
    player(tmp_path, events, "123")
    html = (tmp_path / "review.html").read_text()
    assert "&lt;test&gt;" in html and "video.mp4" in html and "123" in html


def test_camera_bounds(tmp_path, monkeypatch):
    monkeypatch.setenv("VIZ_LAYOUT", str(tmp_path / "layout.json"))
    with tempconfig({"media_dir": str(tmp_path)}):
        scene = Scene()
        checkpoint(scene, "crop", focus=Square().shift(8 * RIGHT))
        assert "Outside safe frame" in scene.pose_records[0]["issues"][0]


def test_template_language(demo):
    assert 'language = "en"' in (demo.path / "project.toml").read_text()
    assert demo.events
