# Storyboard: Skip Connections (Copy & Concat)

- **Question:** How do skip connections restore sharp 3D organ edges lost in the bottleneck?
- **Beats:**
  1. Focus `UNetDiagram` on stage 1 (`enc_1`, `skip_1`, `dec_1`); copy encoder features horizontally across the gap while keeping the encoder tensor intact (`copy_along_skip` + `route_skip_arc`).
  2. Zoom into a crisp vector **Concat vs Add** breakdown: `64 (Skip) + 64 (Decoder) = 128 channels → Conv3d → 64 channels`.
  3. Contrast **2016 valid conv (Copy & Crop)** (`12×36×36 → 8×32×32`) vs **modern same-padded (`padding=1`)**.
  4. Quick visual callback: `SplitCompareRaster` showing sharp boundary restoration vs blurry bottleneck round-trip.
