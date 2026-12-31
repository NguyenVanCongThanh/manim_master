import functools
import operator

from logic import K, Q, products
from manim import (
    DOWN,
    RIGHT,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    ReplacementTransform,
    Scene,
    Transform,
    VGroup,
    Write,
)

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint

BLUE = "#60D9FF"
GOLD = "#FFC872"
MINT = "#95F3C7"


def math(tex, x, y, c=T.white, size=49):
    return MathTex(tex, font_size=size, color=c).move_to([x, y, 0])


class Main(Scene):
    def construct(self):
        self.camera.background_color = "#0B1320"
        q = IndexedGrid(Q, size=45).move_to([-4.72, -1, 0])
        k = IndexedGrid(K.T, size=45).move_to([-1.75, 1.54, 0])
        s = IndexedGrid([[None] * 3 for _ in range(3)]).move_to([-1.75, -1, 0])
        dots = [
            [Dot(s.slot(i, j).get_center(), radius=0.046, color="#516582") for j in range(3)]
            for i in range(3)
        ]
        address = math(r"S_{23}", -4.72, 1.54, MINT, 54)
        title = label("One attention score", 34, bold=True).move_to([3.25, 2.91, 0])
        self.add(
            title,
            math("Q", -4.72, 0.84, BLUE),
            math(r"K^\top", -1.75, 2.95, GOLD),
            math(r"S=QK^\top", -1.75, -3.32, size=30),
            address,
        )
        self.play(
            FadeIn(q),
            FadeIn(k),
            FadeIn(s),
            FadeIn(VGroup(*functools.reduce(operator.iadd, dots, []))),
            run_time=0.85,
        )
        self.guide = math(r"q_2\cdot k_3", 3.25, 1.88, size=45)
        self.guide[0][:2].set_color(BLUE)
        self.guide[0][3:].set_color(GOLD)
        line = Line(
            q.get_right() + RIGHT * 0.04, s.slot(1, 2).get_center(), color=BLUE, stroke_width=2
        )
        drop = Line(
            k.slot(1, 2).get_bottom() + DOWN * 0.05,
            s.slot(1, 2).get_center(),
            color=GOLD,
            stroke_width=2,
        )
        box = s.slot(1, 2).copy().set_stroke(MINT, 2).scale(0.83)
        self.play(
            q.row(1).animate.set_color(BLUE),
            k.column(2).animate.set_color(GOLD),
            Write(self.guide),
            run_time=1,
        )
        self.play(Create(line), Create(drop), Create(box), run_time=0.85)
        self.wait(0.45)
        self.play(FadeOut(line), FadeOut(drop), run_time=0.35)
        checkpoint(
            self,
            "intersection",
            query=q,
            keys=k,
            scores=s,
            title=title,
            guide=self.guide,
            address=address,
        )
        result = self.compute(q, k, 2, s, dots, 1)
        self.wait(0.35)
        next_formula = math(r"q_2\cdot k_2", 3.25, 1.88, size=45)
        next_formula[0][:2].set_color(BLUE)
        next_formula[0][3:].set_color(GOLD)
        self.play(
            Transform(self.guide, next_formula),
            Transform(address, math("S_{22}", -4.72, 1.54, MINT, 54)),
            box.animate.move_to(s.slot(1, 1)),
            k.column(2).animate.set_color(T.white),
            k.column(1).animate.set_color(GOLD),
            run_time=0.8,
        )
        other = self.compute(q, k, 1, s, dots, 0.42)
        first = math(str(sum(products(Q, K, 1, 0))), *s.slot(1, 0).get_center()[:2], MINT, 45)
        self.play(
            FadeOut(self.guide),
            FadeOut(box),
            FadeOut(dots[1][0]),
            FadeIn(first),
            Transform(address, math(r"S_{2,:}", -4.72, 1.54, MINT, 48)),
            k.column(1).animate.set_color(T.white),
            run_time=0.7,
        )
        raw = VGroup(first, other, result)
        equation = math(r"\frac{[1,\;1,\;2]}{\sqrt{2}}", 3.25, 0.42, size=53)
        self.play(
            Write(label("Divide by the square root of 2", 22, T.muted).move_to([3.25, 1.78, 0])),
            ReplacementTransform(raw.copy(), equation),
            run_time=1.2,
        )
        self.play(Write(math(r"\approx [0.71,\;0.71,\;1.41]", 3.25, -1.1, MINT, 40)), run_time=0.9)
        self.wait(1.55)

    def compute(self, q, k, j, s, dots, tempo):
        values = products(Q, K, 1, j)
        pairs = VGroup()
        totals = VGroup()
        for i, y in enumerate([0.62, -0.52]):
            a = q.cell(1, i).copy()
            b = k.cell(i, j).copy()
            signs = VGroup(math(r"\times", 2.55, y), math("=", 4.22, y))
            pairs.add(VGroup(a, b, signs))
            totals.add(math(str(values[i]), 5.23, y, MINT))
        for idx, x in [(1, 3.39), (0, 1.72)]:
            if idx == 0:
                # Take the query below the grid, keeping the previous score clear.
                self.play(
                    *(
                        p[idx].animate.shift(RIGHT * dx + DOWN * 0.45)
                        for p, dx in zip(pairs, [-0.45, 0.45], strict=True)
                    ),
                    run_time=0.22 * tempo,
                )
                self.play(*(p[idx].animate.set_y(-2.69) for p in pairs), run_time=0.28 * tempo)
                self.play(
                    *(
                        p[idx].animate.move_to([u, -2.69, 0])
                        for p, u in zip(pairs, [0.83, 1.72], strict=True)
                    ),
                    run_time=0.65 * tempo,
                )
            self.play(
                LaggedStart(
                    *(
                        p[idx].animate.move_to([x, y, 0]).scale(1.08)
                        for p, y in zip(pairs, [0.62, -0.52], strict=True)
                    ),
                    lag_ratio=0.22,
                ),
                run_time=(0.65 if idx == 0 else 1.1) * tempo,
            )
        self.play(*(Write(p[2]) for p in pairs), run_time=0.6 * tempo)
        self.wait(0.3 * tempo)
        self.play(
            LaggedStart(*(FadeIn(t, shift=RIGHT * 0.18) for t in totals), lag_ratio=0.6),
            run_time=1.25 * tempo,
        )
        self.wait(0.3 * tempo)
        terms = VGroup(*(t.copy() for t in totals))
        plus = math("+", 2.6, -1.96)
        eq = math("=", 4.22, -1.96)
        answer = math(str(sum(values)), 5.23, -1.96, MINT, 48)
        self.play(
            LaggedStart(
                *(
                    t.animate.move_to([x, -1.96, 0])
                    for t, x in zip(terms, [1.72, 3.39], strict=True)
                ),
                lag_ratio=0.35,
            ),
            Write(plus),
            run_time=1.2 * tempo,
        )
        self.play(Write(eq), Write(answer), run_time=0.8 * tempo)
        checkpoint(
            self,
            f"products {j}",
            inputs=pairs,
            products=totals,
            terms=terms,
            answer=answer,
            scores=s,
        )
        self.wait(0.35 * tempo)
        self.play(FadeOut(VGroup(pairs, totals, terms, plus, eq)), run_time=0.5 * tempo)
        if j == 1:
            self.play(
                answer.animate.move_to([s.slot(1, j).get_x(), -1.53, 0]), run_time=1.05 * tempo
            )
        self.play(
            FadeOut(dots[1][j]),
            answer.animate.move_to(s.slot(1, j)).scale(45 / 48),
            run_time=1.25 * tempo,
        )
        return answer
