"""Domain-agnostic operator choreography helpers (sliding windows, reductions)."""

from .sliding_window import SlidingWindowSpec, output_shape, window_positions

__all__ = ["SlidingWindowSpec", "output_shape", "window_positions"]
