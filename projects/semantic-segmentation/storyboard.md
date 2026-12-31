# Semantic segmentation

For learners familiar with arrays. Use a fixed 16:9 Cairo view so the input stays anchored throughout.

1. Open with the source geometry and ask “Can a label describe every pixel?”
2. From the first highlight through the intermediate pose, follow the same source location. Keep a synthetic landscape fixed. Reveal the winning class mask from sky to ground, then tint the source.
3. Hold the completed geometry for comparison. Pixels with the same class share a label even across separated regions.
