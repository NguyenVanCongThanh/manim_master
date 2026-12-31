from logic import CHANNELS, PRODUCTS, TOTAL, WEIGHTS
from manim import DOWN, LEFT, RIGHT, UP, FadeIn, ReplacementTransform, Scene, VGroup

from vizworkspace.choreography.transfers import carry
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("One filter across RGB", 39, bold=True).move_to(3.15 * UP)
        question = label("How do three channels produce one number?", 26, T.muted).move_to(
            2.45 * UP
        )
        self.add(title, question)
        lines = VGroup()
        for i, (name, color) in enumerate(zip("RGB", [T.red, T.green, T.cyan], strict=True)):
            row = VGroup(
                label(name, 34, color, bold=True),
                label(str(CHANNELS[i]), 36),
                label("×", 30, T.muted),
                label(f"({WEIGHTS[i]})", 34, color),
            ).arrange(RIGHT, buff=0.42)
            row.move_to(3.5 * LEFT + (1 - i) * 1.32 * UP)
            lines.add(row)
        self.play(FadeIn(lines), run_time=1.1)
        self.wait(0.6)
        running = None
        products = VGroup()
        for i, value in enumerate(PRODUCTS):
            term = label(f"{value:+}", 36, T.amber, mono=True).move_to((1 - i) * 1.32 * UP)
            self.play(carry(lines[i][1:], term), run_time=0.85)
            terms = label(f"sum = {sum(PRODUCTS[: i + 1])}", 34, T.cyan, mono=True).move_to(
                3.7 * RIGHT
            )
            self.play(
                FadeIn(terms) if i == 0 else ReplacementTransform(running, terms), run_time=0.65
            )
            running = terms
            products.add(term)
            self.wait(0.4)
        diagram = VGroup(lines, products, running)
        answer = label(f"One 1 × 1 filter gives 6 − 3 + 4 = {TOTAL}", 30, T.green).move_to(3 * DOWN)
        self.play(FadeIn(answer))
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
