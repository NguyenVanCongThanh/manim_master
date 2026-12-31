import numpy as np
from logic import ROWS, SAMPLES, VALUE, X, Y
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    Dot,
    FadeIn,
    Line,
    Scene,
    VGroup,
)

from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Bilinear interpolation", 39, bold=True).move_to(3.15 * UP)
        question = label("What value lies between four samples?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)

        def at(x, y):
            return np.array([-4.2 + x * 5, 1.5 - y * 3.2, 0])

        edges = VGroup(*(Line(at(0, j), at(1, j), color=T.muted) for j in range(2)))
        labels = VGroup(
            *(
                label(str(SAMPLES[j, i]), 32).next_to(at(i, j), [LEFT, RIGHT][i])
                for i, j in np.ndindex(2, 2)
            )
        )
        points = VGroup(*(Dot(at(0, j), color=T.amber, radius=0.12) for j in range(2)))
        self.play(Create(edges), FadeIn(labels), FadeIn(points))
        self.wait(0.6)
        x = label("x = 0.25", 30, T.amber).move_to(3.7 * RIGHT + 1.4 * UP)
        self.play(points.animate.shift(5 * X * RIGHT), FadeIn(x), run_time=1.5)
        values = VGroup(
            *(
                label(str(int(v)), 32, T.amber)
                .next_to(points[j], RIGHT, buff=0.3)
                .shift([DOWN, UP][j] * 0.4)
                for j, v in enumerate(ROWS)
            )
        )
        self.play(FadeIn(values))
        vertical = Line(at(X, 0), at(X, 1), color=T.cyan)
        y = label("y = 0.50", 30, T.cyan).move_to(3.7 * RIGHT)
        self.play(Create(vertical), FadeIn(y))
        blend = Dot(at(X, 0), radius=0.14, color=T.green)
        self.play(blend.animate.move_to(at(X, Y)), run_time=1.5)
        result = label(str(VALUE), 40, T.green, bold=True).next_to(blend, RIGHT)
        self.play(FadeIn(result))
        diagram = VGroup(edges, labels, points, values, vertical, x, y, result)
        answer = label("Blend along x, then along y", 30, T.green).move_to(3 * DOWN)
        self.play(FadeIn(answer))
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
