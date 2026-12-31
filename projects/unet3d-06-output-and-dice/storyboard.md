# Storyboard: 1×1×1 Head, 3D Mask & Dice

- **Question:** How do 32 output channels turn into a 3D organ mask — and how do we measure quality?
- **Beats:**
  1. Pointwise `1×1×1 Conv` collapses `32` channels at one voxel → `5` class logits → `Softmax` probability bars (Liver wins) → `Argmax`.
  2. Show real `TotalSegmentator` fast vs reference liver overlay on `z = 24` via `ErrorMapView` (`TP / FP / FN`), reporting live **3D Dice** and **3D IoU** scores.
  3. Compact class-imbalance callout: Aorta = `0.27%` of voxels → predicting all zero gives `99.7%` accuracy, **`0.00` Dice**.
  4. Closing `ThreeDScene` reveal of the stacked 3D multi-organ segmentation volume (`Liver`, `Spleen`, `Kidney`, `Aorta`).
