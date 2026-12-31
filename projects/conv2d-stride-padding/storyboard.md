# Stride and padding

For learners familiar with arrays. Use a fixed 16:9 Cairo view so the input stays anchored throughout.

1. Open with the source geometry and ask “Which pixels contribute near a border?”
2. From the first highlight through the intermediate pose, follow the same source location. A dashed zero border surrounds a 3 by 3 image. Move a 3 by 3 summing window two cells per step.
3. Hold the completed geometry for comparison. The four corner sums are 12, 16, 24 and 28. Padding contributes zero.
