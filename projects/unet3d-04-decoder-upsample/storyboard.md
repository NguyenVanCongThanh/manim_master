# Storyboard: Decoder & Lost Detail

- **Question:** Why isn't upsampling from the bottleneck alone enough to trace sharp organ boundaries?
- **Beats:**
  1. Compare `ConvTranspose` overlap counts: `k=2, s=2` (every cell hit `1×`, clean) vs `k=3, s=2` (cells hit `1×, 2×, 4×`, checkerboard risk).
  2. Recall our real `16×64×64` liver ROI after passing through `2×8×8` (`3×` pooling + trilinear upsample).
  3. Animate `SplitCompareRaster` sliding between **Original sharp mask** (green) and **Bottleneck round-trip** (amber), displaying exact 3D Dice drop.
