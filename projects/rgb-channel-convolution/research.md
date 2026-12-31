# One filter across RGB

The primary evidence is the deterministic fixture and calculation in `logic.py`. All graphics are generated locally. Indices start at the upper left. Raw quantities appear in the labels. Color identifies the active selection unless a mapping is specified in the scene.

Pair each channel with a signed weight. Carry each weighted sample into one running sum. A 1 by 1 filter reduces three channels to a single signed response.

## Limits

One pixel of a 1 by 1 cross-correlation, with no bias or activation.
