"""Painter order for separated planes along a viewing direction."""

import numpy as np


def depth_order(planes, camera_position, look_at=None):
    eye = np.asarray(camera_position, dtype=float)
    target = planes.get_center() if look_at is None else np.asarray(look_at, dtype=float)
    direction = target - eye
    if direction.shape != (3,) or not np.isfinite(direction).all() or not np.linalg.norm(direction):
        raise ValueError("Expected a nonzero viewing direction")
    return sorted(
        range(len(planes)),
        key=lambda i: float((planes[i].get_center() - eye) @ direction),
        reverse=True,
    )
