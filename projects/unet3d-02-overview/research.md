# Segment 02: The 3D U-Net Blueprint

## Reference
- Çiçek et al. (2016), *3D U-Net: Learning Dense Volumetric Segmentation from Sparse Annotation*, MICCAI 2016 (`arXiv:1606.06650`).
- Adapts the classic 4-level encoder–bottleneck–decoder symmetry to a compact isotropic input patch `1×16×64×64` (`C×D×H×W`) so every resolution halves cleanly with `2×2×2` max pooling down to `256×2×8×8` at the bottleneck.
