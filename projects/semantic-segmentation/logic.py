import numpy as np

Y, X = np.indices((10, 16))
SCORES = np.stack(
    [
        np.full_like(Y, 2),
        3 * (Y >= 7),
        4 * ((abs(Y - 5) + abs(X - 4) <= 2) | (abs(Y - 5) + abs(X - 11) <= 2)),
    ]
)
MASK = SCORES.argmax(axis=0)
SOURCE = np.array([[105, 158, 203], [117, 103, 73], [53, 132, 89]])[MASK] + (X + Y)[..., None] * 2
PALETTE = np.array([[76, 180, 247], [255, 184, 86], [110, 240, 185]])
TINT = (0.45 * SOURCE + 0.55 * PALETTE[MASK]).astype(int)
