import json
import os

from manim import (
    LEFT,
    RIGHT,
    UP,
    Create,
    FadeIn,
    FadeOut,
    Line,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Transform,
    VGroup,
)

from vizworkspace.design.theme import T, label
from vizworkspace.design.timing import REVEAL
from vizworkspace.qa.layout import audit


def panel(w, h, color=T.cyan, fill=T.surface, radius=0.14):
    return RoundedRectangle(
        width=w,
        height=h,
        corner_radius=radius,
        stroke_color=color,
        stroke_width=T.strokes.normal,
        fill_color=fill,
        fill_opacity=1,
    )


class TitleBlock(VGroup):
    def __init__(self, title, series="01    /    THUẬT TOÁN"):
        super().__init__(
            label(series, 18, T.cyan, bold=True).move_to([-6.25, 3.36, 0], aligned_edge=LEFT),
            label(title, 34, bold=True, limit=12.4).move_to([-6.25, 2.72, 0], aligned_edge=LEFT),
            Line(
                [-6.25, 2.21, 0],
                [6.25, 2.21, 0],
                color=T.border_subtle,
                stroke_width=T.strokes.normal,
            ),
        )


class Caption(VGroup):
    def __init__(self, text):
        super().__init__(
            panel(12.5, 0.85, T.border_default, fill=T.surface), label(text, 24, limit=11.9)
        )
        self.shift(UP * -3.02)


class Lesson(Scene):
    def setup(self):
        self.camera.background_color = T.bg
        self.groups = {}
        self.checkpoints = []

    def header(self, title, series):
        self.title = TitleBlock(title, series)
        self.add(self.title)

    def checkpoint(self, **objects):
        record = {"time": round(self.time, 3), "issues": audit({"header": self.title, **objects})}
        self.checkpoints.append(record)
        if path := os.getenv("VIZ_LAYOUT"):
            with open(path, "w") as f:
                json.dump(self.checkpoints, f)

    def page(self, number, heading, body, caption, seconds=10, focus=()):
        """Keep the chapter title stable as each diagram replaces its predecessor."""
        start = self.time
        if self.groups:
            self.play(*(FadeOut(o, shift=0.1 * UP) for o in self.groups.values()), run_time=0.35)
        head = VGroup(
            label(f"{number:02}", 22, T.cyan, mono=True),
            label(heading, 26, T.white, bold=True, limit=11),
        ).arrange(RIGHT, buff=0.28)
        head.move_to([-6.2, 1.68, 0], aligned_edge=LEFT)
        body.scale(min(1, 12.2 / body.width, 3.25 / body.height)).move_to([0, -0.6, 0])
        note = Caption(caption)
        self.groups = {"step": head, "diagram": body, "caption": note}
        self.play(FadeIn(head), FadeIn(body, shift=0.14 * UP), run_time=REVEAL)
        self.play(FadeIn(note), run_time=0.4)
        self.checkpoint(**self.groups)
        if focus:
            self.wait(1.2)

            def outline(target):
                return SurroundingRectangle(
                    target,
                    buff=0.07,
                    color=T.yellow,
                    stroke_width=T.strokes.emphasis,
                    corner_radius=0.06,
                )

            box = outline(focus[0])
            self.play(Create(box), run_time=0.55)
            for target in focus[1:]:
                self.wait(1.35)
                self.play(Transform(box, outline(target)), run_time=0.65)
            self.wait(1)
            self.play(FadeOut(box), run_time=0.35)
        self.wait(max(0.1, seconds - (self.time - start)))
