"""Domain-agnostic operator choreography helpers (sliding windows, reductions)."""

from .sliding_window import (
    SlidingWindow3DSpec,
    SlidingWindowSpec,
    TransposeWindowSpec,
    output_shape,
    output_shape_3d,
    transpose_output_shape,
    window_positions,
    window_positions_3d,
)

__all__ = [
    "SlidingWindow3DSpec",
    "SlidingWindowSpec",
    "TransposeWindowSpec",
    "output_shape",
    "output_shape_3d",
    "transpose_output_shape",
    "window_positions",
    "window_positions_3d",
]
