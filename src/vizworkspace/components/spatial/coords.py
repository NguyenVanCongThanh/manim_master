"""Coordinate conversions between top-left image indices and Manim world space."""

from dataclasses import dataclass

import numpy as np

from ..operators.sliding_window import indices


@dataclass(frozen=True)
class ImageCoords:
    """Single source of truth mapping (row, col) pixels to Manim (x, y, z).

    Row 0 is at the top edge and increases downward; col 0 is at the left edge
    and increases rightward.
    """

    rows: int
    cols: int
    pitch: float = 0.5
    center: tuple[float, float, float] = (0.0, 0.0, 0.0)

    def __post_init__(self):
        indices(self.rows, self.cols)
        if len(self.center) != 3 or not np.isfinite((*self.center, self.pitch)).all():
            raise ValueError("Expected finite center and pitch")
        if self.rows <= 0 or self.cols <= 0 or self.pitch <= 0:
            raise ValueError("Expected positive rows, cols and pitch")

    @property
    def width(self):
        return self.cols * self.pitch

    @property
    def height(self):
        return self.rows * self.pitch

    def pixel_center(self, row, col):
        indices(row, col)
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            raise IndexError(f"Pixel {(row, col)} outside {(self.rows, self.cols)}")
        cx, cy, cz = self.center
        x = cx + (col - (self.cols - 1) / 2.0) * self.pitch
        y = cy + ((self.rows - 1) / 2.0 - row) * self.pitch
        return np.array([x, y, cz], dtype=float)

    def patch_center(self, row, col, kernel_rows, kernel_cols):
        indices(kernel_rows, kernel_cols)
        if kernel_rows <= 0 or kernel_cols <= 0:
            raise ValueError("Kernel dimensions must be positive")
        indices(row, col)
        top_left = self._unchecked_center(row, col)
        bottom_right = self._unchecked_center(row + kernel_rows - 1, col + kernel_cols - 1)
        return (top_left + bottom_right) / 2.0

    def _unchecked_center(self, row, col):
        cx, cy, cz = self.center
        x = cx + (col - (self.cols - 1) / 2.0) * self.pitch
        y = cy + ((self.rows - 1) / 2.0 - row) * self.pitch
        return np.array([x, y, cz], dtype=float)

    def patch_size(self, kernel_rows, kernel_cols):
        indices(kernel_rows, kernel_cols)
        if kernel_rows <= 0 or kernel_cols <= 0:
            raise ValueError("Kernel dimensions must be positive")
        return kernel_cols * self.pitch, kernel_rows * self.pitch

    def shifted(self, delta):
        d = np.asarray(delta, dtype=float)
        c = np.asarray(self.center, dtype=float) + d
        return ImageCoords(
            self.rows, self.cols, self.pitch, (float(c[0]), float(c[1]), float(c[2]))
        )
