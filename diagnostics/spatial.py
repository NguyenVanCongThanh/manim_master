"""Optional rendering probe for shading, occlusion, camera motion and alpha."""

import numpy as np
from manim import DEGREES, LEFT, OUT, RIGHT, UP, Sphere, Square, Surface, Text, ThreeDScene


class SpatialProbe(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=54 * DEGREES, theta=-67 * DEGREES)
        self.add_fixed_in_frame_mobjects(
            Text("Sphere    /    Saddle    /    Crossing planes", font_size=24).shift(UP * 3.16)
        )
        ball = Sphere(
            radius=0.96,
            resolution=(20, 12),
            fill_opacity=1,
            checkerboard_colors=["#55BAC3", "#55BAC3"],
            stroke_width=0.2,
        ).shift(3.6 * LEFT)
        saddle = Surface(
            lambda u, v: np.array([u, v, 0.52 * (u * u - v * v)]),
            u_range=(-1.12, 1.12),
            v_range=(-1.12, 1.12),
            resolution=(16, 16),
            checkerboard_colors=["#EBAC55", "#F7CB83"],
            stroke_width=0.3,
        )
        tile = Square(side_length=1.9, fill_opacity=1, color="#C580FF").shift(3.6 * RIGHT)
        crossing = (
            Square(side_length=1.8, fill_opacity=1, color="#65D6FE")
            .rotate(90 * DEGREES, axis=RIGHT)
            .shift(3.6 * RIGHT)
        )
        self.add(ball, saddle, tile, crossing)
        self.wait(0.5)
        self.move_camera(theta=-105 * DEGREES, run_time=1)
        self.play(crossing.animate.set_fill(opacity=0.45).shift(OUT * 0.3), run_time=0.6)
        self.wait(0.5)
