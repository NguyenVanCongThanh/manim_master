from logic import (
    BLUR_DICE,
    BLUR_OVERLAY,
    CONCAT_SAME,
    CONCAT_VALID,
    ENC_CROPPED,
    ENC_FEAT_VALID,
    SHARP_OVERLAY,
)
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Rectangle,
    Scene,
    VGroup,
)

from vizworkspace.choreography.network import copy_along_skip, route_skip_arc
from vizworkspace.components.spatial import SplitCompareRaster, TensorBlock, UNetDiagram
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("Skip Connections (Concat)", 34, T.white, bold=True, limit=7.5).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        sub = label("Copy high-res detail across the U", 18, T.green, mono=True, limit=5.0).move_to(
            [6.05, 3.08, 0], aligned_edge=RIGHT
        )
        self.add(title, sub)

        # Beat 1: U-Net level 1 copy_along_skip
        stages = [(32, 16, 64, 64), (64, 8, 32, 32), (128, 4, 16, 16)]
        diag = UNetDiagram(
            stages=stages, bottleneck=(256, 2, 8, 8), x_step=1.62, y_step=1.18
        ).move_to([0.0, 0.1, 0])
        diag.focus_only(["enc_1", "dec_1", "skip_1"], dim_opacity=0.18)
        diag.blocks["skip_1"].set_opacity(0.0)
        arc1 = route_skip_arc(
            diag.blocks["enc_1"], diag.blocks["skip_1"], color=T.green, stroke_width=3.6
        )
        b1_note = label(
            "Level 1: encoder keeps running while a copy bridges to decoder",
            20,
            T.green,
            limit=10.5,
        ).move_to([0.0, -2.92, 0])

        self.play(FadeIn(diag), run_time=0.9)
        self.play(Create(arc1), FadeIn(b1_note), run_time=1.0)
        self.play(
            copy_along_skip(diag.blocks["enc_1"], diag.blocks["skip_1"], path_arc=-0.10),
            run_time=1.5,
        )
        checkpoint(self, "skip_bridge", title=title, diagram=diag, note=b1_note)
        self.wait(1.6)

        # Beat 2: Explicit Concat (NOT Add!) along channel axis
        self.play(FadeOut(diag), FadeOut(arc1), FadeOut(b1_note), run_time=0.6)

        enc_b = TensorBlock(
            0.72, 1.45, 0.38, color=T.green, title="Skip C=64", subtitle="8×32×32"
        ).move_to([-4.35, 0.55, 0])
        dec_b = TensorBlock(
            0.72, 1.45, 0.38, color=T.amber, title="Up C=64", subtitle="8×32×32"
        ).move_to([-2.55, 0.55, 0])
        plus_sym = label("CONCAT", 18, T.white, mono=True, bold=True, limit=1.6).move_to(
            [-3.45, 2.08, 0]
        )
        cat_arrow = Arrow([-1.75, 0.55, 0], [-0.95, 0.55, 0], color=T.white, stroke_width=3.0)

        joined_l = TensorBlock(0.60, 1.45, 0.38, color=T.green).move_to([-0.15, 0.55, 0])
        joined_r = TensorBlock(0.60, 1.45, 0.38, color=T.amber).next_to(joined_l, RIGHT, buff=0.04)
        joined_lbl = label(
            f"C={CONCAT_SAME.shape[0]}  (64 + 64)", 20, T.white, mono=True, bold=True, limit=3.2
        ).next_to(VGroup(joined_l, joined_r), UP, buff=0.18)
        joined_sub = label("8×32×32  (not added!)", 18, T.green, mono=True, limit=3.2).next_to(
            VGroup(joined_l, joined_r), DOWN, buff=0.18
        )

        conv_arrow = Arrow([1.55, 0.55, 0], [3.05, 0.55, 0], color=T.cyan, stroke_width=3.0)
        conv_lbl = label("2× Conv3d", 17, T.cyan, mono=True, limit=1.8).next_to(
            conv_arrow, UP, buff=0.14
        )
        out_b = TensorBlock(
            0.72, 1.45, 0.38, color=T.amber, title="C=64", subtitle="8×32×32"
        ).move_to([4.25, 0.55, 0])

        self.play(FadeIn(enc_b), FadeIn(dec_b), FadeIn(plus_sym), run_time=1.0)
        self.play(
            Create(cat_arrow),
            copy_along_skip(enc_b, joined_l, path_arc=-0.15),
            copy_along_skip(dec_b, joined_r, path_arc=0.15),
            FadeIn(joined_lbl),
            FadeIn(joined_sub),
            run_time=1.5,
        )
        self.play(Create(conv_arrow), FadeIn(conv_lbl), FadeIn(out_b), run_time=1.1)
        checkpoint(
            self,
            "concat_channels",
            title=title,
            inputs=VGroup(enc_b, dec_b, plus_sym),
            joined=VGroup(joined_l, joined_r, joined_lbl, joined_sub),
            output=out_b,
        )
        self.wait(1.8)

        # Beat 3: Classic 2016 Copy & Crop vs Modern Same-padded
        crop_box_outer = Rectangle(
            width=2.0,
            height=1.35,
            stroke_color=T.muted,
            stroke_width=2.0,
            fill_color="#182238",
            fill_opacity=0.9,
        ).move_to([-3.25, -1.85, 0])
        crop_box_inner = DashedVMobject(
            Rectangle(width=1.42, height=0.95, stroke_color=T.green, stroke_width=2.6).move_to(
                crop_box_outer.get_center()
            ),
            num_dashes=18,
        )
        crop_lbl = label(
            f"2016 valid conv: crop\n{ENC_FEAT_VALID.shape[1]}×{ENC_FEAT_VALID.shape[2]}×{ENC_FEAT_VALID.shape[3]} → "
            f"{ENC_CROPPED.shape[1]}×{ENC_CROPPED.shape[2]}×{ENC_CROPPED.shape[3]}",
            17,
            T.muted,
            mono=True,
            limit=4.8,
        ).move_to([-3.25, -2.98, 0])

        same_box = Rectangle(
            width=1.42,
            height=0.95,
            stroke_color=T.cyan,
            stroke_width=2.6,
            fill_color="#10253A",
            fill_opacity=0.9,
        ).move_to([3.25, -1.85, 0])
        same_lbl = label(
            f"Modern padding=1:\nshapes match ({CONCAT_VALID.shape[1]}×{CONCAT_VALID.shape[2]}×{CONCAT_VALID.shape[3]})",
            17,
            T.cyan,
            mono=True,
            limit=4.8,
        ).move_to([3.25, -2.98, 0])

        self.play(
            FadeIn(crop_box_outer),
            Create(crop_box_inner),
            FadeIn(crop_lbl),
            FadeIn(same_box),
            FadeIn(same_lbl),
            run_time=1.3,
        )
        self.wait(3.2)

        # Beat 4: Boundary restoration visual callback
        self.play(
            FadeOut(
                VGroup(
                    enc_b,
                    dec_b,
                    plus_sym,
                    cat_arrow,
                    joined_l,
                    joined_r,
                    joined_lbl,
                    joined_sub,
                    conv_arrow,
                    conv_lbl,
                    out_b,
                )
            ),
            FadeOut(VGroup(crop_box_outer, crop_box_inner, crop_lbl, same_box, same_lbl)),
            run_time=0.6,
        )
        cmp = SplitCompareRaster(
            BLUR_OVERLAY, SHARP_OVERLAY, pitch=0.068, split=0.50, divider_color=T.green
        ).move_to([0.0, 0.12, 0])
        ll = label(
            f"Without skip detail\nDice {BLUR_DICE:.3f}", 19, T.amber, mono=True, limit=3.6
        ).next_to(cmp, LEFT, buff=0.35)
        rl = label(
            "With fine edge detail\n(target reference)", 19, T.green, mono=True, limit=3.6
        ).next_to(cmp, RIGHT, buff=0.35)
        end_note = label(
            "Semantic context from the bottom + edges from skips = sharp 3D masks",
            20,
            T.green,
            bold=True,
            limit=11.4,
        ).move_to([0.0, -2.92, 0])
        self.play(FadeIn(cmp), FadeIn(ll), FadeIn(rl), FadeIn(end_note), run_time=1.0)
        self.play(cmp.animate_split(0.12), run_time=2.2)
        checkpoint(self, "restored", title=title, left=ll, right=rl, note=end_note)
        self.wait(max(2.6, 28.5 - self.time))
