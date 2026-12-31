"""Pure NumPy 3D CNN and U-Net reference operations (channel-first NCDHW/CDHW)."""

from __future__ import annotations

import numpy as np

from vizworkspace.components.operators.sliding_window import (
    SlidingWindow3DSpec,
    TransposeWindowSpec,
    indices,
    window_positions_3d,
)


def sobel_kernels_3d():
    """Return 3D separable Sobel-like derivative kernels (Gz, Gy, Gx) of shape (3, 3, 3)."""
    s = np.array([1.0, 2.0, 1.0])
    d = np.array([-1.0, 0.0, 1.0])
    gz = d[:, None, None] * s[None, :, None] * s[None, None, :]
    gy = s[:, None, None] * d[None, :, None] * s[None, None, :]
    gx = s[:, None, None] * s[None, :, None] * d[None, None, :]
    return gz, gy, gx


def apply_padding_3d(volume, padding=0, *, mode="constant", constant_value=0.0):
    arr = np.asarray(volume, dtype=float)
    if arr.ndim != 3:
        raise ValueError(f"Expected 3D volume, got shape {arr.shape}")
    if isinstance(padding, int) and not isinstance(padding, bool):
        pads = (padding, padding, padding)
    elif isinstance(padding, (tuple, list)) and len(padding) == 3:
        indices(*padding)
        pads = tuple(int(p) for p in padding)
    else:
        raise ValueError("padding must be a non-negative int or 3-tuple")
    if any(p < 0 for p in pads):
        raise ValueError("padding values must be >= 0")
    if pads == (0, 0, 0):
        return arr.copy()
    pad_width = tuple((p, p) for p in pads)
    if mode == "constant":
        return np.pad(arr, pad_width, mode="constant", constant_values=constant_value)
    return np.pad(arr, pad_width, mode=mode)


def _slide3d(volume, kernel, *, flip, stride, padding, dilation, pad_mode):
    arr = np.asarray(volume, dtype=float)
    k = np.asarray(kernel, dtype=float)
    if arr.ndim != 3 or k.ndim != 3:
        raise ValueError("Expected 3D volume and 3D kernel")
    spec = SlidingWindow3DSpec(arr.shape, k.shape, stride, padding, dilation)
    if not np.isfinite(arr).all() or not np.isfinite(k).all():
        raise ValueError("Expected finite volume and kernel weights")
    padded = apply_padding_3d(arr, spec.padding, mode=pad_mode)
    weights = np.flip(k) if flip else k
    out = np.empty(spec.out_shape, dtype=float)
    for pos in window_positions_3d(spec):
        out[pos] = np.sum(padded[spec.slices(*pos)] * weights)
    return out


def correlate3d(volume, kernel, *, stride=1, padding=0, dilation=1, pad_mode="constant"):
    """3D cross-correlation without flipping the kernel (matches PyTorch Conv3d)."""
    return _slide3d(
        volume,
        kernel,
        flip=False,
        stride=stride,
        padding=padding,
        dilation=dilation,
        pad_mode=pad_mode,
    )


def convolve3d(volume, kernel, *, stride=1, padding=0, dilation=1, pad_mode="constant"):
    """Mathematical 3D convolution (flips the kernel along all 3 axes first)."""
    return _slide3d(
        volume,
        kernel,
        flip=True,
        stride=stride,
        padding=padding,
        dilation=dilation,
        pad_mode=pad_mode,
    )


def conv3d_multi(tensor_cdhw, weights, bias=None, *, stride=1, padding=0, dilation=1):
    """Multi-channel 3D cross-correlation: (C_in, D, H, W) * (C_out, C_in, kD, kH, kW)."""
    x = np.asarray(tensor_cdhw, dtype=float)
    w = np.asarray(weights, dtype=float)
    if x.ndim != 4 or w.ndim != 5:
        raise ValueError("Expected (C_in, D, H, W) input and (C_out, C_in, kD, kH, kW) weights")
    if x.shape[0] != w.shape[1]:
        raise ValueError(f"Channel mismatch: input has {x.shape[0]}, weights expect {w.shape[1]}")
    spec = SlidingWindow3DSpec(x.shape[1:], w.shape[2:], stride, padding, dilation)
    c_out = w.shape[0]
    b = np.zeros(c_out, dtype=float) if bias is None else np.asarray(bias, dtype=float)
    if b.shape != (c_out,):
        raise ValueError(f"Bias shape {b.shape} must match ({c_out},)")
    out = np.zeros((c_out, *spec.out_shape), dtype=float)
    for co in range(c_out):
        acc = np.full(spec.out_shape, b[co], dtype=float)
        for ci in range(x.shape[0]):
            acc += correlate3d(x[ci], w[co, ci], stride=stride, padding=padding, dilation=dilation)
        out[co] = acc
    return out


def conv1x1_3d(tensor_cdhw, weights_oi, bias=None):
    """Pointwise 1x1x1 convolution mapping (C_in, D, H, W) -> (C_out, D, H, W)."""
    x = np.asarray(tensor_cdhw, dtype=float)
    w = np.asarray(weights_oi, dtype=float)
    if x.ndim != 4 or w.ndim != 2 or w.shape[1] != x.shape[0]:
        raise ValueError("Expected (C_in, D, H, W) input and (C_out, C_in) weights")
    out = np.tensordot(w, x, axes=([1], [0]))
    if bias is not None:
        b = np.asarray(bias, dtype=float)
        if b.shape != (w.shape[0],):
            raise ValueError(f"Bias shape {b.shape} must match ({w.shape[0]},)")
        out = out + b[:, None, None, None]
    return out


def _pool3d(volume, kernel_size, stride, mode):
    arr = np.asarray(volume, dtype=float)
    if arr.ndim == 3:
        spec = SlidingWindow3DSpec(arr.shape, _triple(kernel_size), stride=stride, padding=0)
        out = np.empty(spec.out_shape, dtype=float)
        for pos in window_positions_3d(spec):
            patch = arr[spec.slices(*pos)]
            out[pos] = patch.max() if mode == "max" else patch.mean()
        return out
    if arr.ndim == 4:
        return np.stack([_pool3d(arr[c], kernel_size, stride, mode) for c in range(arr.shape[0])])
    raise ValueError("Expected 3D (D, H, W) or 4D (C, D, H, W) array")


def _triple(val):
    if isinstance(val, int) and not isinstance(val, bool):
        return (val, val, val)
    if isinstance(val, (tuple, list)) and len(val) == 3:
        indices(*val)
        return tuple(int(v) for v in val)
    raise ValueError(f"Expected int or 3-tuple, got {val!r}")


def max_pool3d(volume, kernel_size=2, stride=2):
    """3D max pooling over (D, H, W) or (C, D, H, W)."""
    return _pool3d(volume, kernel_size, stride, "max")


def avg_pool3d(volume, kernel_size=2, stride=2):
    """3D average pooling over (D, H, W) or (C, D, H, W)."""
    return _pool3d(volume, kernel_size, stride, "avg")


def nearest_upsample3d(volume, scale_factor=2):
    """Nearest-neighbor 3D upsampling over (D, H, W) or (C, D, H, W)."""
    arr = np.asarray(volume, dtype=float)
    sd, sh, sw = _triple(scale_factor)
    if min(sd, sh, sw) <= 0:
        raise ValueError("scale_factor must be positive")
    if arr.ndim == 3:
        return np.repeat(np.repeat(np.repeat(arr, sd, axis=0), sh, axis=1), sw, axis=2)
    if arr.ndim == 4:
        return np.repeat(np.repeat(np.repeat(arr, sd, axis=1), sh, axis=2), sw, axis=3)
    raise ValueError("Expected 3D (D, H, W) or 4D (C, D, H, W) array")


def trilinear_upsample3d(volume, out_shape):
    """Align-corners-false trilinear 3D interpolation matching standard PyTorch behavior."""
    arr = np.asarray(volume, dtype=float)
    if arr.ndim == 4:
        return np.stack([trilinear_upsample3d(arr[c], out_shape) for c in range(arr.shape[0])])
    if arr.ndim != 3 or len(out_shape) != 3:
        raise ValueError("Expected 3D volume and 3-tuple out_shape")
    indices(*out_shape)
    if min(out_shape) <= 0:
        raise ValueError("out_shape dimensions must be positive")

    def sample_axis(n_in, n_out):
        coords = np.clip((np.arange(n_out) + 0.5) * (n_in / n_out) - 0.5, 0.0, n_in - 1.0)
        lo = np.floor(coords).astype(int)
        hi = np.minimum(lo + 1, n_in - 1)
        w = coords - lo
        return lo, hi, w

    zl, zh, wz = sample_axis(arr.shape[0], out_shape[0])
    yl, yh, wy = sample_axis(arr.shape[1], out_shape[1])
    xl, xh, wx = sample_axis(arr.shape[2], out_shape[2])

    c000 = arr[np.ix_(zl, yl, xl)]
    c001 = arr[np.ix_(zl, yl, xh)]
    c010 = arr[np.ix_(zl, yh, xl)]
    c011 = arr[np.ix_(zl, yh, xh)]
    c100 = arr[np.ix_(zh, yl, xl)]
    c101 = arr[np.ix_(zh, yl, xh)]
    c110 = arr[np.ix_(zh, yh, xl)]
    c111 = arr[np.ix_(zh, yh, xh)]

    wx3 = wx[None, None, :]
    wy3 = wy[None, :, None]
    wz3 = wz[:, None, None]

    c00 = c000 * (1.0 - wx3) + c001 * wx3
    c01 = c010 * (1.0 - wx3) + c011 * wx3
    c10 = c100 * (1.0 - wx3) + c101 * wx3
    c11 = c110 * (1.0 - wx3) + c111 * wx3
    c0 = c00 * (1.0 - wy3) + c01 * wy3
    c1 = c10 * (1.0 - wy3) + c11 * wy3
    return c0 * (1.0 - wz3) + c1 * wz3


def conv_transpose3d(volume, kernel, *, stride=2, padding=0, output_padding=0):
    """Single-channel 3D transposed convolution (no kernel flip, matches PyTorch)."""
    arr = np.asarray(volume, dtype=float)
    k = np.asarray(kernel, dtype=float)
    if arr.ndim != 3 or k.ndim != 3:
        raise ValueError("Expected 3D volume and 3D kernel")
    spec = TransposeWindowSpec(arr.shape, k.shape, stride, padding, output_padding)
    out = np.zeros(spec.out_shape, dtype=float)
    od, oh, ow = spec.out_shape
    kd, kh, kw = k.shape
    for pos in np.ndindex(arr.shape):
        bz, by, bx = spec.output_origin(*pos)
        val = arr[pos]
        for kz in range(kd):
            oz = bz + kz
            if not 0 <= oz < od:
                continue
            for ky in range(kh):
                oy = by + ky
                if not 0 <= oy < oh:
                    continue
                for kx in range(kw):
                    ox = bx + kx
                    if 0 <= ox < ow:
                        out[oz, oy, ox] += val * k[kz, ky, kx]
    return out


def center_crop_nd(tensor, target_spatial):
    """Center-crop spatial axes of a (..., D, H, W) or (..., H, W) tensor."""
    arr = np.asarray(tensor)
    ndim = len(target_spatial)
    if arr.ndim < ndim:
        raise ValueError("Target spatial rank exceeds tensor rank")
    slices = [slice(None)] * (arr.ndim - ndim)
    for src_n, dst_n in zip(arr.shape[-ndim:], target_spatial, strict=True):
        indices(dst_n)
        if dst_n <= 0 or dst_n > src_n:
            raise ValueError(f"Cannot center-crop axis size {src_n} to {dst_n}")
        start = (src_n - dst_n) // 2
        slices.append(slice(start, start + dst_n))
    return arr[tuple(slices)].copy()


def concat_channels(a, b, *, axis=0):
    """Concatenate two feature tensors along channel axis after validating spatial match."""
    arr_a = np.asarray(a)
    arr_b = np.asarray(b)
    if arr_a.ndim != arr_b.ndim:
        raise ValueError(f"Rank mismatch: {arr_a.ndim} vs {arr_b.ndim}")
    for i, (sa, sb) in enumerate(zip(arr_a.shape, arr_b.shape, strict=True)):
        if i != axis and sa != sb:
            raise ValueError(f"Spatial mismatch at axis {i}: {arr_a.shape} vs {arr_b.shape}")
    return np.concatenate([arr_a, arr_b], axis=axis)


def relu(x):
    return np.maximum(np.asarray(x, dtype=float), 0.0)


def sigmoid(x):
    arr = np.asarray(x, dtype=float)
    pos = arr >= 0
    out = np.empty_like(arr, dtype=float)
    out[pos] = 1.0 / (1.0 + np.exp(-arr[pos]))
    exp_x = np.exp(arr[~pos])
    out[~pos] = exp_x / (1.0 + exp_x)
    return out


def softmax(x, axis=0):
    arr = np.asarray(x, dtype=float)
    shifted = arr - np.max(arr, axis=axis, keepdims=True)
    ex = np.exp(shifted)
    return ex / np.sum(ex, axis=axis, keepdims=True)
