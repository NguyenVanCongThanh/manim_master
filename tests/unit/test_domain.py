import runpy

import numpy as np
import pytest

from vizworkspace.core.paths import ROOT


def project_logic(name):
    return runpy.run_path(str(ROOT / "projects" / name / "logic.py"))


@pytest.mark.parametrize("values", [[], [0], [1, 1, 2], [2, 5, 8, 12, 16, 23, 38, 56, 72]])
def test_trace(values):
    trace = project_logic("search-window")["trace"]
    for target in range(-1, 75):
        states = list(trace(values, target))
        assert len(states) <= len(values).bit_length()
        for lo, mid, hi in states:
            assert 0 <= lo <= mid <= hi < len(values)
            if target in values:
                assert target in values[lo : hi + 1]
        assert bool(states and values[states[-1][1]] == target) == (target in values)


def test_attention():
    d = project_logic("attention-dot-product")
    q, k = d["Q"].astype(float), d["K"].astype(float)
    dot = q @ k.T
    scaled = dot / np.sqrt(k.shape[-1])
    exp = np.exp(scaled - scaled.max(axis=-1, keepdims=True))
    a = exp / exp.sum(axis=-1, keepdims=True)
    assert q.shape == k.shape == (3, 2)
    assert a.shape == dot.shape == (3, 3)
    np.testing.assert_array_equal(dot, [[1, 0, 1], [1, 1, 2], [2, 1, 3]])
    np.testing.assert_allclose(scaled, dot / np.sqrt(2))
    np.testing.assert_allclose(a.sum(axis=1), 1)
    assert 0.50 < a[1, 2] < 0.51
