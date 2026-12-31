# Segment 03: 3D Convolution & Encoder

## Numerical checks
- Uses a real `5×5×5` normalized intensity patch sampled from `assets/ct-sample/abdomen_ct.npz` (`roi_hu[6:11, 20:25, 44:49]`).
- `Conv3d` uses **cross-correlation (no 180° flip)** matching PyTorch `torch.nn.Conv3d`.
- A `3×3×3` kernel contains **27 weights** spanning adjacent slices `z-1`, `z`, `z+1`, capturing true 3D surface edges rather than flat 2D contours.
- `MaxPool3d(kernel=2, stride=2)` halves every spatial dimension (`D, H, W`), reducing voxel volume by **8× per pooling step** while encoder filters double channels (`32 → 64 → 128 → 256`).
