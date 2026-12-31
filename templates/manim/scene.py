from manim import RIGHT, UP, Create, Dot, FadeIn, Line, MathTex, Scene

from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        origin = -2 * RIGHT - UP
        end = origin + 2 * RIGHT + UP
        title = label("Two coordinates, one point", 32, bold=True).shift(UP * 2.5)
        self.add(
            title,
            Line(origin, origin + 4 * RIGHT),
            Line(origin, origin + 2.5 * UP),
            MathTex("2").next_to(origin + 2 * RIGHT, -UP),
            MathTex("1").next_to(origin + UP, -RIGHT),
        )
        self.wait(0.5)
        self.play(
            Create(Line(origin + 2 * RIGHT, end, color=T.cyan)),
            Create(Line(origin + UP, end, color=T.amber)),
            run_time=1.5,
        )
        point = Dot(end, color=T.green)
        text = MathTex("(2,1)").next_to(point, UP + RIGHT)
        self.play(FadeIn(point), FadeIn(text), run_time=0.5)
        checkpoint(self, "intersection", point=point, text=text, title=title)
        self.wait(1.5)
