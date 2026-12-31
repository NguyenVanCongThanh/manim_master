# Storyboard: 3D Convolution & Encoder

- **Question:** How does a 3D kernel process depth, height, and width together?
- **Beats:**
  1. Show a `5×5×5` CT voxel cube built with `VoxelGrid3D` (real CT intensities mapped to slate/white).
  2. Highlight a `3×3×3` kernel (27 weights, amber) anchored at output `(0,0,0)` → show exact cross-correlation output value flowing into the `3×3×3` output cube.
  3. Advance the kernel step-by-step across `(y, x)` and across depth `z` (slow → medium → fast sweep).
  4. Transition to `2×2×2 MaxPool3d` shrinking `4×4×4 → 2×2×2` (8 voxels → 1 max winner).
  5. Display the compact encoder shape ladder `16×64×64 → 2×8×8` alongside channel growth `1 → 256`.
