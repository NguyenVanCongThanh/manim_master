import itertools

from manim import DOWN, LEFT, RIGHT, Arrow, VGroup

from vizworkspace.components.common import panel
from vizworkspace.design.theme import T, label


class FlowNode(VGroup):
    def __init__(self, title, detail="", color=T.cyan, width=3.2):
        content = VGroup(label(title, 25, color, bold=True, limit=width - 0.25))
        if detail:
            content.add(label(detail, 19, limit=width - 0.25, mono=True))
        content.arrange(DOWN, buff=0.2)
        super().__init__(panel(width, 1.45, color), content)


class FlowEdge(Arrow):
    def __init__(self, left, right, color=T.muted):
        super().__init__(
            left.get_right(),
            right.get_left(),
            buff=0.09,
            color=color,
            stroke_width=4,
            max_tip_length_to_length_ratio=0.28,
        )


def flow(*nodes):
    row = VGroup(*nodes).arrange(RIGHT, buff=1.0)
    return VGroup(row, *(FlowEdge(a, b) for a, b in itertools.pairwise(nodes)))


class CodePanel(VGroup):
    def __init__(self, lines, active=0):
        content = VGroup(
            *(
                label(line, 20, T.amber if i == active else T.white, mono=True, limit=11.2)
                for i, line in enumerate(lines)
            )
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        super().__init__(panel(content.width + 0.7, content.height + 0.5, "#435774"), content)
