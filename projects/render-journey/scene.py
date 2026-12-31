import itertools

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    CubicBezier,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MoveAlongPath,
    MovingCameraScene,
    Restore,
    VGroup,
)

from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(MovingCameraScene):
    def construct(self):
        self.camera.background_color = "#091922"
        stops = [LEFT * 5.15, LEFT * 1.9, RIGHT * 1.42, RIGHT * 5]
        title = label("When can a render replace the final?", 33, bold=True).shift(UP * 2.92)
        words = VGroup(
            *(
                label(name, 23, T.muted, mono=True).move_to(point + 0.6 * UP)
                for name, point in zip(
                    ["scene.py", "staging", "probe", "final"], stops, strict=True
                )
            )
        )
        tracks = VGroup(
            *(Line(a, b, color="#416475", stroke_width=3) for a, b in itertools.pairwise(stops))
        )
        ticks = VGroup(*(Dot(p, 0.065, color=T.muted) for p in stops))
        old = Dot(stops[3], 0.18, color=T.amber)
        tag = label("previous", 22, T.amber).move_to(stops[3] - 0.55 * UP)
        self.add(title, tracks, ticks, words, old, tag)
        self.wait(0.65)
        candidate = Dot(stops[0], 0.165, color=T.cyan)
        note = label("Render into a temporary directory", 26).shift(2.53 * DOWN)
        self.play(FadeIn(candidate), FadeIn(note), run_time=0.7)
        self.play(candidate.animate.move_to(stops[1]), run_time=1.6)
        self.wait(0.6)
        self.play(
            candidate.animate.move_to(stops[2]),
            FadeOut(note),
            FadeOut(title),
            FadeOut(words[0]),
            FadeOut(words[3]),
            FadeOut(tag),
            run_time=1.3,
        )
        self.camera.frame.save_state()
        self.play(self.camera.frame.animate.set(width=7.25).move_to(RIGHT * 0.13), run_time=1.3)
        check = label("probe(video, profile, duration)", 16, T.white, mono=True).shift(DOWN * 0.68)
        self.play(FadeIn(check), run_time=0.5)
        checkpoint(self, "probe", code=check, probe=words[2], candidate=candidate)
        error = label("Duration outside range", 17, T.red).shift(DOWN * 1.26)
        self.play(candidate.animate.set_color(T.red), FadeIn(error), run_time=0.65)
        self.wait(0.9)
        self.play(FadeOut(check), FadeOut(error), Restore(self.camera.frame), run_time=1.4)
        retry = CubicBezier(stops[2], stops[2] - UP * 2.5, stops[0] - UP * 2.5, stops[0])
        reason = label("Check failed. Keep the old file and retry.", 25).shift(DOWN * 2.7)
        self.play(
            FadeIn(title),
            FadeIn(words[0]),
            FadeIn(words[3]),
            FadeIn(tag),
            Create(retry),
            FadeIn(reason),
            FadeOut(candidate),
            run_time=1,
        )
        pointer = Dot(stops[2], 0.085, color=T.red)
        self.play(MoveAlongPath(pointer, retry), run_time=1.4)
        replacement = Dot(stops[0], 0.165, color=T.cyan)
        self.play(
            FadeOut(pointer), FadeOut(retry), FadeIn(replacement), FadeOut(reason), run_time=0.5
        )
        self.play(replacement.animate.move_to(stops[1]), run_time=0.9)
        self.play(replacement.animate.move_to(stops[2]), run_time=0.9)
        ok = label("Checks passed", 26, T.green).shift(DOWN * 2.55)
        self.play(FadeIn(ok), replacement.animate.set_color(T.green), run_time=0.65)
        backup = label("backup", 22, T.amber).move_to(stops[3] + DOWN * 1.93)
        self.play(old.animate.shift(DOWN * 1.4), FadeOut(tag), FadeIn(backup), run_time=0.85)
        self.play(replacement.animate.move_to(stops[3]), run_time=1.3)
        done = label("The verified file is now final.", 26, T.green).move_to(ok)
        self.play(FadeOut(old), FadeOut(backup), FadeOut(ok), run_time=0.35)
        self.play(FadeIn(done), run_time=0.35)
        checkpoint(self, "promotion", title=title, words=words, result=replacement, caption=done)
        self.wait(1.5)
