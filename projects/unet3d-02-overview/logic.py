"""Architecture constants for Segment 02: The 3D U-Net Blueprint."""

# Shared 3D U-Net dimensions sized to our real abdominal CT ROI (16x64x64).
INPUT_SHAPE = (16, 64, 64)
STAGES = [
    (32, 16, 64, 64),
    (64, 8, 32, 32),
    (128, 4, 16, 16),
]
BOTTLENECK = (256, 2, 8, 8)
OUT_CLASSES = 5
