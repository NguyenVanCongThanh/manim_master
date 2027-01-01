"""Keep the source visible while a copy moves to a new location."""

from manim import SurroundingRectangle, TransformFromCopy, VGroup

from vizworkspace.design.theme import T


def outline(grid, cells, color=T.amber):
    return SurroundingRectangle(
        VGroup(*(grid.slot(*rc) for rc in cells)),
        buff=0.035,
        color=color,
        stroke_width=T.strokes.emphasis,
    )


def carry(source, arrival):
    return TransformFromCopy(source, arrival, path_arc=0.18)
