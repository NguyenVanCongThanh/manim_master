"""Real 3D bottleneck degradation and transposed-conv overlap math for Segment 04."""

import numpy as np

from vizworkspace.components.operators import TransposeWindowSpec
from vizworkspace.components.spatial import compose_overlay_rgb
from vizworkspace.design.colormaps import map_values
from vizworkspace.domains.cv import (
    avg_pool3d,
    dice_score,
    load_ct_sample,
    trilinear_upsample3d,
    window_hu,
)

BUNDLE = load_ct_sample()
ROI_HU = BUNDLE["roi_hu"].astype(float)
ROI_MASK = (BUNDLE["roi_mask"] == 1).astype(np.uint8)  # Liver inside 16x64x64 ROI
ROI_ORIGIN_Z = int(BUNDLE["roi_origin_dhw"][0])
FEATURED_Z = int(BUNDLE["featured_z"][0])
LOCAL_Z = FEATURED_Z - ROI_ORIGIN_Z

# Transposed-conv overlap grids (clean 2x2 stride 2 vs checkerboard 3x3 stride 2).
CLEAN_SPEC = TransposeWindowSpec((2, 2), (2, 2), stride=2, padding=0)
CLEAN_OVERLAP = CLEAN_SPEC.overlap_map()
CHECKER_SPEC = TransposeWindowSpec((2, 2), (3, 3), stride=2, padding=0)
CHECKER_OVERLAP = CHECKER_SPEC.overlap_map()

# True 3D bottleneck round-trip: 16x64x64 -> 8x32x32 -> 4x16x16 -> 2x8x8 -> 16x64x64.
_L1 = avg_pool3d(ROI_MASK.astype(float), 2, 2)
_L2 = avg_pool3d(_L1, 2, 2)
_L3 = avg_pool3d(_L2, 2, 2)
BLUR_PROB = trilinear_upsample3d(_L3, ROI_MASK.shape)
BLUR_MASK = (BLUR_PROB >= 0.5).astype(np.uint8)
BLUR_DICE = dice_score(BLUR_MASK, ROI_MASK)

# Prepare crisp RGB comparison images for featured slice inside the ROI.
SLICE_RGB = map_values(window_hu(ROI_HU[LOCAL_Z], "abdomen"), mode="gray", vmin=0.0, vmax=1.0)
SHARP_OVERLAY = compose_overlay_rgb(SLICE_RGB, ROI_MASK[LOCAL_Z], alpha=0.52, contour=True)
BLUR_OVERLAY = compose_overlay_rgb(
    SLICE_RGB,
    BLUR_MASK[LOCAL_Z],
    palette={0: (11, 16, 32), 1: (251, 191, 36)},
    alpha=0.55,
    contour=True,
)
