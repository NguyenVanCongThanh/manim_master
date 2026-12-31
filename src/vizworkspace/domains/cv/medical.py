"""Pure NumPy utilities for 3D medical CT volumes, HU windowing, and slicing."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from vizworkspace.components.operators.sliding_window import indices
from vizworkspace.core.paths import ROOT


@dataclass(frozen=True)
class CTWindow:
    name: str
    center: float
    width: float

    @property
    def low(self) -> float:
        return self.center - self.width / 2.0

    @property
    def high(self) -> float:
        return self.center + self.width / 2.0


CT_WINDOWS: dict[str, CTWindow] = {
    "soft_tissue": CTWindow("Soft tissue", center=40.0, width=400.0),
    "liver": CTWindow("Liver", center=45.0, width=160.0),
    "abdomen": CTWindow("Abdomen", center=45.0, width=320.0),
    "lung": CTWindow("Lung", center=-600.0, width=1500.0),
    "bone": CTWindow("Bone", center=400.0, width=1800.0),
}


def window_hu(values, center=45.0, width=320.0):
    """Map Hounsfield Units (HU) into normalized [0, 1] display intensity."""
    if isinstance(center, str):
        preset = CT_WINDOWS[center]
        center, width = preset.center, preset.width
    if not np.isfinite(center) or not np.isfinite(width) or width <= 0:
        raise ValueError("Expected finite window center and positive width")
    arr = np.asarray(values, dtype=float)
    if not np.isfinite(arr).all():
        raise ValueError("HU array contains NaN or Inf values")
    lo = center - width / 2.0
    return np.clip((arr - lo) / width, 0.0, 1.0)


def extract_slice(volume, axis, index):
    """Extract a 2D slice along axis 0 (axial/Z), 1 (coronal/Y), or 2 (sagittal/X)."""
    arr = np.asarray(volume)
    if arr.ndim != 3:
        raise ValueError(f"Expected 3D (D, H, W) volume, got shape {arr.shape}")
    indices(axis, index)
    if axis not in (0, 1, 2):
        raise ValueError("axis must be 0 (axial), 1 (coronal), or 2 (sagittal)")
    if not 0 <= index < arr.shape[axis]:
        raise IndexError(f"Slice index {index} outside axis {axis} size {arr.shape[axis]}")
    if axis == 0:
        return arr[index, :, :]
    if axis == 1:
        # Superior at top when displaying coronal slices from Z (inferior -> superior).
        return arr[::-1, index, :]
    return arr[::-1, :, index]


def extract_multiplanar(volume, z, y, x):
    """Return {'axial', 'coronal', 'sagittal'} 2D views intersecting at (z, y, x)."""
    return {
        "axial": extract_slice(volume, 0, z),
        "coronal": extract_slice(volume, 1, y),
        "sagittal": extract_slice(volume, 2, x),
    }


def synthetic_ct_phantom(shape=(8, 12, 12)):
    """Generate a deterministic toy 3D abdominal phantom (HU values + binary organ mask)."""
    d, h, w = shape
    indices(d, h, w)
    if min(d, h, w) < 4:
        raise ValueError("Phantom dimensions must be >= 4")
    zz, yy, xx = np.indices((d, h, w), dtype=float)
    nz = (zz - (d - 1) / 2.0) / max(1.0, d / 2.0)
    ny = (yy - (h - 1) / 2.0) / max(1.0, h / 2.0)
    nx = (xx - (w - 1) / 2.0) / max(1.0, w / 2.0)

    vol = np.full((d, h, w), -950.0, dtype=np.float32)  # Air background
    body = (nx / 0.85) ** 2 + (ny / 0.78) ** 2 <= 1.0
    vol[body] = -80.0  # Adipose / soft background
    spine = (nx / 0.16) ** 2 + ((ny - 0.50) / 0.16) ** 2 <= 1.0
    vol[spine] = 650.0  # Bone
    organ = ((nx + 0.25) / 0.34) ** 2 + ((ny + 0.08) / 0.32) ** 2 + (nz / 0.75) ** 2 <= 1.0
    vol[organ] = 55.0  # Liver-like soft tissue
    mask = organ.astype(np.uint8)
    return vol, mask


def load_ct_sample(path: str | Path | None = None) -> dict[str, np.ndarray]:
    """Load the preprocessed real 3D abdominal CT bundle from assets/ct-sample."""
    npz_path = Path(path) if path is not None else ROOT / "assets" / "ct-sample" / "abdomen_ct.npz"
    if not npz_path.is_file():
        raise FileNotFoundError(
            f"Missing CT sample bundle at {npz_path}. Run tools/prepare_ct_sample.py first."
        )
    with np.load(npz_path) as data:
        return {key: data[key].copy() for key in data.files}
