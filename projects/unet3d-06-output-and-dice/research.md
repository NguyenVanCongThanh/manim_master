# Segment 06: 1×1×1 Head, 3D Mask & Dice

## Numerical provenance
- `1×1×1 Conv` (`conv1x1_3d`) demonstrates an illustrative 32-channel voxel column projected to 5 class logits and normalized with `softmax`.
- 3D **Dice** and **IoU** scores are computed **directly on real TotalSegmentator CT masks** (`example_seg_fast.nii.gz` vs reference `example_seg.nii.gz` across the entire `30×101×122` volume, liver class).
- Aorta class imbalance (`997 / 369,660` voxels) is measured directly on the real CT ground-truth mask, showing why all-background prediction achieves >99% voxel accuracy yet `0.00` Dice.
