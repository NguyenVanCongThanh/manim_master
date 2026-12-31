from logic import (
    BLUR_DICE,
    BLUR_OVERLAY,
    CHECKER_OVERLAP,
    CLEAN_OVERLAP,
    LOCAL_Z,
    SHARP_OVERLAY,
)
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    FadeIn,
    FadeOut,
    Scene,
    VGroup,
)

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.spatial import SplitCompareRaster
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


def _overlap_grid(counts, pitch=0.62):
    palette = {1: "#1E3A5F", 2: "#B45309", 4: "#BE123C"}
    fills = [[palette.get(int(v), "#475569") for v in row] for row in counts]
    return IndexedGrid(
        counts.astype(int).tolist(),
        pitch=pitch,
        size=24,
        brackets=False,
        renderer="text",
        fills=fills,
        slot_stroke_color="#64748B",
        slot_stroke_width=1.2,
    )


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Decoder & Lost Detail", 34, T.white, bold=True, limit=7.5).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        sub = label("Up-conv overlap & bottleneck blur", 18, T.amber, mono=True, limit=5.0).move_to(
            [6.05, 3.08, 0], aligned_edge=RIGHT
        )
        self.add(title, sub)

        # Beat 1: Clean (k=2, s=2) vs Checkerboard overlap (k=3, s=2)
        g_clean = _overlap_grid(CLEAN_OVERLAP, pitch=0.68).move_to([-3.2, 0.15, 0])
        g_clean_t = label("k=2, stride=2  (uniform 1×)", 19, T.cyan, mono=True, limit=4.4).next_to(
            g_clean, UP, buff=0.22
        )
        g_clean_b = label("Clean expansion (2×2 → 4×4)", 18, T.muted, limit=4.4).next_to(
            g_clean, DOWN, buff=0.2
        )

        g_chk = _overlap_grid(CHECKER_OVERLAP, pitch=0.58).move_to([3.2, 0.15, 0])
        g_chk_t = label("k=3, stride=2  (1× / 2× / 4×)", 19, T.red, mono=True, limit=4.6).next_to(
            g_chk, UP, buff=0.22
        )
        g_chk_b = label("Uneven overlap → checkerboard risk", 18, T.red, limit=4.6).next_to(
            g_chk, DOWN, buff=0.2
        )

        note1 = label(
            "3D U-Net pairs 2×2×2 up-conv (or trilinear) with 3×3×3 convs",
            20,
            T.white,
            limit=11.0,
        ).move_to([0.0, -2.92, 0])

        self.play(FadeIn(g_clean), FadeIn(g_clean_t), FadeIn(g_clean_b), run_time=1.0)
        self.wait(1.6)
        self.play(FadeIn(g_chk), FadeIn(g_chk_t), FadeIn(g_chk_b), FadeIn(note1), run_time=1.2)
        checkpoint(
            self,
            "overlap_compare",
            title=title,
            clean=VGroup(g_clean, g_clean_t),
            checker=VGroup(g_chk, g_chk_t),
            note=note1,
        )
        self.wait(3.2)

        # Beat 2-3: Real liver ROI split comparison — Sharp GT vs 2x8x8 bottleneck round-trip
        self.play(
            FadeOut(g_clean),
            FadeOut(g_clean_t),
            FadeOut(g_clean_b),
            FadeOut(g_chk),
            FadeOut(g_chk_t),
            FadeOut(g_chk_b),
            FadeOut(note1),
            run_time=0.7,
        )

        cmp = SplitCompareRaster(
            SHARP_OVERLAY,
            BLUR_OVERLAY,
            pitch=0.062,
            split=0.50,
            divider_color=T.amber,
        ).move_to([0.0, 0.12, 0])

        left_lbl = (
            label("Original liver mask", 20, T.green, bold=True, limit=3.8)
            .next_to(cmp, LEFT, buff=0.45)
            .shift(UP * 0.5)
        )
        left_sub = label("16×64×64 full detail", 17, T.muted, mono=True, limit=3.8).next_to(
            left_lbl, DOWN, buff=0.14
        )
        right_lbl = (
            label("Bottleneck round-trip", 20, T.amber, bold=True, limit=4.0)
            .next_to(cmp, RIGHT, buff=0.45)
            .shift(UP * 0.5)
        )
        right_sub = label(
            f"2×8×8 → 16×64×64\nDice {BLUR_DICE:.3f}",
            17,
            T.amber,
            mono=True,
            limit=3.8,
        ).next_to(right_lbl, DOWN, buff=0.14)
        top_slice = label(
            f"Real CT ROI slice {LOCAL_Z}/15", 18, T.muted, mono=True, limit=4.5
        ).next_to(cmp, UP, buff=0.18)
        note2 = label(
            "Upsampling alone restores size — not sharp organ edges",
            22,
            T.amber,
            bold=True,
            limit=11.0,
        ).move_to([0.0, -2.95, 0])

        self.play(
            FadeIn(cmp),
            FadeIn(top_slice),
            FadeIn(left_lbl),
            FadeIn(left_sub),
            FadeIn(right_lbl),
            FadeIn(right_sub),
            run_time=1.0,
        )
        self.wait(1.0)
        self.play(cmp.animate_split(0.18), run_time=2.4)
        self.wait(0.8)
        self.play(cmp.animate_split(0.82), run_time=2.4)
        self.play(cmp.animate_split(0.45), FadeIn(note2), run_time=1.4)
        checkpoint(
            self,
            "split_compare",
            title=title,
            left=VGroup(left_lbl, left_sub),
            right=VGroup(right_lbl, right_sub),
            note=note2,
        )
        self.wait(max(2.6, 27.0 - self.time))
