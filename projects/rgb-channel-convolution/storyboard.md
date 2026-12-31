# One filter across RGB

For learners familiar with arrays. Use a fixed 16:9 Cairo view so the input stays anchored throughout.

1. Open with the source geometry and ask “How do three channels produce one number?”
2. From the first highlight through the intermediate pose, follow the same source location. Pair each channel with a signed weight. Carry each weighted sample into one running sum.
3. Hold the completed geometry for comparison. A 1 by 1 filter reduces three channels to a single signed response.
