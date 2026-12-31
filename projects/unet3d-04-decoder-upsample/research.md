# Segment 04: Decoder & Lost Detail

## Scientific honesty
- The "Coarse bottleneck round-trip" mask is computed directly from the real liver ROI (`16×64×64`) via three `avg_pool3d(2, 2)` steps down to `2×8×8` followed by `trilinear_upsample3d` back to `16×64×64` (threshold `0.5`). It illustrates why high-frequency edges cannot be reconstructed purely from coarse `2×8×8` features without skip connections — it is NOT a trained un-skipped U-Net prediction.
- Overlap counts come directly from `TransposeWindowSpec.overlap_map()`.
