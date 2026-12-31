# Segment 01: Inside a 3D CT Volume

## Source and license
- Real abdominal CT scan and multi-organ mask (`assets/ct-sample/abdomen_ct.npz`) converted via `tools/prepare_ct_sample.py` from `wasserth/TotalSegmentator` reference test files (Apache-2.0).
- Citation: Wasserthal et al. (2023), *TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images*, Radiology: Artificial Intelligence.

## Simplifications
- Volume shape `(30, 101, 122)` at isotropic `3.0 × 3.0 × 3.0 mm` voxel spacing; the 3D stack displays 8 evenly spaced axial slices (`[0, 4, 8, 12, 16, 20, 24, 28]`) for visual clarity and Cairo painter-order speed.
- Raw Hounsfield range is `[-1100, +1207]` HU; Abdomen window uses `center=45, width=320` (`[-115, +205]` HU) to emphasize liver, spleen, kidneys, and aorta.
- Standard radiological orientation: anterior at top, patient right on viewer left.
