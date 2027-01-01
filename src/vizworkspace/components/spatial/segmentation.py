"""Segmentation mask overlays, error maps (TP/FP/FN), and split comparisons."""

from __future__ import annotations

import numpy as np
from manim import (
    RESAMPLING_ALGORITHMS,
    RIGHT,
    Group,
    ImageMobject,
    Line,
    Rectangle,
    Square,
    UpdateFromAlphaFunc,
    VGroup,
)

from vizworkspace.design.colormaps import (
    DEFAULT_CLASS_PALETTE,
    blend_overlay,
    hex_to_rgb255,
    rgb_to_hex,
)
from vizworkspace.design.theme import T, label
from vizworkspace.domains.cv.metrics import confusion_regions, contour_mask

from .coords import ImageCoords
from .raster import to_uint8_rgb

ERROR_PALETTE: dict[int, tuple[int, int, int]] = {
    0: hex_to_rgb255(T.bg),  # TN (ignored over base CT)
    1: hex_to_rgb255(T.green),  # TP
    2: hex_to_rgb255(T.amber),  # FP
    3: hex_to_rgb255(T.red),  # FN
}


def compose_overlay_rgb(
    base_rgb, mask, *, palette=None, alpha=0.45, contour=False, contour_color=None
):
    """Build uint8 (H, W, 3) RGB combining base image, mask tint, and optional contour."""
    rgb = blend_overlay(base_rgb, mask, palette=palette, alpha=alpha, ignore_zero=True)
    if contour:
        lut = DEFAULT_CLASS_PALETTE if palette is None else palette
        edge = contour_mask(mask)
        if contour_color is not None:
            rgb[edge] = np.asarray(contour_color, dtype=np.uint8)
        else:
            ids = np.asarray(mask, dtype=int)
            for cid in np.unique(ids[edge]):
                if int(cid) in lut:
                    rgb[edge & (ids == cid)] = np.asarray(lut[int(cid)], dtype=np.uint8)
    return np.ascontiguousarray(rgb, dtype=np.uint8)


class SegmentationOverlay(Group):
    """Crisp nearest-neighbor image with updatable discrete segmentation mask overlay."""

    def __init__(
        self,
        base_data,
        mask=None,
        *,
        pitch=0.05,
        colormap="gray",
        vmin=None,
        vmax=None,
        palette=None,
        alpha=0.45,
        contour=False,
        border_color=T.border_default,
        border_width=T.strokes.thin,
    ):
        super().__init__()
        self.base_rgb = to_uint8_rgb(base_data, colormap=colormap, vmin=vmin, vmax=vmax)
        self.coords = ImageCoords(self.base_rgb.shape[0], self.base_rgb.shape[1], pitch=pitch)
        self.palette = DEFAULT_CLASS_PALETTE if palette is None else dict(palette)
        self.alpha = float(alpha)
        self.contour = bool(contour)
        self.mask = (
            np.zeros(self.base_rgb.shape[:2], dtype=np.uint8)
            if mask is None
            else np.asarray(mask, dtype=np.uint8).copy()
        )
        rgb = compose_overlay_rgb(
            self.base_rgb, self.mask, palette=self.palette, alpha=self.alpha, contour=self.contour
        )
        self.image = ImageMobject(rgb)
        self.image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        self.image.stretch_to_fit_width(self.coords.width)
        self.image.stretch_to_fit_height(self.coords.height)
        self.add(self.image)
        if border_color is not None:
            self.border = Rectangle(
                width=self.coords.width,
                height=self.coords.height,
                stroke_color=border_color,
                stroke_width=border_width,
                fill_opacity=0,
            )
            self.add(self.border)
        else:
            self.border = None

    def render_rgb(self, mask=None, *, alpha=None, contour=None):
        m = self.mask if mask is None else np.asarray(mask, dtype=np.uint8)
        a = self.alpha if alpha is None else float(alpha)
        c = self.contour if contour is None else bool(contour)
        return compose_overlay_rgb(self.base_rgb, m, palette=self.palette, alpha=a, contour=c)

    def set_mask(self, mask, *, alpha=None, contour=None):
        m = np.asarray(mask, dtype=np.uint8).copy()
        a = self.alpha if alpha is None else float(alpha)
        c = self.contour if contour is None else bool(contour)
        rgb = self.render_rgb(m, alpha=a, contour=c)
        target = ImageMobject(rgb)
        target.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        self.image.pixel_array = target.pixel_array
        self.mask, self.alpha, self.contour = m, a, c
        return self

    def reveal_mask(self, mask, *, alpha=None, contour=None):
        """Discrete commit of a segmentation mask overlay on arrival."""
        m = np.asarray(mask, dtype=np.uint8).copy()
        a = self.alpha if alpha is None else float(alpha)
        c = self.contour if contour is None else bool(contour)
        target_rgb = self.render_rgb(m, alpha=a, contour=c)
        target = ImageMobject(target_rgb)
        target.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])

        def commit(image, t):
            if t == 1:
                image.pixel_array = target.pixel_array.copy()
                self.mask, self.alpha, self.contour = m, a, c

        return UpdateFromAlphaFunc(self.image, commit)

    def fade_alpha(self, target_alpha):
        """Smoothly blend overlay alpha from current value to target_alpha."""
        start = self.alpha
        end = float(target_alpha)

        def update(image, t):
            cur = start + (end - start) * t
            rgb = self.render_rgb(self.mask, alpha=cur, contour=self.contour)
            tmp = ImageMobject(rgb)
            image.pixel_array = tmp.pixel_array
            if t == 1:
                self.alpha = end

        return UpdateFromAlphaFunc(self.image, update)


class ErrorMapView(SegmentationOverlay):
    """Binary TP/FP/FN overlay computed directly from prediction and ground-truth masks."""

    def __init__(
        self,
        base_data,
        pred_mask,
        gt_mask,
        *,
        pitch=0.05,
        vmin=None,
        vmax=None,
        alpha=0.68,
        border_color=T.border_default,
    ):
        regions = confusion_regions(pred_mask, gt_mask)
        super().__init__(
            base_data,
            regions,
            pitch=pitch,
            vmin=vmin,
            vmax=vmax,
            palette=ERROR_PALETTE,
            alpha=alpha,
            contour=False,
            border_color=border_color,
        )
        self.regions = regions

    @staticmethod
    def legend(*, size=20):
        entries = [
            ("TP  overlap", ERROR_PALETTE[1]),
            ("FP  extra", ERROR_PALETTE[2]),
            ("FN  missed", ERROR_PALETTE[3]),
        ]
        row = VGroup()
        for text, rgb in entries:
            hex_c = rgb_to_hex(np.asarray(rgb) / 255.0)
            chip = Square(side_length=0.22, fill_color=hex_c, fill_opacity=1, stroke_width=0)
            lbl = label(text, size, hex_c, mono=True, limit=2.6)
            row.add(VGroup(chip, lbl).arrange(RIGHT, buff=0.1))
        return row.arrange(RIGHT, buff=0.45)


class SplitCompareRaster(Group):
    """Side-by-side split-curtain comparison of two equal-shaped RGB images."""

    def __init__(
        self,
        left_rgb,
        right_rgb,
        *,
        pitch=0.05,
        split=0.5,
        divider_color=T.yellow,
        border_color=T.border_default,
    ):
        super().__init__()
        l_arr = to_uint8_rgb(left_rgb)
        r_arr = to_uint8_rgb(right_rgb)
        if l_arr.shape != r_arr.shape:
            raise ValueError(f"Image shapes must match: {l_arr.shape} vs {r_arr.shape}")
        self.left_rgb = l_arr
        self.right_rgb = r_arr
        self.coords = ImageCoords(l_arr.shape[0], l_arr.shape[1], pitch=pitch)
        self.split = float(np.clip(split, 0.0, 1.0))

        self.image = ImageMobject(self._compose(self.split))
        self.image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        self.image.stretch_to_fit_width(self.coords.width)
        self.image.stretch_to_fit_height(self.coords.height)
        self.divider = Line(
            np.array([self._split_x(self.split), self.coords.height / 2.0, 0.0]),
            np.array([self._split_x(self.split), -self.coords.height / 2.0, 0.0]),
            color=divider_color,
            stroke_width=T.strokes.connector,
        )
        self.border = Rectangle(
            width=self.coords.width,
            height=self.coords.height,
            stroke_color=border_color,
            stroke_width=T.strokes.thin,
            fill_opacity=0,
        )
        self.add(self.image, self.border, self.divider)

    def _split_x(self, frac):
        return (frac - 0.5) * self.coords.width

    def _compose(self, frac):
        cols = self.left_rgb.shape[1]
        cut = round(frac * cols)
        out = self.right_rgb.copy()
        out[:, :cut] = self.left_rgb[:, :cut]
        return out

    def animate_split(self, target_split):
        start = self.split
        end = float(np.clip(target_split, 0.0, 1.0))

        def update(_group, t):
            cur = start + (end - start) * t
            tmp = ImageMobject(self._compose(cur))
            self.image.pixel_array = tmp.pixel_array
            x = self._split_x(cur)
            center = self.image.get_center()
            top = center + np.array([x, self.coords.height / 2.0, 0.0])
            bot = center + np.array([x, -self.coords.height / 2.0, 0.0])
            self.divider.put_start_and_end_on(top, bot)
            if t == 1:
                self.split = end

        return UpdateFromAlphaFunc(self, update)
