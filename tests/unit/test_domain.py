import runpy

import numpy as np
import pytest

from vizworkspace.core.paths import ROOT


def example(name):
    return runpy.run_path(str(ROOT / "examples" / name / "logic.py"))


@pytest.mark.parametrize("values", [[], [0], [1, 1, 2], [2, 5, 8, 12, 16, 23, 38, 56, 72]])
def test_trace(values):
    trace = example("binary-search")["trace"]
    for target in range(-1, 75):
        states = list(trace(values, target))
        assert len(states) <= len(values).bit_length()
        for lo, mid, hi in states:
            assert 0 <= lo <= mid <= hi < len(values)
            if target in values:
                assert target in values[lo : hi + 1]
        assert bool(states and values[states[-1][1]] == target) == (target in values)


def test_attention():
    q, k, v, dot, scaled, a, out = example("self-attention")["attention"]()
    assert q.shape == k.shape == v.shape == out.shape == (3, 2)
    assert a.shape == dot.shape == (3, 3)
    np.testing.assert_array_equal(dot, [[1, 0, 1], [1, 1, 2], [2, 1, 3]])
    np.testing.assert_allclose(scaled, dot / np.sqrt(2))
    np.testing.assert_allclose(a.sum(axis=1), 1)
    for i, row in enumerate(scaled):
        expected = np.average(v, axis=0, weights=np.exp(row))
        np.testing.assert_allclose(out[i], expected)
    assert 0.50 < a[1, 2] < 0.51
