"""Data loading and windowing helpers for Segment 01: Inside a 3D CT Volume."""

import numpy as np

from vizworkspace.domains.cv import extract_multiplanar, load_ct_sample, window_hu

BUNDLE = load_ct_sample()
VOLUME_HU = BUNDLE["volume_hu"]
MASK = BUNDLE["mask"]
SPACING = BUNDLE["spacing_dhw_mm"]
FEATURED_Z = int(BUNDLE["featured_z"][0])
ROI_ORIGIN = tuple(int(x) for x in BUNDLE["roi_origin_dhw"])
ROI_SHAPE = tuple(int(x) for x in BUNDLE["roi_hu"].shape)

SLICE_INDICES = [0, 4, 8, 12, 16, 20, 24, 28]
FEATURED_SLOT = SLICE_INDICES.index(FEATURED_Z)

# Display-normalized volumes: full HU range vs abdomen soft-tissue window (C=45, W=320).
VOL_FULL_NORM = window_hu(VOLUME_HU, center=53.5, width=2307.0)
VOL_ABDOMEN = window_hu(VOLUME_HU, "abdomen")

# Intersect multiplanar views near the liver center inside slice z=24.
_LIVER_PTS = np.argwhere(MASK[FEATURED_Z] == 1)
INTERSECT_Y = int(np.rint(_LIVER_PTS[:, 0].mean()))
INTERSECT_X = int(np.rint(_LIVER_PTS[:, 1].mean()))

MPR_CT = extract_multiplanar(VOL_ABDOMEN, FEATURED_Z, INTERSECT_Y, INTERSECT_X)
MPR_MASK = extract_multiplanar(MASK, FEATURED_Z, INTERSECT_Y, INTERSECT_X)

CLASS_LEGEND = [
    ("Liver", "#4ADE80"),
    ("Spleen", "#A78BFA"),
    ("Kidney", "#38BDF8"),
    ("Aorta", "#FB7185"),
]
