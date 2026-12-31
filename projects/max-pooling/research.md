# Max pooling

The primary evidence is the deterministic fixture and calculation in `logic.py`. All graphics are generated locally. Indices start at the upper left. Raw quantities appear in the labels. Color identifies the active selection unless a mapping is specified in the scene.

Outline a two by two patch. Circle its maximum and carry a copy to the corresponding output. Four nonoverlapping windows leave four maxima in spatial order.

## Limits

Ties use the first row-major maximum. No padding.
