import numpy as np
from logic import GHOST, RESULT, SOURCE, SPEC, winner
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    Scene,
    Transform,
    VGroup,
)

from vizworkspace.choreography.transfers import outline
from vizworkspace.components.math.grid import numeric_grid
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Max pooling", 39, bold=True).move_to(3.15 * UP)
        question = label("Which value survives each window?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)
        src = numeric_grid(SOURCE.tolist(), pitch=0.78, padding_mask=GHOST).shift(
            3.6 * LEFT + 0.14 * DOWN
        )
        dst = numeric_grid(RESULT.tolist(), pitch=1.1, size=36).shift(3.55 * RIGHT)
        rule = label("2 × 2 max", 26, T.cyan, mono=True).move_to(0.4 * RIGHT + UP * 0.7)
        self.play(FadeIn(src), FadeIn(dst.slots), FadeIn(rule), run_time=1)
        self.wait(0.6)
        for i, pos in enumerate(np.ndindex(RESULT.shape)):
            cells = [tuple(np.add(rc, SPEC.padding)) for rc, _, _ in SPEC.taps(*pos)]
            frame = outline(src, cells)
            if i == 0:
                box = frame
                self.play(Create(box), run_time=0.6)
            else:
                self.play(Transform(box, frame), run_time=0.55)
            source = src.cell(*winner(pos))
            ring = Circle(radius=0.31, color=T.cyan).move_to(source)
            self.play(Create(ring), run_time=0.3)
            result = dst.cell(*pos).set_color(T.amber)
            mid = result.copy().move_to(0.4 * RIGHT + 0.36 * DOWN)
            self.play(
                source.animate.set_color(T.amber), FadeIn(mid, shift=0.65 * RIGHT), run_time=0.65
            )
            self.play(FadeOut(mid, shift=0.6 * RIGHT), FadeIn(result), FadeOut(ring), run_time=0.6)
        diagram = VGroup(src, dst, rule, box)
        answer = label("Stride 2 keeps one maximum per block", 28, T.green, bold=True).move_to(
            3 * DOWN
        )
        self.play(FadeIn(answer), run_time=0.6)
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
