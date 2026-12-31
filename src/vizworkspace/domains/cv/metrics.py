"""Segmentation overlap metrics, loss functions, error maps, and contours."""

from __future__ import annotations

import numpy as np


def _bool_pair(pred, target):
    p = np.asarray(pred, dtype=bool)
    t = np.asarray(target, dtype=bool)
    if p.shape != t.shape:
        raise ValueError(f"Shape mismatch: {p.shape} vs {t.shape}")
    return p, t


def iou_score(pred, target, *, smooth=0.0):
    """Binary Intersection over Union (Jaccard index) for 2D or 3D masks."""
    p, t = _bool_pair(pred, target)
    inter = float(np.logical_and(p, t).sum())
    union = float(np.logical_or(p, t).sum())
    if union == 0.0 and smooth == 0.0:
        return 1.0
    return (inter + smooth) / (union + smooth)


def dice_score(pred, target, *, smooth=0.0):
    """Binary Dice similarity coefficient (F1) for 2D or 3D masks."""
    p, t = _bool_pair(pred, target)
    inter = float(np.logical_and(p, t).sum())
    denom = float(p.sum() + t.sum())
    if denom == 0.0 and smooth == 0.0:
        return 1.0
    return (2.0 * inter + smooth) / (denom + smooth)


def soft_dice_loss(probs, target, *, smooth=1.0):
    """1 - soft Dice score for continuous probabilities in [0, 1]."""
    p = np.asarray(probs, dtype=float)
    t = np.asarray(target, dtype=float)
    if p.shape != t.shape:
        raise ValueError(f"Shape mismatch: {p.shape} vs {t.shape}")
    if np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("Probabilities must be in [0, 1]")
    inter = float((p * t).sum())
    denom = float(p.sum() + t.sum())
    return 1.0 - (2.0 * inter + smooth) / (denom + smooth)


def binary_cross_entropy(probs, target, *, eps=1e-7):
    """Mean binary cross-entropy loss with safe clipping."""
    p = np.clip(np.asarray(probs, dtype=float), eps, 1.0 - eps)
    t = np.asarray(target, dtype=float)
    if p.shape != t.shape:
        raise ValueError(f"Shape mismatch: {p.shape} vs {t.shape}")
    return float(-np.mean(t * np.log(p) + (1.0 - t) * np.log(1.0 - p)))


def confusion_regions(pred, target):
    """Classify each pixel/voxel into 0=TN, 1=TP, 2=FP, 3=FN."""
    p, t = _bool_pair(pred, target)
    out = np.zeros(p.shape, dtype=np.uint8)
    out[p & t] = 1  # TP
    out[p & ~t] = 2  # FP
    out[~p & t] = 3  # FN
    return out


def contour_mask(mask):
    """Return boolean inner boundary pixels for any 2D discrete label mask."""
    arr = np.asarray(mask)
    if arr.ndim != 2:
        raise ValueError("Expected a 2D mask for contour extraction")
    fg = arr != 0
    if not fg.any():
        return np.zeros_like(fg)
    padded = np.pad(arr, 1, mode="constant", constant_values=0)
    center = padded[1:-1, 1:-1]
    diff = (
        (padded[:-2, 1:-1] != center)
        | (padded[2:, 1:-1] != center)
        | (padded[1:-1, :-2] != center)
        | (padded[1:-1, 2:] != center)
    )
    return fg & diff


def class_balance(mask):
    """Return fraction of foreground vs background pixels/voxels."""
    arr = np.asarray(mask, dtype=bool)
    if arr.size == 0:
        raise ValueError("Empty mask")
    fg = int(arr.sum())
    total = int(arr.size)
    return {
        "foreground": fg,
        "background": total - fg,
        "total": total,
        "foreground_ratio": fg / total,
        "background_ratio": (total - fg) / total,
    }
