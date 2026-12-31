import numpy as np
from logic import SOURCE, SPEC, TOKENS
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    FadeIn,
    LaggedStart,
    Scene,
    VGroup,
)

from vizworkspace.choreography.transfers import carry, outline
from vizworkspace.components.math.grid import numeric_grid
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("From patches to tokens", 39, bold=True).move_to(3.15 * UP)
        question = label("How does a square become a sequence?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)
        src = numeric_grid(SOURCE.tolist(), pitch=0.94).shift(3.55 * LEFT)
        dst = numeric_grid(TOKENS.tolist(), pitch=0.94).shift(3.55 * RIGHT)
        arrow = Arrow(1.18 * LEFT, 1.18 * RIGHT, color=T.muted)
        self.play(FadeIn(src), FadeIn(dst.slots), Create(arrow), run_time=1.2)
        self.wait(0.6)
        for i, pos in enumerate(np.ndindex(SPEC.out_shape)):
            cells = [rc for rc, _, _ in SPEC.taps(*pos)]
            color = [T.cyan, T.amber, T.green, T.purple][i]
            frame = outline(src, cells, color)
            self.play(Create(frame), run_time=0.44)
            self.play(
                LaggedStart(
                    *(
                        carry(src.cell(*cell), dst.cell(i, j).set_color(color))
                        for j, cell in enumerate(cells)
                    ),
                    lag_ratio=0.18,
                ),
                run_time=1.35,
            )
        diagram = VGroup(src, dst, arrow)
        answer = label("Four patch vectors, ready for projection", 30, T.green).move_to(3 * DOWN)
        self.play(FadeIn(answer), run_time=0.6)
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
