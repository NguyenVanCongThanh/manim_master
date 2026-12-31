from manim import DOWN, LEFT, RIGHT, UP, MathTex, Square, VectorizedPoint, VGroup, VMobject

from vizworkspace.design.theme import T


class IndexedGrid(VGroup):
    """Square slots with independent, addressable values and optional outer brackets."""

    def __init__(self, data, pitch=0.85, size=39, brackets=True):
        super().__init__()
        if len(data) == 0 or pitch <= 0:
            raise ValueError("Expected rows and positive pitch")
        n, m = len(data), len(data[0])
        if not m or any(len(r) != m for r in data):
            raise ValueError("Expected a rectangular grid")
        self.shape = (n, m)
        self.slots = VGroup()
        self.rows = VGroup()
        for i, row in enumerate(data):
            line = VGroup()
            for j, value in enumerate(row):
                point = RIGHT * ((j - (m - 1) / 2) * pitch) + UP * (((n - 1) / 2 - i) * pitch)
                self.slots.add(Square(side_length=pitch, stroke_width=0).move_to(point))
                glyph = VectorizedPoint() if value is None else MathTex(str(value), font_size=size)
                if glyph.width > pitch * 0.94 or glyph.height > pitch * 0.94:
                    raise ValueError("Increase slot pitch or shorten the displayed number")
                line.add(glyph.move_to(point))
            self.rows.add(line)
        self.add(self.slots, self.rows)
        if brackets:
            for side in (LEFT, RIGHT):
                corner = side * (m * pitch / 2 + 0.06)
                a, b = corner + UP * n * pitch / 2, corner + DOWN * n * pitch / 2
                self.add(
                    VMobject(color=T.muted, stroke_width=2).set_points_as_corners(
                        [a - side * 0.14, a, b, b - side * 0.14]
                    )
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
