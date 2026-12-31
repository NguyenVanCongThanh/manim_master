from logic import BOXES, COMMON, IOU, KEEP, OVERLAP, SCORES, THRESHOLD, UNION
from manim import DOWN, RIGHT, UP, Create, FadeIn, FadeOut, Rectangle, Scene, VGroup

from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Suppressing duplicate boxes", 39, bold=True).move_to(3.15 * UP)
        question = label("Should both detections survive?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)

        def rect(bounds, color):
            l, t, r, b = bounds
            return Rectangle(width=r - l, height=b - t, color=color, stroke_width=6).move_to(
                [-5.6 + (l + r) / 2, 1 - (t + b) / 2, 0]
            )

        a, b = [rect(bounds, col) for bounds, col in zip(BOXES, [T.green, T.amber], strict=True)]
        a_label = label(f"A  {SCORES[0]}", 28, T.green).next_to(a, UP)
        b_label = label(f"B  {SCORES[1]}", 28, T.amber).next_to(b, DOWN)
        self.play(Create(a), FadeIn(a_label))
        self.play(Create(b), FadeIn(b_label))
        overlap = rect(OVERLAP, T.cyan).set_stroke(width=0).set_fill(T.cyan, 0.5)
        area = label(f"Intersection   {COMMON}", 30, T.cyan).move_to(3 * RIGHT + UP)
        self.play(FadeIn(overlap), FadeIn(area), run_time=1.2)
        union = label(f"Union   {UNION}", 30).move_to(3 * RIGHT)
        self.play(FadeIn(union), run_time=1.1)
        ratio = label(f"IoU = {COMMON}/{UNION} = {IOU:.2f}", 32, T.amber).move_to(3 * RIGHT + DOWN)
        self.play(FadeIn(ratio), run_time=1.2)
        self.wait(1)
        if 1 not in KEEP:
            self.play(FadeOut(b), FadeOut(b_label), FadeOut(overlap), run_time=1.3)
        diagram = VGroup(a, a_label, area, union, ratio)
        answer = label(
            f"IoU exceeds {THRESHOLD:.2f}. Keep the higher score, A.", 28, T.green
        ).move_to(3 * DOWN)
        self.play(FadeIn(answer))
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
