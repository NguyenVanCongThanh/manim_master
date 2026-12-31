"""Check lesson fixtures separately from Manim and the source digest."""

import runpy

import numpy as np

from vizworkspace.core.paths import ROOT
from vizworkspace.core.project import load


def fixture(name):
    return runpy.run_path(str(ROOT / "projects" / name / "logic.py"))


def test_projects():
    for folder in ("projects", "examples"):
        for file in (ROOT / folder).glob("*/project.toml"):
            assert load(file.parent).scene.isidentifier()


def test_sobel():
    d = fixture("conv2d-edge-detection")
    assert d["verify_reference"]()
    assert [d["step_detail"](*pos)["total"] for pos in d["FEATURED"]] == [28, 0, -15]
    assert d["OUTPUT"][0, 1] == 0


def test_local_operators():
    np.testing.assert_equal(fixture("conv2d-stride-padding")["RESULT"], [[12, 16], [24, 28]])
    pool = fixture("max-pooling")
    np.testing.assert_equal(pool["RESULT"], [[7, 9], [6, 8]])
    for pos in np.ndindex(2, 2):
        assert pool["SOURCE"][pool["winner"](pos)] == pool["RESULT"][pos]
    assert fixture("rgb-channel-convolution")["TOTAL"] == 7
    assert fixture("cnn-receptive-field")["SUPPORT"] == set(np.ndindex(5, 5))


def test_geometry_and_regions():
    assert fixture("bilinear-interpolation")["VALUE"] == 40
    nms = fixture("iou-and-nms")
    assert nms["IOU"] == 0.6 and nms["KEEP"] == [0]
    mask = fixture("semantic-segmentation")["MASK"]
    assert list(mask[[0, 5, 5, 9], [1, 4, 11, 5]]) == [0, 2, 2, 1]
    np.testing.assert_equal(fixture("optical-flow")["FLOW"], [[3, 2]] * 4)
    np.testing.assert_equal(
        fixture("vision-transformer-patches")["TOKENS"],
        [[1, 2, 5, 6], [3, 4, 7, 8], [9, 10, 13, 14], [11, 12, 15, 16]],
    )
