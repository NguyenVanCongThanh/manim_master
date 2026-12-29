from manim import DOWN, RIGHT, VGroup

from vizworkspace.components.common import panel
from vizworkspace.design.theme import T, label


class MatrixView(VGroup):
    def __init__(self, name, values, color=T.cyan, focus=None, precision=2):
        rows = VGroup()
        for i, row in enumerate(values):
            cells = VGroup()
            for x in row:
                text = f"{x:.{precision}f}" if precision else f"{x:.0f}"
                cells.add(
                    VGroup(
                        panel(
                            1.18,
                            0.6,
                            color if i == focus else "#374968",
                            fill="#233B55" if i == focus else T.surface,
                            radius=0.07,
                        ),
                        label(
                            text,
                            22,
                            T.white if focus in (None, i) else T.muted,
                            mono=True,
                            limit=1.04,
                        ),
                    )
                )
            rows.add(cells.arrange(RIGHT, buff=0.05))
        rows.arrange(DOWN, buff=0.05)
        super().__init__(label(name, 23, color, bold=True, limit=max(rows.width, 2.4)), rows)
        self.arrange(DOWN, buff=0.2)
        self.rows = rows
