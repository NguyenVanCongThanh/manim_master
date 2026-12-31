# Storyboard: The 3D U-Net Blueprint

- **Question:** How can one network capture global 3D context AND pinpoint exact voxel boundaries?
- **Beats:**
  1. Reveal the symmetric U-shaped tensor diagram (`32 → 64 → 128 → 256 → 128 → 64 → 32`).
  2. Sweep down the encoder with paired bars: Spatial Detail ("Where") falls while 3D Context ("What") rises.
  3. Hold briefly at the `256 × 2×8×8` bottleneck.
  4. Ascend the decoder back to `16×64×64`.
  5. Ignite horizontal green Skip Connections (`Concat`) connecting matching spatial levels.
