"""Pure geometry and index math for 2D sliding-window operators.

Reusable across Computer Vision (conv/pool), DSP (2D filters), and spatial grids.
"""

from dataclasses import dataclass


def output_shape(input_shape, kernel_shape, *, stride=1, padding=0, dilation=1):
    """Return exact (out_h, out_w) for valid integer stride, padding, and dilation."""
    h, w = input_shape
    kh, kw = kernel_shape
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

    def taps(self, out_r, out_c):
        """Return list of ((in_r, in_c), (kr, kc), is_padding) for one output cell."""
        oh, ow = self.out_shape
        if not (0 <= out_r < oh and 0 <= out_c < ow):
            raise IndexError(f"Output index {(out_r, out_c)} outside {(oh, ow)}")
        ih, iw = self.input_shape
        kh, kw = self.kernel_shape
        base_r = out_r * self.stride - self.padding
        base_c = out_c * self.stride - self.padding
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
