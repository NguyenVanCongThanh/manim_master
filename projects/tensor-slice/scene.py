import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    OUT,
    Create,
    FadeIn,
    FadeOut,
    MathTex,
    ReplacementTransform,
    SurroundingRectangle,
    ThreeDScene,
    Transform,
)

from vizworkspace.components.math.tensor import TensorStack
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(ThreeDScene):
    def construct(self):
        data = np.arange(24).reshape(2, 3, 4)
        teal, peach = "#70E2CF", "#FFBC76"
        planes = TensorStack(data, [teal, peach])
        self.camera.background_color = "#101225"
        title = label("Slice a tensor", 34, bold=True).move_to([-6.1, 3.05, 0], aligned_edge=LEFT)
        shape = MathTex(r"T:\ 2\times3\times4", font_size=40).move_to([4.2, 3, 0])
        note = label("One visible plane. What lies behind it?", 24).shift(DOWN * 3.16)
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES)
        self.add_fixed_in_frame_mobjects(title, shape, note)
        self.add(planes[1], planes[0])
        self.wait(0.8)
        self.wait(0.9)
        self.move_camera(phi=36 * DEGREES, theta=-79 * DEGREES, run_time=1.15)
        checkpoint(self, "tilt", fixed={"title": title, "note": note, "shape": shape}, stack=planes)
        self.move_camera(phi=68 * DEGREES, theta=-67 * DEGREES, run_time=1.05)
        self.play(*planes.separate(2.3), FadeOut(note), run_time=1.5)
        legend = [
            label(f"T[{i}]", 26, c, mono=True).move_to([-4.6, y, 0])
            for i, (c, y) in enumerate([(teal, 1.25), (peach, -1.25)])
        ]
        self.add_fixed_in_frame_mobjects(*legend)
        self.move_camera(theta=-105 * DEGREES, run_time=2)
        checkpoint(
            self,
            "separation",
            fixed={"title": title, "shape": shape, "top": legend[0], "bottom": legend[1]},
            stack=planes,
        )
        self.wait(0.6)
        self.play(FadeOut(planes[0], shift=0.42 * OUT), FadeOut(legend[0]), run_time=1.25)
        self.play(planes[1].animate.shift(1.35 * OUT), run_time=0.85)
        self.move_camera(phi=0, theta=-90 * DEGREES, run_time=1.8)
        plane = planes[1]
        self.play(
            Transform(shape, MathTex(r"T[1]:\ 3\times4", font_size=40).move_to(shape)),
            FadeOut(legend[1]),
            plane.animate.shift(LEFT * 2.45),
            run_time=1.15,
        )
        question = label("Row 1, column 2", 28, bold=True).move_to([3, 1.07, 0])
        index = label("Zero-based indices", 21, T.muted).move_to([3, 0.4, 0])
        self.play(FadeIn(question), FadeIn(index))
        self.play(
            *(
                plane.slot(r, c).animate.set_fill(opacity=0.54)
                for r in range(3)
                for c in range(4)
                if r != 1
            ),
            run_time=0.75,
        )
        self.play(
            *(plane.slot(1, c).animate.set_fill(opacity=0.54) for c in (0, 1, 3)), run_time=0.75
        )
        mark = SurroundingRectangle(plane.slot(1, 2), buff=0.04, color=peach)
        answer = MathTex(r"T[1,1,2]", "=", str(data[1, 1, 2]), font_size=46).move_to([3, -0.7, 0])
        answer[2].set_color(peach)
        self.play(Create(mark), run_time=0.7)
        # Leave the selected tile legible while the other entries recede.
        self.play(
            *(
                plane.cell(r, c).animate.set_opacity(0.1)
                for r in range(3)
                for c in range(4)
                if (r, c) != (1, 2)
            ),
            run_time=0.32,
        )
        self.play(
            ReplacementTransform(
                plane.cell(1, 2).copy().set_color(peach), answer[2], path_arc=0.52
            ),
            run_time=1.1,
        )
        self.play(FadeIn(answer[:2]), run_time=0.4)
        checkpoint(self, "slice", plane=plane, answer=answer, question=question, index=index)
        self.wait(2)
