"""3D volume slice stacks (Cairo-safe ThreeDScene) and isometric voxel cubes (2D vector)."""

from __future__ import annotations

import numpy as np
from manim import (
    OUT,
    RESAMPLING_ALGORITHMS,
    Group,
    ImageMobject,
    Line,
    Polygon,
    Rectangle,
    VGroup,
)

from vizworkspace.design.theme import T

from .raster import to_uint8_rgb


class VolumeSliceStack(Group):
    """Stacked 2D slices representing a (D, H, W) 3D volume with wireframe bounds.

    Uses separated flat ImageMobjects so Cairo painter ordering stays clean
    when combined with `apply_depth_order(camera_position)`.
    """

    def __init__(
        self,
        volume,
        *,
        pitch=0.04,
        spacing=0.18,
        colormap="gray",
        vmin=None,
        vmax=None,
        slice_indices=None,
        show_box=True,
        box_color=T.border_strong,
        box_width=T.strokes.thin,
        slice_border_color=None,
    ):
        super().__init__()
        arr = np.asarray(volume)
        if arr.ndim not in (3, 4) or 0 in arr.shape:
            raise ValueError("Expected non-empty (D, H, W) scalar or (D, H, W, 3) RGB volume")
        if arr.ndim == 4 and arr.shape[3] != 3:
            raise ValueError(f"Expected 3 RGB channels, got {arr.shape}")
        if pitch <= 0 or spacing <= 0:
            raise ValueError("pitch and spacing must be positive")
        d_len, h_len, w_len = arr.shape[:3]
        if slice_indices is None:
            chosen = list(range(d_len))
        else:
            chosen = [int(i) for i in slice_indices]
            if not chosen or any(not 0 <= i < d_len for i in chosen):
                raise ValueError(f"slice_indices out of range for depth {d_len}")
        self.volume_shape = (d_len, h_len, w_len)
        self.slice_indices = chosen
        self.pitch = float(pitch)
        self.spacing = float(spacing)
        self.slice_width = w_len * self.pitch
        self.slice_height = h_len * self.pitch
        self.depth_span = max(0.0, (len(chosen) - 1) * self.spacing)

        if arr.ndim == 3 and vmin is None and vmax is None and colormap != "diverging":
            vmin, vmax = float(arr.min()), float(arr.max())
        self.vmin = vmin
        self.vmax = vmax
        self.colormap = colormap

        self.slices = Group()
        count = len(chosen)
        for slot_idx, z_idx in enumerate(chosen):
            rgb = to_uint8_rgb(arr[z_idx], colormap=colormap, vmin=vmin, vmax=vmax)
            img = ImageMobject(rgb)
            img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            img.stretch_to_fit_width(self.slice_width)
            img.stretch_to_fit_height(self.slice_height)
            z_pos = (slot_idx - (count - 1) / 2.0) * self.spacing
            item = Group(img)
            if slice_border_color is not None:
                border = Rectangle(
                    width=self.slice_width,
                    height=self.slice_height,
                    stroke_color=slice_border_color,
                    stroke_width=T.strokes.hairline,
                    fill_opacity=0,
                )
                item.add(border)
            item.shift(OUT * z_pos)
            self.slices.add(item)

        self.add(self.slices)
        self.wireframe = VGroup()
        if show_box:
            hw, hh = self.slice_width / 2.0, self.slice_height / 2.0
            hd = self.depth_span / 2.0 + self.spacing * 0.15
            corners = [
                np.array([sx * hw, sy * hh, sz * hd], dtype=float)
                for sx in (-1, 1)
                for sy in (-1, 1)
                for sz in (-1, 1)
            ]
            edges = [
                (0, 1),
                (2, 3),
                (4, 5),
                (6, 7),
                (0, 2),
                (1, 3),
                (4, 6),
                (5, 7),
                (0, 4),
                (1, 5),
                (2, 6),
                (3, 7),
            ]
            for a, b in edges:
                self.wireframe.add(
                    Line(corners[a], corners[b], color=box_color, stroke_width=box_width)
                )
            self.add(self.wireframe)

    def slice_center(self, slot_idx):
        return self.slices[slot_idx].get_center()

    def highlight_frame(self, slot_idx, *, color=T.yellow, stroke_width=T.strokes.emphasis):
        rect = Rectangle(
            width=self.slice_width + 0.04,
            height=self.slice_height + 0.04,
            stroke_color=color,
            stroke_width=stroke_width,
            fill_opacity=0,
        )
        rect.move_to(self.slices[slot_idx].get_center())
        return rect

    def separate(self, extra_spacing):
        count = len(self.slices)
        return [
            sl.animate.shift(OUT * ((idx - (count - 1) / 2.0) * extra_spacing))
            for idx, sl in enumerate(self.slices)
        ]

    def depth_order(self, camera_position, look_at=None):
        from ..depth import depth_order

        return depth_order(self.slices, camera_position, look_at)

    def apply_depth_order(self, camera_position, look_at=None):
        """Reorder slice submobjects back-to-front for clean Cairo compositing."""
        order = self.depth_order(camera_position, look_at)
        items = list(self.slices.submobjects)
        self.slices.submobjects = [items[i] for i in order]
        return order


def _shade_hex(hex_color, factor):
    raw = hex_color.lstrip("#")
    if len(raw) != 6:
        return hex_color
    rgb = [int(raw[i : i + 2], 16) for i in (0, 2, 4)]
    if factor >= 1.0:
        out = [round(c + (255 - c) * (factor - 1.0)) for c in rgb]
    else:
        out = [round(c * factor) for c in rgb]
    return "#" + "".join(f"{max(0, min(255, c)):02X}" for c in out)


class VoxelGrid3D(VGroup):
    """Crisp isometric 2D-vector (D, H, W) voxel cube safe for plain 2D Scene.

    Renders cubes in exact back-to-front painter order with controllable colors,
    opacity, and per-voxel addressing `(z, y, x)`. Ideal for 3×3×3 kernels,
    2×2×2 pooling cubes, and small CT voxel patches without ThreeDScene overhead.
    """

    def __init__(
        self,
        shape,
        *,
        voxel_size=0.38,
        gap=0.05,
        fill_color=T.surface_alt,
        stroke_color=T.border_default,
        stroke_width=T.strokes.hairline,
        opacity=0.92,
        iso_x=(0.86, 0.0),
        iso_y=(0.0, -0.86),
        iso_z=(-0.48, 0.36),
        colors=None,
    ):
        super().__init__()
        if len(shape) != 3 or min(shape) <= 0:
            raise ValueError("Expected positive 3-tuple (D, H, W)")
        self.grid_shape = tuple(int(s) for s in shape)
        d, h, w = self.grid_shape
        self.voxel_size = float(voxel_size)
        self.step = float(voxel_size + gap)
        self.vx = np.array([iso_x[0], iso_x[1], 0.0], dtype=float) * self.step
        self.vy = np.array([iso_y[0], iso_y[1], 0.0], dtype=float) * self.step
        self.vz = np.array([iso_z[0], iso_z[1], 0.0], dtype=float) * self.step
        self.ux = np.array([iso_x[0], iso_x[1], 0.0], dtype=float) * (self.voxel_size / 2.0)
        self.uy = np.array([iso_y[0], iso_y[1], 0.0], dtype=float) * (self.voxel_size / 2.0)
        self.uz = np.array([iso_z[0], iso_z[1], 0.0], dtype=float) * (self.voxel_size / 2.0)

        self._voxels: dict[tuple[int, int, int], VGroup] = {}
        # Painter order: back slices (largest z), bottom rows (largest y), leftmost cols (smallest x)
        # adjusted for iso_z pointing up-left and iso_x pointing right, iso_y pointing down.
        for z in range(d - 1, -1, -1):
            for y in range(h - 1, -1, -1):
                for x in range(w):
                    base = colors[z][y][x] if colors is not None else fill_color
                    cube = self._make_cube(base, stroke_color, stroke_width, opacity)
                    center = (
                        (x - (w - 1) / 2.0) * self.vx
                        + (y - (h - 1) / 2.0) * self.vy
                        + (z - (d - 1) / 2.0) * self.vz
                    )
                    cube.move_to(center)
                    self._voxels[(z, y, x)] = cube
                    self.add(cube)

    def _make_cube(self, color, stroke_color, stroke_width, opacity):
        ux, uy, uz = self.ux, self.uy, self.uz
        # Front face (-z side closest to viewer when iso_z goes up-left)
        p000 = -ux - uy - uz
        p100 = ux - uy - uz
        p110 = ux + uy - uz
        p010 = -ux + uy - uz
        p001 = -ux - uy + uz
        p101 = ux - uy + uz
        p011 = -ux + uy + uz
        front = Polygon(
            p000,
            p100,
            p110,
            p010,
            fill_color=color,
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        top = Polygon(
            p000,
            p100,
            p101,
            p001,
            fill_color=_shade_hex(color, 1.24),
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        side = Polygon(
            p000,
            p010,
            p011,
            p001,
            fill_color=_shade_hex(color, 0.72),
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        return VGroup(side, top, front)

    def voxel(self, z, y, x):
        return self._voxels[(int(z), int(y), int(x))]

    def set_voxel_style(self, coords, *, color, opacity=0.95, stroke_color=None):
        """Recolor a set of (z, y, x) voxels cleanly preserving face shading."""
        for z, y, x in coords:
            side, top, front = self._voxels[(int(z), int(y), int(x))]
            front.set_fill(color, opacity=opacity)
            top.set_fill(_shade_hex(color, 1.24), opacity=opacity)
            side.set_fill(_shade_hex(color, 0.72), opacity=opacity)
            if stroke_color is not None:
                for face in (side, top, front):
                    face.set_stroke(stroke_color)
        return self
