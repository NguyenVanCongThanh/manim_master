"""Perceptually clear color scales and WCAG contrast helpers."""

import numpy as np

# Compact RGB control points (0..1) keeping strong legibility in grayscale.
_SEQUENTIAL_STOPS = np.array(
    [
        [0.05, 0.08, 0.16],
        [0.14, 0.30, 0.48],
        [0.16, 0.57, 0.62],
        [0.52, 0.80, 0.58],
        [0.98, 0.94, 0.66],
    ],
    dtype=float,
)

# Cool negative -> neutral dark/slate -> warm positive (for kernels and gradients).
_DIVERGING_STOPS = np.array(
    [
        [0.24, 0.56, 0.96],
        [0.15, 0.25, 0.42],
        [0.09, 0.13, 0.21],
        [0.49, 0.26, 0.15],
        [0.99, 0.64, 0.24],
    ],
    dtype=float,
)


def _sample_stops(values, stops):
    t = np.clip(np.asarray(values, dtype=float), 0.0, 1.0)
    positions = np.linspace(0.0, 1.0, len(stops))
    channels = [np.interp(t, positions, stops[:, c]) for c in range(3)]
    return np.stack(channels, axis=-1)


def hex_to_rgb(hex_color):
    value = hex_color.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB color: {hex_color}")
    return tuple(int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    r, g, b = (round(float(np.clip(c, 0.0, 1.0)) * 255) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def relative_luminance(hex_color):
    def linearize(channel):
        return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4

    r, g, b = (linearize(c) for c in hex_to_rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg, bg):
    """WCAG 2.x contrast ratio in [1, 21] between two #RRGGBB colors."""
    la, lb = sorted((relative_luminance(fg), relative_luminance(bg)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def map_values(data, mode="gray", vmin=None, vmax=None):
    """Map a 2D array to uint8 RGB (H, W, 3).

    Supported modes:
    - "gray": linear grayscale in [vmin, vmax]
    - "sequential": low-to-high perceptual ramp
    - "diverging": symmetric around 0 in [-limit, +limit]
    """
    arr = np.asarray(data, dtype=float)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError("Expected a non-empty 2D array")
    if not np.isfinite(arr).all():
        raise ValueError("Array contains NaN or Inf values")

    if mode == "diverging":
        limit = (
            float(max(abs(arr.min()), abs(arr.max())))
            if vmin is None and vmax is None
            else float(max(abs(vmin or 0.0), abs(vmax or 0.0)))
        )
        if limit == 0:
            norm = np.full_like(arr, 0.5)
        else:
            norm = np.clip((arr + limit) / (2.0 * limit), 0.0, 1.0)
        rgb = _sample_stops(norm, _DIVERGING_STOPS)
    else:
        lo = float(arr.min()) if vmin is None else float(vmin)
        hi = float(arr.max()) if vmax is None else float(vmax)
        norm = np.zeros_like(arr) if hi <= lo else np.clip((arr - lo) / (hi - lo), 0.0, 1.0)
        if mode == "gray":
            rgb = np.repeat(norm[..., None], 3, axis=-1)
        elif mode == "sequential":
            rgb = _sample_stops(norm, _SEQUENTIAL_STOPS)
        else:
            raise ValueError(f"Unsupported colormap mode: {mode}")
    return np.clip(np.rint(rgb * 255.0), 0, 255).astype(np.uint8)
