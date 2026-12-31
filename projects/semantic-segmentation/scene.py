import numpy as np
from logic import MASK, PALETTE, SOURCE, TINT
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    FadeIn,
    Group,
    Scene,
    VGroup,
)

from vizworkspace.choreography.transfers import carry
from vizworkspace.components.spatial import ImageRaster
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Semantic segmentation", 39, bold=True).move_to(3.15 * UP)
        question = label("Can a label describe every pixel?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)
        source = ImageRaster(SOURCE, pitch=0.355, pixel_scale=12).shift(3.2 * LEFT)
        dest = source.copy().shift(6.4 * RIGHT)
        self.play(FadeIn(source), run_time=1.15)
        self.wait(0.65)
        self.play(carry(source, dest), run_time=1.25)
        legend = VGroup()
        for i, name in enumerate(["Sky", "Ground", "Trees"]):
            color = "#" + "".join(f"{v:02x}" for v in PALETTE[i])
            key = label(name, 27, color, bold=True).move_to((i - 1) * 2.3 * RIGHT + 2.19 * DOWN)
            pixels = np.where((MASK <= i)[..., None], PALETTE[MASK], SOURCE)
            self.play(FadeIn(key), dest.reveal_values(pixels), run_time=0.85)
            self.wait(0.45)
            legend.add(key)
        self.play(dest.reveal_values(TINT), run_time=0.7)
        diagram = Group(source, dest, legend)
        answer = label("One class per pixel. Both trees share a label.", 28, T.green).move_to(
            3.05 * DOWN
        )
        self.play(FadeIn(answer))
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
