import numpy as np
from logic import END, FLOW, START
from manim import (
    DOWN,
    RIGHT,
    UP,
    Arrow,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    LaggedStart,
    Polygon,
    Scene,
    VGroup,
    linear,
)

from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Optical flow", 39, bold=True).move_to(3.15 * UP)
        question = label("Where did the corner move?", 26, T.muted).move_to(2.45 * UP)
        self.add(title, question)

        def at(point):
            x, y = point
            return np.array([x - 5.6, 2.37 - y * 0.87, 0])

        dots = VGroup(
            *(Dot(at(p), radius=0.028, color=T.muted) for p in np.ndindex(8, 5) if p[1] > 0)
        )
        shape = Polygon(*map(at, START), color=T.cyan, fill_opacity=0.33)
        ghost = DashedVMobject(shape.copy().set_fill(opacity=0).set_color(T.muted), num_dashes=24)
        self.play(FadeIn(dots), Create(shape), run_time=1.2)
        self.wait(0.65)
        self.add(ghost)
        self.play(shape.animate.shift(at(END[0]) - at(START[0])), run_time=2, rate_func=linear)
        arrows = VGroup(
            *(
                Arrow(
                    at(a),
                    at(b),
                    buff=0,
                    color=T.amber,
                    stroke_width=5,
                    max_tip_length_to_length_ratio=0.065,
                )
                for a, b in zip(START, END, strict=True)
            )
        )
        self.play(LaggedStart(*(Create(a) for a in arrows), lag_ratio=0.25), run_time=2.2)
        vector = label(f"Δx = +{FLOW[0, 0]}   Δy = +{FLOW[0, 1]}", 31, T.amber, mono=True).move_to(
            3.65 * RIGHT
        )
        self.play(FadeIn(vector))
        diagram = VGroup(dots, ghost, shape, arrows, vector)
        answer = label("All four corners move right 3 and down 2", 29, T.green).move_to(3 * DOWN)
        self.play(FadeIn(answer))
        checkpoint(self, "answer", title=title, question=question, diagram=diagram, answer=answer)
        self.wait(max(2.2, 11.5 - self.time))
