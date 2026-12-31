# Storyboard: Inside a 3D CT Volume

- **Audience:** ML engineers and students who know basic 2D CNNs.
- **Question:** What does a 3D CT volume actually contain, and what region do we feed into a 3D U-Net?
- **Beats:**
  1. Front axial view of 8 stacked real CT slices (`30×101×122`, 3 mm isotropic).
  2. Smooth `ThreeDScene` tilt to expose the Z axis and separate slices; highlight `z = 24`.
  3. Pull `z = 24` flat into the 2D board; compare full HU range `[-1100, +1207]` vs Abdomen window `C=45, W=320`.
  4. Show Axial, Coronal, and Sagittal views of the same real volume.
  5. Reveal the 4-organ ground-truth overlay (`Liver`, `Spleen`, `Kidney`, `Aorta`) and mark the `16×64×64` ROI patch sent to the 3D U-Net.
