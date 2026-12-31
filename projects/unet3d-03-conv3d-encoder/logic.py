"""Real 3D CT patch & exact 3D convolution / max-pool math for Segment 03."""

import numpy as np

from vizworkspace.components.operators import SlidingWindow3DSpec
from vizworkspace.domains.cv import correlate3d, load_ct_sample, max_pool3d, window_hu

BUNDLE = load_ct_sample()
ROI_HU = BUNDLE["roi_hu"].astype(float)
ROI_MASK = BUNDLE["roi_mask"]

# Pick a real 5x5x5 cube straddling the liver boundary inside the 16x64x64 ROI.
# Find a voxel where the liver mask transitions inside a 5x5x5 neighborhood.
_Z0, _Y0, _X0 = 6, 20, 44
PATCH_5 = np.rint(
    window_hu(ROI_HU[_Z0 : _Z0 + 5, _Y0 : _Y0 + 5, _X0 : _X0 + 5], "abdomen") * 9
).astype(int)
KERNEL_3 = np.zeros((3, 3, 3), dtype=int)
KERNEL_3[:, :, 0] = -1
KERNEL_3[:, :, 2] = 1
KERNEL_3[1, 1, 0] = -2
KERNEL_3[1, 1, 2] = 2

CONV_SPEC = SlidingWindow3DSpec((5, 5, 5), (3, 3, 3), stride=1, padding=0)
OUT_3 = correlate3d(PATCH_5, KERNEL_3)

POOL_INPUT = np.rint(np.clip(OUT_3[:2, :2, :2], -9, 9)).astype(int)
POOL_4 = np.abs(PATCH_5[:4, :4, :4])
POOL_SPEC = SlidingWindow3DSpec((4, 4, 4), (2, 2, 2), stride=2, padding=0)
POOLED_2 = max_pool3d(POOL_4, kernel_size=2, stride=2)

ENCODER_STAGES = [
    ("Input CT", "1 × 16×64×64"),
    ("Stage 1", "32 × 16×64×64"),
    ("Pool 2×2×2", "32 ×  8×32×32"),
    ("Stage 2", "64 ×  8×32×32"),
    ("Pool 2×2×2", "64 ×  4×16×16"),
    ("Stage 3", "128 ×  4×16×16"),
    ("Bottleneck", "256 ×  2× 8× 8"),
]
