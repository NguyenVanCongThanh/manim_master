from logic import MIDDLE, SUPPORT, WINDOWS
from manim import DOWN, RIGHT, UP, Create, Dot, FadeIn, Indicate, Scene, Transform, VGroup

from vizworkspace.choreography.transfers import carry, outline
from vizworkspace.components.math.grid import numeric_grid
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Receptive fields", 39, bold=True).move_to(3.15 * UP)
        question = label("How far can one output see?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)

        def plane(n, x):
            return numeric_grid([[None] * n for _ in range(n)], pitch=0.79).move_to(x * RIGHT)

        src = plane(5, -4.15)
        mid = plane(3, 0.65)
        out = plane(1, 4.45)
        self.play(*(FadeIn(g) for g in (src, mid, out)))
        self.wait(0.65)
        dot = Dot(out.get_center(), radius=0.19, color=T.amber)
        self.play(FadeIn(dot))
        centers = VGroup(
            *(Dot(mid.slot(*pos).get_center(), radius=0.12, color=T.amber) for pos in MIDDLE)
        )
        self.play(carry(dot, centers), run_time=1.4)
        box = None
        seen = set()
        for i, window in enumerate(WINDOWS):
            corner = outline(src, window, T.cyan)
            marks = VGroup(
                *(
                    Dot(src.slot(*p).get_center(), radius=0.12, color=T.cyan)
                    for p in window
                    if p not in seen
                )
            )
            seen.update(window)
            self.play(
                Create(corner) if not i else Transform(box, corner),
                Indicate(centers[i]),
                FadeIn(marks),
                run_time=0.53,
            )
            if not i:
                box = corner
        self.play(Transform(box, outline(src, SUPPORT, T.green)))
        diagram = VGroup(src, mid, out, box)
        answer = label(
            f"One output depends on up to {len(SUPPORT)} input pixels", 29, T.green
        ).move_to(3 * DOWN)
        self.play(FadeIn(answer), run_time=0.65)
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
