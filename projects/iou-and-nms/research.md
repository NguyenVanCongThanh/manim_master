# Suppressing duplicate boxes

The primary evidence is the deterministic fixture and calculation in `logic.py`. All graphics are generated locally. Indices start at the upper left. Raw quantities appear in the labels. Color identifies the active selection unless a mapping is specified in the scene.

Draw the overlap between two equal boxes. Compare its area to their union and fade the lower score. IoU is 6 divided by 10. Above 0.50 the lower score is suppressed.

## Limits

Two continuous, axis-aligned boxes of the same class, with distinct scores.
