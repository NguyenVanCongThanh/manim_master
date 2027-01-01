"""Lightweight pixel rasters, multi-channel stacks, zoom locators, and colorbars."""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    OUT,
    RESAMPLING_ALGORITHMS,
    RIGHT,
    UP,
    Group,
    ImageMobject,
    Rectangle,
    UpdateFromAlphaFunc,
    VGroup,
)

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.design.colormaps import map_values
from vizworkspace.design.scales import ColorScale
from vizworkspace.design.theme import T, label

from ..operators.sliding_window import indices
from .coords import ImageCoords


def to_uint8_rgb(data, colormap="gray", vmin=None, vmax=None):
    """Convert 2D scalar or 3D RGB arrays into contiguous uint8 RGB images."""
    arr = np.asarray(data)
    if arr.ndim == 2:
        return map_values(arr, mode=colormap, vmin=vmin, vmax=vmax)
    if arr.ndim == 3 and arr.shape[2] == 3:
        if arr.dtype == np.uint8:
            return np.ascontiguousarray(arr)
        f = arr.astype(float)
        if not np.isfinite(f).all():
            raise ValueError("RGB array contains NaN or Inf values")
        hi = 1.0 if arr.dtype.kind == "f" else 255.0
        if not f.size or f.min() < 0 or f.max() > hi:
            raise ValueError("Expected float RGB in [0,1] or integer RGB in [0,255]")
        return np.clip(np.rint((f / hi) * 255.0), 0, 255).astype(np.uint8)
    raise ValueError(f"Expected 2D array or (H, W, 3) RGB array, got shape {arr.shape}")


class ImageRaster(Group):
    """Crisp nearest-neighbor image raster anchored to explicit ImageCoords."""

    def __init__(
        self,
        data,
        pitch=0.5,
        *,
        colormap="gray",
        vmin=None,
        vmax=None,
        pixel_scale=1,
        color_scale=None,
        border_color=None,
        border_width=T.strokes.thin,
    ):
        super().__init__()
        arr = np.asarray(data)
        if arr.ndim not in (2, 3) or arr.shape[0] == 0 or arr.shape[1] == 0:
            raise ValueError("Expected a non-empty 2D or (H, W, 3) array")
        indices(pixel_scale)
        if pixel_scale < 1:
            raise ValueError("pixel_scale must be >= 1")
        self.data = arr.copy()
        self.pixel_scale = pixel_scale
        self.color_scale = None
        if arr.ndim == 2:
            self.color_scale = color_scale or ColorScale.resolve(arr, colormap, vmin, vmax)
            colormap, vmin, vmax = (
                self.color_scale.mode,
                self.color_scale.low,
                self.color_scale.high,
            )
        self.colormap = colormap
        self.vmin = vmin
        self.vmax = vmax
        self.coords = ImageCoords(arr.shape[0], arr.shape[1], pitch=pitch)
        rgb = to_uint8_rgb(arr, colormap=colormap, vmin=vmin, vmax=vmax)
        if pixel_scale > 1:
            rgb = np.repeat(np.repeat(rgb, pixel_scale, axis=0), pixel_scale, axis=1)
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

    @property
    def shape(self):
        return (self.coords.rows, self.coords.cols)

    def current_coords(self):
        """Return ImageCoords reflecting the raster's current position and scale."""
        center = self.image.get_center()
        pitch = self.image.width / self.coords.cols
        if not np.isclose(pitch, self.image.height / self.coords.rows) or not np.allclose(
            self.image.points[:3],
            center
            + np.array([[-1, 1, 0], [1, 1, 0], [-1, -1, 0]])
            * [self.image.width / 2, self.image.height / 2, 0],
        ):
            raise ValueError("Pixel overlays require an upright uniformly scaled image")
        return ImageCoords(
            self.coords.rows,
            self.coords.cols,
            pitch=float(pitch),
            center=(float(center[0]), float(center[1]), float(center[2])),
        )

    def pixel_center(self, row, col):
        return self.current_coords().pixel_center(row, col)

    def patch_frame(
        self,
        row,
        col,
        kernel_rows,
        kernel_cols,
        color=T.yellow,
        stroke_width=T.strokes.emphasis,
        allow_padding=False,
    ):
        if not allow_padding:
            self.check_patch(row, col, kernel_rows, kernel_cols)
        cc = self.current_coords()
        w, h = cc.patch_size(kernel_rows, kernel_cols)
        rect = Rectangle(
            width=w, height=h, stroke_color=color, stroke_width=stroke_width, fill_opacity=0
        )
        rect.move_to(cc.patch_center(row, col, kernel_rows, kernel_cols))
        return rect

    def check_patch(self, row, col, rows, cols):
        indices(row, col, rows, cols)
        if (
            min(rows, cols) <= 0
            or min(row, col) < 0
            or row + rows > self.shape[0]
            or col + cols > self.shape[1]
        ):
            raise IndexError("Patch extends outside raster bounds")

    def extract_numeric_patch(
        self,
        row,
        col,
        kernel_rows,
        kernel_cols,
        *,
        size=28,
        renderer="text",
        value_format=None,
        color_cells=True,
    ):
        """Build an IndexedGrid exactly aligned over a sub-region of this raster."""
        if self.data.ndim != 2:
            raise ValueError("Numeric patch extraction requires a 2D scalar raster")
        self.check_patch(row, col, kernel_rows, kernel_cols)
        sub = self.data[row : row + kernel_rows, col : col + kernel_cols]
        if sub.shape != (kernel_rows, kernel_cols):
            raise IndexError("Patch extends outside raster bounds")
        cc = self.current_coords()
        fills = None
        if color_cells:
            rgb = to_uint8_rgb(sub, colormap=self.colormap, vmin=self.vmin, vmax=self.vmax)
            fills = [
                [
                    f"#{int(rgb[r, c, 0]):02X}{int(rgb[r, c, 1]):02X}{int(rgb[r, c, 2]):02X}"
                    for c in range(kernel_cols)
                ]
                for r in range(kernel_rows)
            ]
        grid = IndexedGrid(
            sub.tolist(),
            pitch=cc.pitch,
            size=size,
            brackets=False,
            renderer=renderer,
            fills=fills,
            value_format=value_format,
        )
        grid.move_to(cc.patch_center(row, col, kernel_rows, kernel_cols))
        return grid

    def update_values(self, new_data, *, pixel_scale=None):
        """Return a replacement ImageMobject aligned identically to this raster."""
        if pixel_scale is None:
            pixel_scale = self.pixel_scale
        indices(pixel_scale)
        if pixel_scale != self.pixel_scale:
            raise ValueError("Keep pixel_scale fixed during updates")
        arr = np.asarray(new_data)
        if arr.shape != self.data.shape:
            raise ValueError("Updated array shape must match existing raster")
        rgb = to_uint8_rgb(arr, colormap=self.colormap, vmin=self.vmin, vmax=self.vmax)
        if pixel_scale > 1:
            rgb = np.repeat(np.repeat(rgb, pixel_scale, axis=0), pixel_scale, axis=1)
        replacement = ImageMobject(rgb)
        replacement.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        replacement.points = self.image.points.copy()
        return replacement

    def set_values(self, new_data):
        """Commit pixels and data together, preserving image identity."""
        target = self.update_values(new_data)
        self.image.pixel_array = target.pixel_array
        self.data = np.array(new_data, copy=True)
        return self

    def reveal_values(self, new_data):
        """Commit a discrete result on arrival without interpolating data."""
        data = np.array(new_data, copy=True)
        target = self.update_values(data)

        def commit(image, alpha):
            if alpha == 1:
                image.pixel_array = target.pixel_array.copy()
                self.data = data

        return UpdateFromAlphaFunc(self.image, commit)


class RasterStack(Group):
    """Multi-channel (C, H, W) visual tensor stack with rigid separation along OUT."""

    def __init__(
        self,
        values,
        *,
        pitch=0.35,
        spacing=0.45,
        colormap="sequential",
        vmin=None,
        vmax=None,
        border_color=T.border_strong,
        per_channel=False,
        color_scale=None,
    ):
        arr = np.asarray(values)
        if arr.ndim != 3 or 0 in arr.shape or spacing <= 0:
            raise ValueError("Expected non-empty (C, H, W) array and positive spacing")
        super().__init__()
        if per_channel and color_scale:
            raise ValueError("Choose a shared or per-channel scale")
        shared = (
            None if per_channel else color_scale or ColorScale.resolve(arr, colormap, vmin, vmax)
        )
        self.values = arr.copy()
        count = arr.shape[0]
        for idx in range(count):
            plane = ImageRaster(
                arr[idx],
                color_scale=shared,
                pitch=pitch,
                colormap=colormap,
                vmin=vmin,
                vmax=vmax,
                border_color=border_color,
                border_width=T.strokes.thin,
            )
            plane.shift(OUT * ((count - 1) / 2.0 - idx) * spacing)
            self.add(plane)

    def separate(self, distance):
        """Translate planes rigidly about stack center without changing scale."""
        count = len(self)
        return [
            plane.animate.shift(OUT * ((count - 1) / 2.0 - idx) * distance)
            for idx, plane in enumerate(self)
        ]

    def depth_order(self, camera_position, look_at=None):
        from ..depth import depth_order

        return depth_order(self, camera_position, look_at)


class ZoomLocator(Group):
    """Snapshot overview minimap highlighting the active inspection patch."""

    def __init__(self, raster, row, col, kernel_rows, kernel_cols, *, width=1.6, color=T.amber):
        super().__init__()
        scale = width / raster.coords.width
        mini = ImageRaster(
            raster.data,
            pitch=raster.coords.pitch * scale,
            colormap=raster.colormap,
            vmin=raster.vmin,
            vmax=raster.vmax,
            border_color=T.muted,
            border_width=T.strokes.thin,
        )
        self.mini = mini
        self.highlight = mini.patch_frame(
            row, col, kernel_rows, kernel_cols, color=color, stroke_width=T.strokes.connector
        )
        self.add(mini, self.highlight)

    def move_focus(self, row, col, kernel_rows, kernel_cols):
        self.mini.check_patch(row, col, kernel_rows, kernel_cols)
        cc = self.mini.current_coords()
        w, h = cc.patch_size(kernel_rows, kernel_cols)
        target = self.highlight.copy().stretch_to_fit_width(w).stretch_to_fit_height(h)
        target.move_to(cc.patch_center(row, col, kernel_rows, kernel_cols))
        return self.highlight.animate.become(target)


class ColorbarScale(Group):
    """Horizontal or vertical legend ramp matching a sequential or diverging colormap."""

    def __init__(
        self,
        vmin,
        vmax=None,
        *,
        mode="diverging",
        length=2.4,
        thickness=0.22,
        horizontal=True,
        title=None,
        tick_size=18,
    ):
        super().__init__()
        scale = vmin if isinstance(vmin, ColorScale) else ColorScale(vmin, vmax, mode)
        vmin, vmax, mode = scale.low, scale.high, scale.mode
        steps = np.linspace(vmin, vmax, 64)
        arr = steps[None, :] if horizontal else steps[::-1, None]
        rgb = to_uint8_rgb(arr, colormap=mode, vmin=vmin, vmax=vmax)
        ramp = ImageMobject(rgb)
        ramp.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        ramp.stretch_to_fit_width(length if horizontal else thickness)
        ramp.stretch_to_fit_height(thickness if horizontal else length)
        frame = Rectangle(
            width=ramp.width,
            height=ramp.height,
            stroke_color=T.border_default,
            stroke_width=T.strokes.thin,
            fill_opacity=0,
        )
        self.add(ramp, frame)
        ticks = VGroup()
        positions = (
            [(vmin, LEFT), ((vmin + vmax) / 2, None), (vmax, RIGHT)]
            if horizontal
            else [(vmin, DOWN), ((vmin + vmax) / 2, None), (vmax, UP)]
        )
        for val, side in positions:
            txt = f"{int(val)}" if float(val).is_integer() else f"{val:.1f}"
            lbl = label(txt, tick_size, T.muted, mono=True, limit=2.0)
            if horizontal:
                anchor = ramp.get_bottom() + DOWN * 0.2
                if side is not None:
                    anchor = anchor + side * (length / 2)
            else:
                anchor = ramp.get_right() + RIGHT * 0.36
                if side is not None:
                    anchor = anchor + side * (length / 2)
            lbl.move_to(anchor)
            ticks.add(lbl)
        self.add(ticks)
        if title:
            caption = label(title, tick_size + 1, T.muted, limit=max(length, 2.2))
            caption.next_to(ramp, UP, buff=0.14)
            self.add(caption)
