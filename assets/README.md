# Shared assets

Record origin, author, license and attribution before adding external material. Keep project-specific resources in the corresponding project's assets folder.

## `ct-sample/abdomen_ct.npz`

- **Origin:** `tests/reference_files/example_ct_sm.nii.gz`, `example_seg.nii.gz`, and `example_seg_fast.nii.gz` from [TotalSegmentator](https://github.com/wasserth/TotalSegmentator)
- **Authors:** Jakob Wasserthal et al., University Hospital Basel
- **License:** Apache-2.0 (repository license covering the reference test files)
- **Citation:** Wasserthal et al. (2023), *TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images*, Radiology: Artificial Intelligence (`10.1148/ryai.230024`, preprint `arXiv:2208.05868`)
- **Format & preprocessing:** Reproducible via `tools/prepare_ct_sample.py` (stdlib + NumPy NIfTI-1 reader). Converted from RAS `(X, Y, Z)` to radiological `(Z, row=A->P, col=R->L)` orientation so axial slices display anterior up and patient right on the viewer's left. Labels are remapped to 5 classes: `0=background`, `1=liver`, `2=spleen`, `3=kidney`, `4=aorta`.
- **Contents:** `volume_hu` (`int16`, isotropic 3.0 mm voxels), `mask` (`uint8`), `liver_mask` (`uint8`), `mask_fast` (`uint8`, real lower-resolution reference prediction), `roi_hu`/`roi_mask` (`16×64×64` power-of-two sub-volume centered on the liver), `spacing_dhw_mm`, `roi_origin_dhw`, and `featured_z`. See `ct-sample/metadata.json` for exact shape and voxel counts.
