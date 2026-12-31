"""Exact concat dimensions and real ROI comparison for Segment 05: Skip Connections."""

import numpy as np

from vizworkspace.components.spatial import compose_overlay_rgb
from vizworkspace.design.colormaps import map_values
from vizworkspace.domains.cv import (
    avg_pool3d,
    center_crop_nd,
    concat_channels,
    dice_score,
    load_ct_sample,
    trilinear_upsample3d,
    window_hu,
)

# Verify real NumPy concat + valid-conv center crop math.
ENC_FEAT_SAME = np.zeros((64, 8, 32, 32))
DEC_FEAT_SAME = np.zeros((64, 8, 32, 32))
CONCAT_SAME = concat_channels(ENC_FEAT_SAME, DEC_FEAT_SAME, axis=0)

ENC_FEAT_VALID = np.zeros((64, 12, 36, 36))
ENC_CROPPED = center_crop_nd(ENC_FEAT_VALID, (8, 32, 32))
CONCAT_VALID = concat_channels(ENC_CROPPED, DEC_FEAT_SAME, axis=0)

BUNDLE = load_ct_sample()
ROI_HU = BUNDLE["roi_hu"].astype(float)
ROI_MASK = (BUNDLE["roi_mask"] == 1).astype(np.uint8)
LOCAL_Z = int(BUNDLE["featured_z"][0]) - int(BUNDLE["roi_origin_dhw"][0])

# Coarse round-trip vs sharp target liver contour (illustrating restored boundary detail).
_COARSE = trilinear_upsample3d(
    avg_pool3d(avg_pool3d(avg_pool3d(ROI_MASK.astype(float), 2, 2), 2, 2), 2, 2),
    ROI_MASK.shape,
)
BLUR_MASK = (_COARSE >= 0.5).astype(np.uint8)
BLUR_DICE = dice_score(BLUR_MASK, ROI_MASK)

SLICE_RGB = map_values(window_hu(ROI_HU[LOCAL_Z], "abdomen"), mode="gray", vmin=0.0, vmax=1.0)
BLUR_OVERLAY = compose_overlay_rgb(
    SLICE_RGB,
    BLUR_MASK[LOCAL_Z],
    palette={0: (11, 16, 32), 1: (251, 191, 36)},
    alpha=0.55,
    contour=True,
)
SHARP_OVERLAY = compose_overlay_rgb(SLICE_RGB, ROI_MASK[LOCAL_Z], alpha=0.52, contour=True)
