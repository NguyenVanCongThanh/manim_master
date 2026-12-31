# Stride and padding

The primary evidence is the deterministic fixture and calculation in `logic.py`. All graphics are generated locally. Indices start at the upper left. Raw quantities appear in the labels. Color identifies the active selection unless a mapping is specified in the scene.

A dashed zero border surrounds a 3 by 3 image. Move a 3 by 3 summing window two cells per step. The four corner sums are 12, 16, 24 and 28. Padding contributes zero.

## Limits

Only constant zero padding and stride two are used.
