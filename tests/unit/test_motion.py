import runpy

import numpy as np
import pytest
from manim import RIGHT, Scene, Square, tempconfig

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.math.tensor import TensorStack
from vizworkspace.core.paths import ROOT
from vizworkspace.qa.checkpoints import checkpoint
from vizworkspace.qa.motion import VIEWER_JS, sample_times
from vizworkspace.qa.viewer import create_server, discover_videos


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
    d = runpy.run_path(str(ROOT / "projects/attention-dot-product/logic.py"))
    q, k = d["Q"], d["K"]
    scores = q @ k.T
    np.testing.assert_equal(q, [[1, 0], [0, 1], [1, 1]])
    np.testing.assert_equal(k, [[1, 1], [0, 1], [1, 2]])
    assert d["products"](q, k, 1, 2) == (0, 2)
    np.testing.assert_equal(scores, [[1, 0, 1], [1, 1, 2], [2, 1, 3]])
    for a, b in [
        (q, k),
        (
            np.array([[1, 3, 2], [-1, 0, 4]]),
            np.array([[2, 1, 4], [3, 0, 2], [0, -2, 5], [1, 0, 0]]),
        ),
    ]:
        actual = [[sum(d["products"](a, b, i, j)) for j in range(len(b))] for i in range(len(a))]
        np.testing.assert_equal(actual, a @ b.T)


def test_events_and_viewer(tmp_path):
    import json
    import threading
    import urllib.error
    import urllib.request

    events = {"<test>": [1, 3]}
    assert sample_times(events, 4) == {1, 2, 3}
    with pytest.raises(ValueError):
        sample_times(events, 3)

    prof = tmp_path / "outputs" / "projects" / "demo-clip" / "final"
    prof.mkdir(parents=True)
    (prof / "video.mp4").write_bytes(b"0123456789abcdef")
    (prof / "technical.json").write_text(
        json.dumps(
            {
                "width": 1920,
                "height": 1080,
                "fps": 60,
                "duration": 4.0,
                "sha256": "abc123",
                "motion": events,
                "sheets": ["contact-sheet.png"],
                "language": "en",
            }
        )
    )
    (prof / "contact-sheet.png").write_bytes(b"png")
    items = discover_videos(tmp_path)
    assert len(items) == 1 and items[0]["project"] == "demo-clip"
    assert "innerHTML" not in VIEWER_JS

    server = create_server(0, root=tmp_path)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(f"{base}/") as resp:
            assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
            assert resp.headers["X-Frame-Options"] == "DENY"
            assert "/viewer.js" in resp.read().decode()
        with urllib.request.urlopen(f"{base}/api/videos") as resp:
            assert json.loads(resp.read().decode())[0]["motion"] == events
        req = urllib.request.Request(
            f"{base}/media/demo-clip/final/video.mp4", headers={"Range": "bytes=2-5"}
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 206
            assert resp.read() == b"2345"
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(f"{base}/media/demo-clip/final/../final/video.mp4")
        assert exc.value.code == 404
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_camera_bounds(tmp_path, monkeypatch):
    monkeypatch.setenv("VIZ_LAYOUT", str(tmp_path / "layout.json"))
    with tempconfig({"media_dir": str(tmp_path)}):
        scene = Scene()
        checkpoint(scene, "crop", focus=Square().shift(8 * RIGHT))
        assert "Outside safe frame" in scene.pose_records[0]["issues"][0]


def test_template_language(demo):
    assert 'language = "en"' in (demo.path / "project.toml").read_text()
    assert demo.events
