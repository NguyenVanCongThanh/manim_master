"""Pure NumPy reference operations and deterministic test images for CV lessons.

Explicitly distinguishes deep-learning cross-correlation (`correlate2d`, no flip)
from mathematical convolution (`convolve2d`, kernel rotated 180 degrees).
"""

import numpy as np

from vizworkspace.components.operators import SlidingWindowSpec, window_positions
from vizworkspace.components.operators.sliding_window import indices


def sobel_kernels():
    """Return classic horizontal (Gx) and vertical (Gy) Sobel kernels."""
    gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=float)
    gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=float)
    return gx, gy


def apply_padding(image, padding=0, *, mode="constant", constant_value=0.0):
    arr = np.asarray(image, dtype=float)
    if arr.ndim != 2:
        raise ValueError("Expected a 2D image array")
    indices(padding)
    if padding < 0:
        raise ValueError("padding must be >= 0")
    if padding == 0:
        return arr.copy()
    if mode == "constant":
        return np.pad(arr, padding, mode="constant", constant_values=constant_value)
    return np.pad(arr, padding, mode=mode)


def _slide(image, kernel, *, flip, stride, padding, dilation, pad_mode):
    arr = np.asarray(image, dtype=float)
    k = np.asarray(kernel, dtype=float)
    if arr.ndim != 2 or k.ndim != 2:
        raise ValueError("Expected 2D image and 2D kernel")
    spec = SlidingWindowSpec(arr.shape, k.shape, stride, padding, dilation)
    if not np.isfinite(arr).all() or not np.isfinite(k).all():
        raise ValueError("Expected finite image and weights")
    padded = apply_padding(arr, padding, mode=pad_mode)
    weights = np.flip(k) if flip else k
    out = np.empty(spec.out_shape)
    for pos in window_positions(spec):
        out[pos] = np.sum(padded[spec.slices(*pos)] * weights)
    return out


def correlate2d(image, kernel, *, stride=1, padding=0, dilation=1, pad_mode="constant"):
    """2D cross-correlation without flipping the kernel (matches PyTorch Conv2d)."""
    return _slide(
        image,
        kernel,
        flip=False,
        stride=stride,
        padding=padding,
        dilation=dilation,
        pad_mode=pad_mode,
    )


def convolve2d(image, kernel, *, stride=1, padding=0, dilation=1, pad_mode="constant"):
    """Mathematical 2D convolution (flips the kernel by 180 degrees first)."""
    return _slide(
        image,
        kernel,
        flip=True,
        stride=stride,
        padding=padding,
        dilation=dilation,
        pad_mode=pad_mode,
    )


def sample_edge_image(size=12):
    """Deterministic grayscale image with a crisp vertical and step edge.

    Returns integer intensities in {0, 1, ..., 9} scaled cleanly if desired so
    human viewers can verify arithmetic mentally during slow demonstrations.
    """
    if size < 6:
        raise ValueError("Expected size >= 6")
    img = np.full((size, size), 1, dtype=int)
    mid = size // 2
    img[:, mid:] = 8
    # Small bright block on the left adds a horizontal edge feature too.
    img[2 : max(4, size // 2 - 1), 1 : max(3, mid - 1)] = 6
    # Subtle soft transition pixel near the lower edge for contrast diversity.
    img[size - 3 : size - 1, mid - 1] = 4
    return img
