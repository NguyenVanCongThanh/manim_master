"""True 3D volumetric tensor prisms and dynamic Encoder-Decoder U-Net architecture."""

from __future__ import annotations

import numpy as np
from manim import (
    AnimationGroup,
    CubicBezier,
    Prism,
    VGroup,
)

from vizworkspace.design.theme import T, Theme


class PrismBlock3D(VGroup):
    """True Manim 3D tensor slab (`X`=channels, `Y`=height `H`, `Z`=depth `D`).

    Works inside `ThreeDScene` under both Cairo and OpenGL renderers. Uses unified
    theme strokes so every edge stays razor sharp during camera orbits.
    """

    def __init__(
        self,
        width: float,
        height: float,
        depth: float,
        *,
        color: str,
        opacity: float = 0.90,
        stroke_color: str | None = None,
        stroke_width: float | None = None,
        theme: Theme = T,
    ):
        super().__init__()
        self.body_width = float(width)
        self.body_height = float(height)
        self.body_depth = float(depth)
        self.base_color = color
        self.theme = theme
        edge_color = theme.border_dark if stroke_color is None else stroke_color
        edge_width = theme.strokes.thin if stroke_width is None else stroke_width
        self.prism = Prism(dimensions=[self.body_width, self.body_height, self.body_depth])
        self.prism.set_fill(color, opacity=opacity)
        self.prism.set_stroke(edge_color, width=edge_width, opacity=0.95)
        self.add(self.prism)

    def animate_focus(
        self,
        active: bool = True,
        *,
        active_opacity: float = 0.94,
        dim_opacity: float = 0.14,
        active_stroke: str | None = None,
    ):
        """Return smooth opacity/stroke highlight animation (never instantaneous snap)."""
        op = active_opacity if active else dim_opacity
        stroke_c = (
            (self.theme.border_dark if active_stroke is None else active_stroke)
            if active
            else self.theme.border_subtle
        )
        return self.prism.animate.set_fill(opacity=op).set_stroke(
            color=stroke_c, opacity=0.95 if active else 0.25
        )


def volume_dims_from_shape(
    channels: int,
    d: int,
    h: int,
    w: int | None = None,
    *,
    min_c: float = 0.24,
    max_c: float = 0.92,
    min_h: float = 0.56,
    max_h: float = 1.65,
    min_d: float = 0.34,
    max_d: float = 1.50,
) -> tuple[float, float, float]:
    """Map `(C, D, H, W)` monotonically to 3D prism `(X=C, Y=H, Z=D)` dimensions."""
    hw = h if w is None else max(h, w)
    cx = min_c + (max_c - min_c) * min(1.0, np.log2(max(channels, 1)) / 8.5)
    sy = min_h + (max_h - min_h) * min(1.0, np.sqrt(max(hw, 1)) / 8.0)
    sz = min_d + (max_d - min_d) * min(1.0, np.sqrt(max(d, 1)) / 4.0)
    return float(cx), float(sy), float(sz)


def _curved_bridge(
    start: np.ndarray,
    end: np.ndarray,
    *,
    lift_y: float = 0.0,
    bow_z: float = 0.0,
    color: str,
    stroke_width: float,
) -> CubicBezier:
    delta = end - start
    c1 = start + delta * 0.28 + np.array([0.0, lift_y, bow_z])
    c2 = start + delta * 0.72 + np.array([0.0, lift_y, bow_z])
    return CubicBezier(start, c1, c2, end, color=color, stroke_width=stroke_width)


class UNet3D(VGroup):
    """True 3D symmetric Encoder–Bottleneck–Decoder U-Net for `ThreeDScene`."""

    def __init__(
        self,
        stages,
        bottleneck,
        *,
        x_step: float = 1.72,
        y_step: float = 1.05,
        theme: Theme = T,
    ):
        super().__init__()
        if len(stages) < 2:
            raise ValueError("Expected at least 2 encoder/decoder stages")
        self.stages = list(stages)
        self.bottleneck_spec = bottleneck
        self.n_levels = len(stages)
        self.theme = theme
        self.blocks: dict[str, PrismBlock3D] = {}
        self.encoder_group = VGroup()
        self.decoder_group = VGroup()
        self.skip_slots_group = VGroup()

        # Encoder descending left wing along X and Y, with real Z depth.
        for lv, spec in enumerate(self.stages):
            c, d, h, w = spec if len(spec) == 4 else (spec[0], spec[1], spec[1], spec[2])
            bw, bh, bd = volume_dims_from_shape(c, d, h, w)
            x = -(self.n_levels - lv) * x_step
            y = (self.n_levels / 2.0 - lv) * y_step + 0.35
            blk = PrismBlock3D(bw, bh, bd, color=theme.blue, theme=theme).move_to([x, y, 0.0])
            self.blocks[f"enc_{lv}"] = blk
            self.encoder_group.add(blk)

        # Bottleneck at bottom center: widest C thickness, smallest D×H×W spatial footprint.
        bc, bd_n, bh_n, bw_n = (
            bottleneck
            if len(bottleneck) == 4
            else (bottleneck[0], bottleneck[1], bottleneck[1], bottleneck[2])
        )
        bbw, bbh, bbd = volume_dims_from_shape(bc, bd_n, bh_n, bw_n, max_c=1.08, min_h=0.52)
        by = (self.n_levels / 2.0 - self.n_levels) * y_step + 0.35
        bblk = PrismBlock3D(bbw, bbh, bbd, color=theme.purple, theme=theme).move_to([0.0, by, 0.0])
        self.blocks["bottleneck"] = bblk

        # Decoder ascending right wing + adjacent green skip-concat slabs along X.
        for lv in range(self.n_levels - 1, -1, -1):
            spec = self.stages[lv]
            c, d, h, w = spec if len(spec) == 4 else (spec[0], spec[1], spec[1], spec[2])
            bw, bh, bd = volume_dims_from_shape(c, d, h, w)
            x = (self.n_levels - lv) * x_step
            y = (self.n_levels / 2.0 - lv) * y_step + 0.35
            dec_blk = PrismBlock3D(bw, bh, bd, color=theme.amber, theme=theme).move_to(
                [x + bw * 0.32, y, 0.0]
            )
            skip_blk = PrismBlock3D(bw * 0.62, bh, bd, color=theme.green, theme=theme).move_to(
                [x - bw * 0.56, y, 0.0]
            )
            self.blocks[f"dec_{lv}"] = dec_blk
            self.blocks[f"skip_{lv}"] = skip_blk
            self.decoder_group.add(dec_blk)
            self.skip_slots_group.add(skip_blk)

        self.add(self.encoder_group, bblk, self.skip_slots_group, self.decoder_group)

        self.down_paths = self._build_down_paths()
        self.up_paths = self._build_up_paths()
        self.skip_paths = self._build_skip_paths()

    def rebuild_paths(self):
        """Recompute all connector/skip curves from live prism positions & scaled sizes.

        Call after transforming (`scale`, `move_to`, `shift`) the `UNet3D` layout so
        every bridge attaches accurately to scaled 3D slab faces.
        """
        self.down_paths = self._build_down_paths()
        self.up_paths = self._build_up_paths()
        self.skip_paths = self._build_skip_paths()
        return self

    @staticmethod
    def _live_dims(blk: PrismBlock3D) -> tuple[float, float, float]:
        pts = blk.prism.get_all_points()
        span = pts.max(axis=0) - pts.min(axis=0)
        return float(span[0]), float(span[1]), float(span[2])

    def _build_down_paths(self) -> VGroup:
        paths = VGroup()
        for lv in range(self.n_levels):
            src = self.blocks[f"enc_{lv}"]
            dst = (
                self.blocks[f"enc_{lv + 1}"]
                if lv + 1 < self.n_levels
                else self.blocks["bottleneck"]
            )
            sw, sh, _ = self._live_dims(src)
            dw, dh, _ = self._live_dims(dst)
            s = src.get_center() + np.array([sw * 0.15, -sh / 2.0 - 0.05, 0.0])
            e = dst.get_center() + np.array([-dw / 2.0 - 0.05, dh * 0.12, 0.0])
            paths.add(
                _curved_bridge(
                    s,
                    e,
                    lift_y=-0.16,
                    bow_z=0.06,
                    color=self.theme.blue_light,
                    stroke_width=self.theme.strokes.connector,
                )
            )
        return paths

    def _build_up_paths(self) -> VGroup:
        paths = VGroup()
        for lv in range(self.n_levels - 1, -1, -1):
            src = (
                self.blocks["bottleneck"]
                if lv == self.n_levels - 1
                else self.blocks[f"dec_{lv + 1}"]
            )
            dst = self.blocks[f"dec_{lv}"]
            sw, sh, _ = self._live_dims(src)
            _, dh, _ = self._live_dims(dst)
            s = src.get_center() + np.array([sw / 2.0 + 0.05, -sh * 0.12, 0.0])
            e = dst.get_center() + np.array([0.0, -dh / 2.0 - 0.05, 0.0])
            paths.add(
                _curved_bridge(
                    s,
                    e,
                    lift_y=-0.20,
                    bow_z=-0.06,
                    color=self.theme.amber_light,
                    stroke_width=self.theme.strokes.connector,
                )
            )
        return paths

    def _build_skip_paths(self) -> VGroup:
        paths = VGroup()
        for lv in range(self.n_levels):
            src = self.blocks[f"enc_{lv}"]
            dst = self.blocks[f"skip_{lv}"]
            sw, sh, _ = self._live_dims(src)
            dw, dh, _ = self._live_dims(dst)
            s = src.get_center() + np.array([sw / 2.0 + 0.05, sh * 0.18, 0.0])
            e = dst.get_center() + np.array([-dw / 2.0 - 0.05, dh * 0.18, 0.0])
            lift = 0.22 + 0.05 * (self.n_levels - 1 - lv)
            bow = 0.22 + 0.10 * (self.n_levels - 1 - lv)
            paths.add(
                _curved_bridge(
                    s,
                    e,
                    lift_y=lift,
                    bow_z=bow,
                    color=self.theme.green,
                    stroke_width=self.theme.strokes.emphasis,
                )
            )
        return paths

    def animate_focus(
        self,
        active_keys,
        *,
        active_opacity: float = 0.94,
        dim_opacity: float = 0.14,
        active_stroke: str | None = None,
        include_skips: bool = True,
    ) -> AnimationGroup:
        active = set(active_keys)
        return AnimationGroup(
            *(
                blk.animate_focus(
                    key in active,
                    active_opacity=active_opacity,
                    dim_opacity=dim_opacity,
                    active_stroke=active_stroke,
                )
                for key, blk in self.blocks.items()
                if include_skips or not key.startswith("skip_")
            )
        )

    def animate_restore_all(self, opacity: float = 0.92) -> AnimationGroup:
        return AnimationGroup(
            *(
                blk.animate_focus(True, active_opacity=opacity, dim_opacity=opacity)
                for blk in self.blocks.values()
            )
        )
