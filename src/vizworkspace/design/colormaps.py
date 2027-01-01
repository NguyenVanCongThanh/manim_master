"""Perceptually clear color scales and WCAG contrast helpers synced to Theme tokens."""

import numpy as np

from .theme import T

# Compact RGB control points (0..1) keeping strong legibility in grayscale on dark ground.
_SEQUENTIAL_STOPS = np.array(
    [
        [0.03, 0.05, 0.09],
        [0.14, 0.42, 0.56],  # 3B1B BLUE_E
        [0.35, 0.77, 0.87],  # 3B1B BLUE_C
        [0.51, 0.76, 0.40],  # 3B1B GREEN_C
        [0.97, 0.85, 0.44],  # 3B1B YELLOW_C
    ],
    dtype=float,
)

# Cool negative (3B1B BLUE) -> obsidian neutral -> warm positive (3B1B GOLD/RED).
_DIVERGING_STOPS = np.array(
    [
        [0.35, 0.77, 0.87],
        [0.14, 0.31, 0.44],
        [0.06, 0.08, 0.12],
        [0.48, 0.27, 0.14],
        [0.94, 0.67, 0.37],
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


def hex_to_rgb255(hex_color):
    return tuple(round(c * 255) for c in hex_to_rgb(hex_color))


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


# Categorical colors synced directly to the active Theme tokens (0 reserved for background).
DEFAULT_CLASS_PALETTE: dict[int, tuple[int, int, int]] = {
    0: hex_to_rgb255(T.bg),
    1: hex_to_rgb255(T.green),  # Liver / primary target
    2: hex_to_rgb255(T.purple),  # Spleen / secondary target
    3: hex_to_rgb255(T.blue),  # Kidney / tertiary target
    4: hex_to_rgb255(T.red),  # Aorta / vessel / lesion
    5: hex_to_rgb255(T.amber),  # Extra organ / bone
}


def _palette_rgb(value):
    if isinstance(value, str):
        return np.array(hex_to_rgb255(value), dtype=np.uint8)
    arr = np.asarray(value, dtype=int)
    if arr.shape != (3,) or arr.min() < 0 or arr.max() > 255:
        raise ValueError(f"Expected #RRGGBB or RGB triple in [0, 255], got {value!r}")
    return arr.astype(np.uint8)


def map_labels(labels, palette=None, *, background_color=None):
    """Map a 2D integer label array to a contiguous uint8 RGB image."""
    arr = np.asarray(labels)
    if arr.ndim != 2 or arr.size == 0:
        raise ValueError("Expected a non-empty 2D integer label array")
    if arr.dtype.kind not in ("i", "u", "b"):
        raise ValueError("Expected integer or boolean label array")
    ids = arr.astype(int)
    lut = DEFAULT_CLASS_PALETTE if palette is None else palette
    bg = _palette_rgb(
        background_color if background_color is not None else lut.get(0, hex_to_rgb255(T.bg))
    )
    out = np.broadcast_to(bg, (*ids.shape, 3)).copy()
    for cls_id in np.unique(ids):
        if cls_id == 0 and background_color is not None:
            continue
        if int(cls_id) not in lut:
            raise KeyError(f"Missing color for label id {int(cls_id)}")
        out[ids == cls_id] = _palette_rgb(lut[int(cls_id)])
    return np.ascontiguousarray(out, dtype=np.uint8)


def blend_overlay(base_rgb, mask, palette=None, *, alpha=0.45, ignore_zero=True):
    """Alpha-blend discrete class masks onto a uint8 (H, W, 3) base image."""
    base = np.asarray(base_rgb, dtype=float)
    labels = np.asarray(mask)
    if base.ndim != 3 or base.shape[2] != 3:
        raise ValueError(f"Expected (H, W, 3) base image, got {base.shape}")
    if labels.shape != base.shape[:2]:
        raise ValueError(f"Mask shape {labels.shape} does not match image {base.shape[:2]}")
    if labels.dtype.kind not in ("i", "u", "b"):
        raise ValueError("Expected integer or boolean mask")
    if not (0.0 <= alpha <= 1.0):
        raise ValueError("alpha must be in [0, 1]")
    lut = DEFAULT_CLASS_PALETTE if palette is None else palette
    out = base.copy()
    ids = labels.astype(int)
    for cls_id in np.unique(ids):
        cid = int(cls_id)
        if ignore_zero and cid == 0:
            continue
        if cid not in lut:
            raise KeyError(f"Missing color for label id {cid}")
        color = _palette_rgb(lut[cid]).astype(float)
        sel = ids == cid
        out[sel] = (1.0 - alpha) * out[sel] + alpha * color
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)
