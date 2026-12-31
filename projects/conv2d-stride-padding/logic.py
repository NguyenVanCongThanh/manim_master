import numpy as np

from vizworkspace.components.cv import correlate2d
from vizworkspace.components.operators import SlidingWindowSpec

IMAGE = np.arange(1, 10).reshape(3, 3)
SPEC = SlidingWindowSpec(IMAGE.shape, (3, 3), stride=2, padding=1)
SOURCE = np.pad(IMAGE, 1)
GHOST = np.pad(np.zeros_like(IMAGE, dtype=bool), 1, constant_values=True)
RESULT = correlate2d(IMAGE, np.ones((3, 3)), stride=2, padding=1).astype(int)
