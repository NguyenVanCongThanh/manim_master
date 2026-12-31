"""Rigid indexed sheets for small, discrete tensors."""

import numpy as np
from manim import OUT, VGroup

from .grid import IndexedGrid


class TensorStack(VGroup):
    def __init__(self, values, colors, spacing=0.4, pitch=0.95):
        if (
            len(values.shape) != 3
            or 0 in values.shape
            or len(colors) != len(values)
            or spacing <= 0
        ):
            raise ValueError("Expected one color per plane and a positive spacing")
        super().__init__()
        for index, (data, color) in enumerate(zip(values, colors, strict=True)):
            plane = IndexedGrid(data, pitch=pitch, size=34, brackets=False)
            for slot in plane.slots:
                slot.scale(0.95).set_fill(color, opacity=1).set_stroke(width=0)
            plane.rows.set_color("#091321").shift(0.015 * OUT)
            self.add(plane.shift(OUT * (len(values) / 2 - 0.5 - index) * spacing))

    def separate(self, distance):
        """Translate about the stack center without changing any cell dimensions."""
        return [
            p.animate.shift(OUT * (len(self) / 2 - 0.5 - i) * distance) for i, p in enumerate(self)
        ]

    def depth_order(self, camera_position):
        """Return plane indices ordered back-to-front relative to a 3D camera position."""
        cam = np.asarray(camera_position, dtype=float)
        return sorted(
            range(len(self)),
            key=lambda i: float(np.linalg.norm(self[i].get_center() - cam)),
            reverse=True,
        )
