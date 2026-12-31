"""Pure deterministic math backing `projects/conv2d-edge-detection`."""

import numpy as np

from vizworkspace.components.cv import convolve2d, correlate2d, sample_edge_image, sobel_kernels
from vizworkspace.components.operators import SlidingWindowSpec

IMAGE = sample_edge_image(10)
GX, GY = sobel_kernels()
SPEC = SlidingWindowSpec(IMAGE.shape, GX.shape, stride=1, padding=0, dilation=1)
OUTPUT = correlate2d(IMAGE, GX)
CONV_OUTPUT = convolve2d(IMAGE, GX)

FEATURED = [
    (4, 4),  # Rising vertical wall edge -> +28
    (4, 6),  # Flat bright interior -> 0
    (2, 2),  # Falling right edge of small block -> -20
]


def step_detail(out_r, out_c):
    """Return exact patch, kernel products, column sums, and total for one cell."""
    oh, ow = SPEC.out_shape
    if not (0 <= out_r < oh and 0 <= out_c < ow):
        raise IndexError((out_r, out_c))
    patch = IMAGE[out_r : out_r + 3, out_c : out_c + 3].astype(int)
    products = (patch * GX.astype(int)).astype(int)
    col_sums = [int(products[:, c].sum()) for c in range(3)]
    total = int(products.sum())
    assert total == round(OUTPUT[out_r, out_c])
    return {
        "patch": patch,
        "products": products,
        "col_sums": col_sums,
        "total": total,
    }


def partial_map(filled_positions):
    """Return an 8x8 map containing only the requested positions (others = 0)."""
    canvas = np.zeros(SPEC.out_shape, dtype=float)
    for r, c in filled_positions:
        canvas[r, c] = OUTPUT[r, c]
    return canvas


def verify_reference():
    """Verify OUTPUT against an explicit triple-loop cross-correlation."""
    oh, ow = SPEC.out_shape
    for r in range(oh):
        for c in range(ow):
            acc = 0.0
            for kr in range(3):
                for kc in range(3):
                    acc += float(IMAGE[r + kr, c + kc]) * float(GX[kr, kc])
            assert acc == float(OUTPUT[r, c])
            assert -acc == float(CONV_OUTPUT[r, c])
    assert step_detail(4, 4)["total"] == 28
    assert step_detail(4, 6)["total"] == 0
    assert step_detail(2, 2)["total"] == -15
    return True


if __name__ == "__main__":
    verify_reference()
    print("Verified conv2d-edge-detection fixtures:", SPEC.out_shape, OUTPUT.min(), OUTPUT.max())
