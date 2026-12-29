from manim import DOWN, PI, RIGHT, UP, Triangle, VGroup

from vizworkspace.components.common import panel
from vizworkspace.design.theme import T, label


class ArrayView(VGroup):
    def __init__(self, values):
        if not len(values):
            raise ValueError("Show an empty-state caption for empty arrays")
        super().__init__(
            *(
                VGroup(
                    panel(1.18, 1.1, "#415679"),
                    label(v, 31, bold=True, limit=1),
                    label(i, 18, T.muted, mono=True).shift(DOWN * 0.87),
                )
                for i, v in enumerate(values)
            )
        )
        self.arrange(RIGHT, buff=0.13)
        if self.width > 12:
            self.scale_to_fit_width(12)


class IndexPointer(VGroup):
    def __init__(self, array, index, label, color=T.cyan):
        from vizworkspace.design.theme import label as text

        super().__init__(
            text(label, 21, color, mono=True),
            Triangle(color=color, fill_opacity=1).scale(0.11).rotate(PI),
        )
        self.arrange(DOWN, buff=0.09)
        self.array = array
        self.next_to(array[index], UP, buff=0.14)

    def move_to_index(self, index):
        return self.animate.next_to(self.array[index], UP, buff=0.14)


class RangeHighlight(VGroup):
    def __init__(self, array, lo, hi, color=T.cyan):
        start, end = array[lo][0], array[hi][0]
        super().__init__(
            panel(
                end.get_right()[0] - start.get_left()[0] + 0.1, start.height + 0.1, color
            ).set_fill(opacity=0)
        )
        self.move_to((start.get_center() + end.get_center()) / 2)
