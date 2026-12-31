# Suppressing duplicate boxes

For learners familiar with arrays. Use a fixed 16:9 Cairo view so the input stays anchored throughout.

1. Open with the source geometry and ask “Should both detections survive?”
2. From the first highlight through the intermediate pose, follow the same source location. Draw the overlap between two equal boxes. Compare its area to their union and fade the lower score.
3. Hold the completed geometry for comparison. IoU is 6 divided by 10. Above 0.50 the lower score is suppressed.
