import numpy as np

from vizworkspace.components.operators import SlidingWindowSpec

SOURCE = np.arange(1, 17).reshape(4, 4)
SPEC = SlidingWindowSpec(SOURCE.shape, (2, 2), stride=2)
TOKENS = np.stack([SOURCE[SPEC.slices(*pos)].ravel() for pos in np.ndindex(SPEC.out_shape)])
