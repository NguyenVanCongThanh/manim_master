"""Real 1x1x1 head math, 3D Dice/IoU on TotalSegmentator fast vs ref, and imbalance."""

import numpy as np

from vizworkspace.components.spatial import compose_overlay_rgb
from vizworkspace.design.colormaps import map_values
from vizworkspace.domains.cv import (
    class_balance,
    conv1x1_3d,
    dice_score,
    iou_score,
    load_ct_sample,
    softmax,
    window_hu,
)

BUNDLE = load_ct_sample()
VOLUME_HU = BUNDLE["volume_hu"].astype(float)
GT_MASK = BUNDLE["mask"]
FAST_MASK = BUNDLE["mask_fast"]
FEATURED_Z = int(BUNDLE["featured_z"][0])

# Deterministic 1x1x1 pointwise linear example: 32 features -> 5 class logits -> softmax.
_RNG = np.random.default_rng(42)
VOXEL_FEAT = np.zeros((32, 1, 1, 1), dtype=float)
VOXEL_FEAT[:8] = 0.8  # Strong liver-like activation pattern
_W = _RNG.normal(0.0, 0.15, size=(5, 32))
_W[1, :8] = 0.55  # Liver class responds strongly
_W[0, :8] = -0.15
LOGITS = conv1x1_3d(VOXEL_FEAT, _W, bias=np.array([0.2, 0.4, -0.3, -0.4, -0.5]))[:, 0, 0, 0]
PROBS = softmax(LOGITS, axis=0)
CLASS_NAMES = ["Background", "Liver", "Spleen", "Kidney", "Aorta"]

# Exact 3D metrics on REAL TotalSegmentator fast vs reference predictions (full 30x101x122 CT!).
GT_LIVER = GT_MASK == 1
FAST_LIVER = FAST_MASK == 1
LIVER_DICE_3D = dice_score(FAST_LIVER, GT_LIVER)
LIVER_IOU_3D = iou_score(FAST_LIVER, GT_LIVER)

# Real class imbalance for the aorta inside the full abdominal CT.
AORTA_BAL = class_balance(GT_MASK == 4)
ALL_ZERO_ACC = AORTA_BAL["background_ratio"] * 100.0
ALL_ZERO_DICE = dice_score(np.zeros_like(GT_MASK == 4), GT_MASK == 4)

# Pre-colored multi-organ overlays for the closing 3D slice stack.
SLICE_INDICES = [0, 4, 8, 12, 16, 20, 24, 28]
WIN_VOL = window_hu(VOLUME_HU, "abdomen")
RGB_OVERLAY_VOL = np.stack(
    [
        compose_overlay_rgb(
            map_values(WIN_VOL[z], mode="gray", vmin=0.0, vmax=1.0),
            GT_MASK[z],
            alpha=0.50,
            contour=True,
        )
        for z in range(VOLUME_HU.shape[0])
    ]
)
