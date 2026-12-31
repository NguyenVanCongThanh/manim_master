"""Pure NumPy reference operations and deterministic test images for CV lessons.

Explicitly distinguishes deep-learning cross-correlation (`correlate2d`, no flip)
from mathematical convolution (`convolve2d`, kernel rotated 180 degrees).
"""

import numpy as np


def sobel_kernels():
    """Return classic horizontal (Gx) and vertical (Gy) Sobel kernels."""
    gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=float)
    gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=float)
    return gx, gy


def apply_padding(image, padding=0, *, mode="constant", constant_value=0.0):
    arr = np.asarray(image, dtype=float)
    if arr.ndim != 2:
        raise ValueError("Expected a 2D image array")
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
    if min(stride, dilation) <= 0 or padding < 0:
        raise ValueError("stride and dilation must be positive; padding >= 0")
    eff_k = np.rot90(k, 2) if flip else k
    padded = apply_padding(arr, padding, mode=pad_mode)
    kh, kw = eff_k.shape
    eff_h = (kh - 1) * dilation + 1
    eff_w = (kw - 1) * dilation + 1
    oh = (padded.shape[0] - eff_h) // stride + 1
    ow = (padded.shape[1] - eff_w) // stride + 1
    if oh <= 0 or ow <= 0:
        raise ValueError("Kernel exceeds padded image dimensions")
    out = np.zeros((oh, ow), dtype=float)
    for r in range(oh):
        for c in range(ow):
            patch = padded[
                r * stride : r * stride + eff_h : dilation,
                c * stride : c * stride + eff_w : dilation,
            ]
            out[r, c] = float(np.sum(patch * eff_k))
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
