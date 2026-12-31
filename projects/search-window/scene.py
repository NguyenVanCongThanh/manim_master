from logic import trace
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Create,
    FadeIn,
    FadeOut,
    Line,
    Scene,
    Transform,
    Triangle,
    VGroup,
)

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.design.theme import label
from vizworkspace.qa.checkpoints import checkpoint

INK = "#132944"
RED = "#BB441E"
BLUE = "#06646D"
PAPER = "#FFF8E8"


class Main(Scene):
    def construct(self):
        self.camera.background_color = PAPER
        values = [2, 5, 8, 12, 16, 23, 38, 56, 72]
        target = 23
        steps = list(trace(values, target))
        grid = IndexedGrid([values], pitch=1.31, size=46, brackets=False)
        grid.rows.set_color(INK)

        def at(i):
            return grid.cell(0, i).get_center()

        title = label("Binary search", 36, INK, bold=True).move_to([-6, 3.06, 0], aligned_edge=LEFT)
        goal = label(f"Find {target}", 30, RED, bold=True).move_to([4.92, 3.06, 0])
        self.add(title, goal)
        indices = VGroup(
            *(label(i, 21, INK, mono=True).move_to(at(i) + DOWN * 0.81) for i in range(9))
        )
        baseline = Line(
            at(0) + LEFT * 0.5 + DOWN * 0.44,
            at(8) + RIGHT * 0.5 + DOWN * 0.44,
            color=INK,
            stroke_width=1.5,
        )
        self.play(FadeIn(grid), Create(baseline), FadeIn(indices), run_time=1.2)

        def bounds(lo, hi):
            a = at(lo) + LEFT * 0.44 + DOWN * 1.35
            b = at(hi) + RIGHT * 0.44 + DOWN * 1.35
            return VGroup(
                Line(a, b, color=BLUE, stroke_width=4),
                *(
                    VGroup(
                        Line(p + UP * 0.12, p + DOWN * 0.12, color=BLUE),
                        label(name, 23, BLUE, bold=True).move_to(p + DOWN * 0.43),
                    )
                    for p, name in [(a, "L"), (b, "R")]
                ),
            )

        span = bounds(0, 8)
        mid = VGroup(
            label("M", 24, RED, bold=True),
            Triangle(fill_opacity=1, color=RED).rotate(PI).scale(0.13),
        ).arrange(DOWN, buff=0.1)
        mid.move_to(at(0) + UP * 0.95)
        self.play(FadeIn(mid), Create(span), run_time=0.9)
        for step, (lo, m, hi) in enumerate(steps):
            value = values[m]
            self.play(mid.animate.move_to(at(m) + UP * 0.95), run_time=1.1)
            relation = "<" if value < target else ">" if value > target else "="
            comparison = label(f"{value}  {relation}  {target}", 34, RED, bold=True).shift(UP * 2)
            self.play(FadeIn(comparison), grid.cell(0, m).animate.set_color(RED), run_time=0.65)
            checkpoint(
                self,
                f"midpoint {m}",
                numbers=grid.rows,
                marker=mid,
                comparison=comparison,
                bounds=span,
            )
            self.wait(0.8)
            if value == target:
                result = label(f"Found at index {m}", 29, BLUE, bold=True).shift(DOWN * 2.8)
                self.play(
                    FadeOut(goal),
                    FadeIn(result),
                    indices[m].animate.set_color(RED).scale(1.3),
                    run_time=1,
                )
                self.wait(2)
                break
            a, _, b = steps[step + 1]
            reason = label(
                "Everything through M is too small"
                if value < target
                else "M and everything to its right are too large",
                26,
                INK,
            ).shift(DOWN * 2.85)
            self.play(
                FadeIn(reason),
                *(
                    grid.cell(0, i).animate.set_color("#A19B8E")
                    for i in range(lo, hi + 1)
                    if not a <= i <= b
                ),
                run_time=0.9,
            )
            self.play(Transform(span, bounds(a, b)), run_time=1.15)
            self.wait(0.65)
            self.play(FadeOut(comparison), FadeOut(reason), run_time=0.55)
