"""Pure geometry and index math for 2D sliding-window operators.

Reusable across Computer Vision (conv/pool), DSP (2D filters), and spatial grids.
"""

from dataclasses import dataclass
from numbers import Integral


def indices(*values):
    if any(isinstance(x, bool) or not isinstance(x, Integral) for x in values):
        raise ValueError("Expected integer indices or dimensions")


def output_shape(input_shape, kernel_shape, *, stride=1, padding=0, dilation=1):
    """Return exact (out_h, out_w) for valid integer stride, padding, and dilation."""
    h, w = input_shape
    kh, kw = kernel_shape
    indices(h, w, kh, kw, stride, padding, dilation)
    if min(h, w, kh, kw, stride, dilation) <= 0 or padding < 0:
        raise ValueError("Dimensions, stride and dilation must be positive; padding >= 0")
    eff_h = (kh - 1) * dilation + 1
    eff_w = (kw - 1) * dilation + 1
    oh = (h + 2 * padding - eff_h) // stride + 1
    ow = (w + 2 * padding - eff_w) // stride + 1
    if oh <= 0 or ow <= 0:
        raise ValueError("Kernel with current stride/dilation exceeds padded input")
    return (oh, ow)


@dataclass(frozen=True)
class SlidingWindowSpec:
    """Single source of truth tying output index (out_r, out_c) to input taps."""

    input_shape: tuple[int, int]
    kernel_shape: tuple[int, int]
    stride: int = 1
    padding: int = 0
    dilation: int = 1

    def __post_init__(self):
        # Validate immediately so bad shapes never reach scene code.
        _ = self.out_shape

    @property
    def out_shape(self):
        return output_shape(
            self.input_shape,
            self.kernel_shape,
            stride=self.stride,
            padding=self.padding,
            dilation=self.dilation,
        )

    @property
    def effective_shape(self):
        return tuple((n - 1) * self.dilation + 1 for n in self.kernel_shape)

    def origin(self, out_r, out_c):
        return tuple(i - self.padding for i in self.top_left_padded(out_r, out_c))

    def slices(self, out_r, out_c):
        """Sample the padded input, including gaps between dilated taps."""
        return tuple(
            slice(i, i + n, self.dilation)
            for i, n in zip(self.top_left_padded(out_r, out_c), self.effective_shape, strict=True)
        )

    def taps(self, out_r, out_c):
        """Return list of ((in_r, in_c), (kr, kc), is_padding) for one output cell."""
        indices(out_r, out_c)
        oh, ow = self.out_shape
        if not (0 <= out_r < oh and 0 <= out_c < ow):
            raise IndexError(f"Output index {(out_r, out_c)} outside {(oh, ow)}")
        ih, iw = self.input_shape
        kh, kw = self.kernel_shape
        base_r, base_c = self.origin(out_r, out_c)
        entries = []
        for kr in range(kh):
            for kc in range(kw):
                ir = base_r + kr * self.dilation
                ic = base_c + kc * self.dilation
                padded = not (0 <= ir < ih and 0 <= ic < iw)
                entries.append(((ir, ic), (kr, kc), padded))
        return entries

    def top_left_padded(self, out_r, out_c):
        """Return (row, col) of the window's top-left cell inside the padded grid."""
        indices(out_r, out_c)
        oh, ow = self.out_shape
        if not (0 <= out_r < oh and 0 <= out_c < ow):
            raise IndexError(f"Output index {(out_r, out_c)} outside {(oh, ow)}")
        return (out_r * self.stride, out_c * self.stride)


def window_positions(spec):
    """Yield every (out_r, out_c) in row-major order."""
    oh, ow = spec.out_shape
    for r in range(oh):
        for c in range(ow):
            yield (r, c)


def _as_tuple(val, ndim, name):
    if isinstance(val, Integral) and not isinstance(val, bool):
        return (int(val),) * ndim
    if isinstance(val, (tuple, list)) and len(val) == ndim:
        indices(*val)
        return tuple(int(x) for x in val)
    raise ValueError(f"Expected int or {ndim}-tuple for {name}, got {val!r}")


def output_shape_3d(input_shape, kernel_shape, *, stride=1, padding=0, dilation=1):
    """Return exact (out_d, out_h, out_w) for 3D integer stride, padding, and dilation."""
    if len(input_shape) != 3 or len(kernel_shape) != 3:
        raise ValueError("Expected 3-tuples for input_shape and kernel_shape")
    indices(*input_shape, *kernel_shape)
    strides = _as_tuple(stride, 3, "stride")
    pads = _as_tuple(padding, 3, "padding")
    dils = _as_tuple(dilation, 3, "dilation")
    out = []
    for n, k, s, p, d in zip(input_shape, kernel_shape, strides, pads, dils, strict=True):
        if min(n, k, s, d) <= 0 or p < 0:
            raise ValueError("Dimensions, stride and dilation must be positive; padding >= 0")
        eff = (k - 1) * d + 1
        o = (n + 2 * p - eff) // s + 1
        if o <= 0:
            raise ValueError("Kernel with current stride/dilation exceeds padded 3D input")
        out.append(o)
    return tuple(out)


@dataclass(frozen=True)
class SlidingWindow3DSpec:
    """Single source of truth mapping 3D output (z, y, x) to input voxel taps."""

    input_shape: tuple[int, int, int]
    kernel_shape: tuple[int, int, int]
    stride: int | tuple[int, int, int] = 1
    padding: int | tuple[int, int, int] = 0
    dilation: int | tuple[int, int, int] = 1

    def __post_init__(self):
        object.__setattr__(self, "stride", _as_tuple(self.stride, 3, "stride"))
        object.__setattr__(self, "padding", _as_tuple(self.padding, 3, "padding"))
        object.__setattr__(self, "dilation", _as_tuple(self.dilation, 3, "dilation"))
        _ = self.out_shape

    @property
    def out_shape(self):
        return output_shape_3d(
            self.input_shape,
            self.kernel_shape,
            stride=self.stride,
            padding=self.padding,
            dilation=self.dilation,
        )

    @property
    def effective_shape(self):
        return tuple((k - 1) * d + 1 for k, d in zip(self.kernel_shape, self.dilation, strict=True))

    def top_left_padded(self, out_z, out_y, out_x):
        indices(out_z, out_y, out_x)
        od, oh, ow = self.out_shape
        if not (0 <= out_z < od and 0 <= out_y < oh and 0 <= out_x < ow):
            raise IndexError(f"Output index {(out_z, out_y, out_x)} outside {self.out_shape}")
        return tuple(o * s for o, s in zip((out_z, out_y, out_x), self.stride, strict=True))

    def origin(self, out_z, out_y, out_x):
        return tuple(
            i - p
            for i, p in zip(self.top_left_padded(out_z, out_y, out_x), self.padding, strict=True)
        )

    def slices(self, out_z, out_y, out_x):
        return tuple(
            slice(i, i + n, d)
            for i, n, d in zip(
                self.top_left_padded(out_z, out_y, out_x),
                self.effective_shape,
                self.dilation,
                strict=True,
            )
        )

    def taps(self, out_z, out_y, out_x):
        """Return list of ((in_z, in_y, in_x), (kz, ky, kx), is_padding) for one voxel."""
        base = self.origin(out_z, out_y, out_x)
        kd, kh, kw = self.kernel_shape
        id_, ih, iw = self.input_shape
        entries = []
        for kz in range(kd):
            for ky in range(kh):
                for kx in range(kw):
                    iz = base[0] + kz * self.dilation[0]
                    iy = base[1] + ky * self.dilation[1]
                    ix = base[2] + kx * self.dilation[2]
                    padded = not (0 <= iz < id_ and 0 <= iy < ih and 0 <= ix < iw)
                    entries.append(((iz, iy, ix), (kz, ky, kx), padded))
        return entries


def window_positions_3d(spec):
    """Yield every (out_z, out_y, out_x) in slice-major order."""
    od, oh, ow = spec.out_shape
    for z in range(od):
        for y in range(oh):
            for x in range(ow):
                yield (z, y, x)


def transpose_output_shape(input_shape, kernel_shape, *, stride=1, padding=0, output_padding=0):
    """Compute exact output shape of an N-D transposed convolution."""
    ndim = len(input_shape)
    if ndim not in (2, 3) or len(kernel_shape) != ndim:
        raise ValueError("Expected matching 2D or 3D shapes")
    indices(*input_shape, *kernel_shape)
    strides = _as_tuple(stride, ndim, "stride")
    pads = _as_tuple(padding, ndim, "padding")
    opads = _as_tuple(output_padding, ndim, "output_padding")
    out = []
    for n, k, s, p, op in zip(input_shape, kernel_shape, strides, pads, opads, strict=True):
        if min(n, k, s) <= 0 or min(p, op) < 0 or op >= s:
            raise ValueError("Invalid transposed-conv geometry parameters")
        o = (n - 1) * s - 2 * p + k + op
        if o <= 0:
            raise ValueError("Transposed convolution output dimension must be positive")
        out.append(o)
    return tuple(out)


@dataclass(frozen=True)
class TransposeWindowSpec:
    """Geometry mapping each input element to its scattered kernel footprint (2D or 3D)."""

    input_shape: tuple[int, ...]
    kernel_shape: tuple[int, ...]
    stride: int | tuple[int, ...] = 2
    padding: int | tuple[int, ...] = 0
    output_padding: int | tuple[int, ...] = 0

    def __post_init__(self):
        ndim = len(self.input_shape)
        if ndim not in (2, 3):
            raise ValueError("Expected 2D or 3D input_shape")
        object.__setattr__(self, "stride", _as_tuple(self.stride, ndim, "stride"))
        object.__setattr__(self, "padding", _as_tuple(self.padding, ndim, "padding"))
        object.__setattr__(
            self, "output_padding", _as_tuple(self.output_padding, ndim, "output_padding")
        )
        _ = self.out_shape

    @property
    def out_shape(self):
        return transpose_output_shape(
            self.input_shape,
            self.kernel_shape,
            stride=self.stride,
            padding=self.padding,
            output_padding=self.output_padding,
        )

    def output_origin(self, *in_idx):
        if len(in_idx) != len(self.input_shape):
            raise ValueError("Index rank must match input_shape")
        indices(*in_idx)
        for i, lim in zip(in_idx, self.input_shape, strict=True):
            if not 0 <= i < lim:
                raise IndexError(f"Input index {in_idx} outside {self.input_shape}")
        return tuple(i * s - p for i, s, p in zip(in_idx, self.stride, self.padding, strict=True))

    def overlap_map(self):
        """Return an array counting how many input kernels write to each output voxel."""
        import numpy as np

        counts = np.zeros(self.out_shape, dtype=int)
        for idx in np.ndindex(self.input_shape):
            base = self.output_origin(*idx)
            slices = []
            valid = True
            for b, k, lim in zip(base, self.kernel_shape, self.out_shape, strict=True):
                lo, hi = max(0, b), min(lim, b + k)
                if lo >= hi:
                    valid = False
                    break
                slices.append(slice(lo, hi))
            if valid:
                counts[tuple(slices)] += 1
        return counts
