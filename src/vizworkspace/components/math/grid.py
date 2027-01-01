from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    DashedVMobject,
    MathTex,
    Square,
    Text,
    VectorizedPoint,
    VGroup,
    VMobject,
)

from vizworkspace.design.colormaps import contrast_ratio
from vizworkspace.design.theme import T


class IndexedGrid(VGroup):
    """Square slots with independent, addressable values and optional outer brackets.

    Supports backward-compatible MathTex rendering by default ("tex"), lightweight
    Pango text ("text") for larger numeric patches, per-cell solid fills, and
    dashed ghost styling for padding cells.
    """

    def __init__(
        self,
        data,
        pitch=0.85,
        size=39,
        brackets=True,
        *,
        renderer="tex",
        fills=None,
        padding_mask=None,
        value_format=None,
        text_color=T.white,
        slot_stroke_color=None,
        slot_stroke_width=0.0,
    ):
        super().__init__()
        if len(data) == 0 or pitch <= 0:
            raise ValueError("Expected rows and positive pitch")
        if renderer not in ("tex", "text"):
            raise ValueError("renderer must be 'tex' or 'text'")
        n, m = len(data), len(data[0])
        if not m or any(len(r) != m for r in data):
            raise ValueError("Expected a rectangular grid")
        if fills is not None and (len(fills) != n or any(len(r) != m for r in fills)):
            raise ValueError("fills shape must match data shape")
        if padding_mask is not None and (
            len(padding_mask) != n or any(len(r) != m for r in padding_mask)
        ):
            raise ValueError("padding_mask shape must match data shape")
        self.shape = (n, m)
        self.slots = VGroup()
        self.rows = VGroup()
        self.ghost_borders = VGroup()
        for i, row in enumerate(data):
            line = VGroup()
            for j, value in enumerate(row):
                point = RIGHT * ((j - (m - 1) / 2) * pitch) + UP * (((n - 1) / 2 - i) * pitch)
                is_pad = bool(padding_mask[i][j]) if padding_mask is not None else False
                cell_fill = fills[i][j] if fills is not None else None
                stroke_w = slot_stroke_width if slot_stroke_color else 0.0
                slot = Square(
                    side_length=pitch * (0.96 if cell_fill else 1.0),
                    stroke_color=slot_stroke_color or T.muted,
                    stroke_width=0.0 if is_pad else stroke_w,
                ).move_to(point)
                if cell_fill is not None:
                    slot.set_fill(cell_fill, opacity=0.45 if is_pad else 1.0)
                self.slots.add(slot)
                if is_pad:
                    outline = DashedVMobject(
                        Square(
                            side_length=pitch * 0.94,
                            stroke_color=T.border_strong,
                            stroke_width=T.strokes.thin,
                        ).move_to(point),
                        num_dashes=10,
                    )
                    self.ghost_borders.add(outline)
                if value is None:
                    glyph = VectorizedPoint()
                else:
                    text = value_format(value) if value_format is not None else str(value)
                    fg = text_color
                    if is_pad:
                        fg = T.muted
                    elif (
                        cell_fill is not None
                        and isinstance(cell_fill, str)
                        and cell_fill.startswith("#")
                    ):
                        fg = (
                            T.border_dark
                            if contrast_ratio(T.border_dark, cell_fill)
                            >= contrast_ratio(T.white, cell_fill)
                            else T.white
                        )
                    if renderer == "tex":
                        glyph = MathTex(text, font_size=size, color=fg)
                    else:
                        glyph = Text(
                            text,
                            font=T.mono,
                            font_size=size,
                            color=fg,
                            disable_ligatures=True,
                        )
                    if glyph.width > pitch * 0.94 or glyph.height > pitch * 0.94:
                        raise ValueError("Increase slot pitch or shorten the displayed number")
                line.add(glyph.move_to(point))
            self.rows.add(line)
        self.add(self.slots)
        if len(self.ghost_borders):
            self.add(self.ghost_borders)
        self.add(self.rows)
        if brackets:
            for side in (LEFT, RIGHT):
                corner = side * (m * pitch / 2 + 0.06)
                a, b = corner + UP * n * pitch / 2, corner + DOWN * n * pitch / 2
                self.add(
                    VMobject(
                        color=T.border_strong, stroke_width=T.strokes.normal
                    ).set_points_as_corners([a - side * 0.14, a, b, b - side * 0.14])
                )

    def cell(self, i, j):
        return self.rows[i][j]

    def row(self, i):
        return self.rows[i]

    def column(self, j):
        return VGroup(*(r[j] for r in self.rows))

    def slot(self, i, j):
        if not 0 <= i < self.shape[0] or not 0 <= j < self.shape[1]:
            raise IndexError((i, j))
        return self.slots[i * self.shape[1] + j]


def numeric_grid(values, pitch=0.85, size=32, **kwargs):
    """A bordered numeric grid for sparse outputs or short integer fixtures."""
    return IndexedGrid(
        values,
        pitch=pitch,
        size=size,
        brackets=False,
        renderer="text",
        slot_stroke_color=T.border_default,
        slot_stroke_width=T.strokes.thin,
        **kwargs,
    )
