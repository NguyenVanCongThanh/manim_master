# Segment 05: Skip Connections (Copy & Concat)

## References
- Çiçek et al. (2016) 3D U-Net uses **unpadded (valid) 3D convolutions**, requiring center-cropping of encoder feature maps before channel concatenation.
- Modern PyTorch/MONAI/nnU-Net 3D U-Nets typically use **same padding (`padding=1`)** so spatial shapes match directly (`concat_channels`) with no cropping.
- Skip connections **concatenate along channel axis `C`** (`64 + 64 → 128`), unlike ResNet residual shortcuts which perform elementwise **addition**.
