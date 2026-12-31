import numpy as np

from vizworkspace.components.operators import SlidingWindowSpec

SOURCE = np.array([[1, 7, 3, 5], [2, 4, 9, 1], [6, 2, 8, 3], [4, 5, 1, 2]])
SPEC = SlidingWindowSpec(SOURCE.shape, (2, 2), stride=2)
GHOST = None
RESULT = np.array([[SOURCE[SPEC.slices(r, c)].max() for c in range(2)] for r in range(2)])


def winner(pos):
    region = SOURCE[SPEC.slices(*pos)]
    return tuple(np.add(SPEC.origin(*pos), np.unravel_index(region.argmax(), region.shape)))
