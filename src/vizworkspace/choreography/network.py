"""Reusable choreography helpers for neural-network architectures and skip routes."""

from __future__ import annotations

import numpy as np
from manim import (
    LEFT,
    RIGHT,
    Arrow,
    DashedVMobject,
    ReplacementTransform,
    TransformFromCopy,
    VMobject,
)

from vizworkspace.design.theme import T


def route_skip_arc(src, dst, *, color=T.green, stroke_width=3.0, dashed=False, arc_height=0.0):
    """Build a crisp horizontal (or gently arched) arrow from encoder block to decoder."""
    start = src.cuboid.get_right() + RIGHT * 0.08 if hasattr(src, "cuboid") else src.get_right()
    end = dst.cuboid.get_left() + LEFT * 0.08 if hasattr(dst, "cuboid") else dst.get_left()
    if abs(arc_height) < 1e-6:
        base = Arrow(
            start,
            end,
            buff=0.0,
            color=color,
            stroke_width=stroke_width,
            max_tip_length_to_length_ratio=0.12,
        )
        return DashedVMobject(base, num_dashes=16) if dashed else base
    mid = (start + end) / 2.0 + np.array([0.0, arc_height, 0.0])
    curve = VMobject(color=color, stroke_width=stroke_width)
    curve.set_points_smoothly([start, mid, end])
    return DashedVMobject(curve, num_dashes=20) if dashed else curve


def copy_along_skip(src_block, dst_block, *, path_arc=-0.12):
    """Keep encoder features intact while carrying a copy across the skip connection."""
    src = src_block.cuboid if hasattr(src_block, "cuboid") else src_block
    dst = dst_block.cuboid if hasattr(dst_block, "cuboid") else dst_block
    return TransformFromCopy(src, dst, path_arc=path_arc)


def expand_feature_map(src_block, dst_block):
    """Transform a coarse feature block into a higher-resolution decoder block."""
    src = src_block.cuboid if hasattr(src_block, "cuboid") else src_block
    dst = dst_block.cuboid if hasattr(dst_block, "cuboid") else dst_block
    return ReplacementTransform(src.copy(), dst)
