import numpy as np
from logic import (
    ALL_ZERO_ACC,
    ALL_ZERO_DICE,
    AORTA_BAL,
    CLASS_NAMES,
    FAST_LIVER,
    FEATURED_Z,
    GT_LIVER,
    LIVER_DICE_3D,
    LIVER_IOU_3D,
    PROBS,
    RGB_OVERLAY_VOL,
    SLICE_INDICES,
    WIN_VOL,
)
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    Group,
    Rectangle,
    ThreeDScene,
    VGroup,
)

from vizworkspace.components.spatial import ErrorMapView, TensorBlock, VolumeSliceStack
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint

BAR_COLORS = [T.muted, T.green, T.purple, T.cyan, T.red]


class Main(ThreeDScene):
    def construct(self):
        self.camera.background_color = T.bg
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        title = label("1×1×1 Head, 3D Mask & Dice", 34, T.white, bold=True, limit=7.8).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        sub = label("Logits → Softmax → 3D Evaluation", 18, T.green, mono=True, limit=4.8).move_to(
            [6.05, 3.08, 0], aligned_edge=RIGHT
        )
        self.add_fixed_in_frame_mobjects(title, sub)

        # Beat 1: 1x1x1 Conv -> Softmax probability bars (~0 -> 11.5 s)
        feat_blk = TensorBlock(
            0.55, 1.5, 0.35, color=T.amber, title="C=32", subtitle="1 voxel column"
        ).move_to([-4.2, 0.15, 0])
        arrow = Arrow([-3.1, 0.15, 0], [-1.7, 0.15, 0], color=T.cyan, stroke_width=3.2)
        op_lbl = label("1×1×1 Conv\n+ Softmax", 18, T.cyan, mono=True, limit=2.3).next_to(
            arrow, UP, buff=0.14
        )

        bars = VGroup()
        for i, (cname, p, col) in enumerate(zip(CLASS_NAMES, PROBS, BAR_COLORS, strict=True)):
            name_t = label(cname, 19, col, bold=(i == 1), limit=2.0).move_to(
                [0.0, 0.0, 0], aligned_edge=RIGHT
            )
            track = Rectangle(
                width=2.8,
                height=0.30,
                stroke_color="#3B4D6B",
                stroke_width=1.0,
                fill_color="#141C30",
                fill_opacity=1,
            ).next_to(name_t, RIGHT, buff=0.25)
            bar = Rectangle(
                width=max(0.06, 2.8 * float(p)),
                height=0.28,
                stroke_width=0,
                fill_color=col,
                fill_opacity=0.95,
            ).align_to(track, LEFT)
            pct = label(f"{p * 100:4.1f}%", 18, col, mono=True, limit=1.2).next_to(
                track, RIGHT, buff=0.18
            )
            bars.add(VGroup(name_t, track, bar, pct))
        bars.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to([2.45, 0.15, 0])
        argmax_note = label(
            "argmax → class 1 (Liver) written to voxel (z, y, x)",
            21,
            T.green,
            mono=True,
            limit=10.5,
        ).move_to([0.0, -2.92, 0])

        self.add_fixed_in_frame_mobjects(feat_blk, arrow, op_lbl)
        self.play(FadeIn(feat_blk), Create(arrow), FadeIn(op_lbl), run_time=1.0)
        self.add_fixed_in_frame_mobjects(bars)
        self.play(FadeIn(bars), run_time=1.4)
        self.add_fixed_in_frame_mobjects(argmax_note)
        self.play(FadeIn(argmax_note), run_time=0.8)
        checkpoint(
            self,
            "softmax_head",
            fixed={"title": title, "feat": feat_blk, "bars": bars, "note": argmax_note},
        )
        self.wait(4.2)

        # Beat 2-3: Real ErrorMapView (TotalSegmentator fast vs reference) + class imbalance
        self.play(
            FadeOut(feat_blk),
            FadeOut(arrow),
            FadeOut(op_lbl),
            FadeOut(bars),
            FadeOut(argmax_note),
            run_time=0.6,
        )

        err_view = ErrorMapView(
            WIN_VOL[FEATURED_Z],
            FAST_LIVER[FEATURED_Z],
            GT_LIVER[FEATURED_Z],
            pitch=0.041,
            vmin=0.0,
            vmax=1.0,
            alpha=0.70,
        ).move_to([-2.95, 0.04, 0])
        err_title = label(
            f"Liver error map  (slice z={FEATURED_Z})", 19, T.white, mono=True, limit=5.2
        ).next_to(err_view, UP, buff=0.18)
        err_leg = ErrorMapView.legend(size=17).next_to(err_view, DOWN, buff=0.22)

        metrics = (
            VGroup(
                label("Full 3D Volume  (30×101×122)", 18, T.muted, mono=True, limit=5.8),
                label(
                    f"3D Dice  =  {LIVER_DICE_3D:.4f}", 28, T.green, mono=True, bold=True, limit=5.8
                ),
                label(f"3D IoU   =  {LIVER_IOU_3D:.4f}", 25, T.cyan, mono=True, limit=5.8),
                label(
                    f"Aorta voxels: {AORTA_BAL['foreground']} / {AORTA_BAL['total']} ({AORTA_BAL['foreground_ratio'] * 100:.2f}%)",
                    18,
                    T.red,
                    mono=True,
                    limit=5.8,
                ),
                label(
                    f"All-zero guess: {ALL_ZERO_ACC:.2f}% acc, Dice {ALL_ZERO_DICE:.2f}",
                    18,
                    T.amber,
                    mono=True,
                    limit=6.0,
                ),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.28)
            .move_to([3.05, 0.10, 0])
        )
        m_note = label(
            "Real TotalSegmentator fast vs reference liver masks",
            19,
            T.muted,
            limit=10.5,
        ).move_to([0.0, -2.98, 0])

        self.add_fixed_in_frame_mobjects(err_view, err_title, err_leg)
        self.play(FadeIn(err_view), FadeIn(err_title), FadeIn(err_leg), run_time=1.0)
        self.add_fixed_in_frame_mobjects(metrics, m_note)
        self.play(FadeIn(metrics), FadeIn(m_note), run_time=1.4)
        checkpoint(
            self,
            "dice_eval",
            fixed={
                "title": title,
                "err": Group(err_view, err_title, err_leg),
                "metrics": metrics,
                "note": m_note,
            },
        )
        self.wait(4.8)

        # Beat 4: Closing 3D segmented multi-organ CT stack rotating cleanly
        self.play(
            FadeOut(err_view),
            FadeOut(err_title),
            FadeOut(err_leg),
            FadeOut(metrics),
            FadeOut(m_note),
            run_time=0.6,
        )
        stack = VolumeSliceStack(
            RGB_OVERLAY_VOL,
            slice_indices=SLICE_INDICES,
            pitch=0.032,
            spacing=0.34,
            box_color="#64748B",
            box_width=1.6,
            slice_border_color="#3B4D6B",
        )
        phi, theta = 62 * DEGREES, -52 * DEGREES
        eye = np.array(
            [10 * np.sin(phi) * np.cos(theta), 10 * np.sin(phi) * np.sin(theta), 10 * np.cos(phi)]
        )
        stack.apply_depth_order(eye)
        final_note = label(
            "3D U-Net segments every voxel with full volumetric context",
            22,
            T.green,
            bold=True,
            limit=11.0,
        ).move_to([0.0, -3.05, 0])
        self.add(stack)
        self.move_camera(phi=phi, theta=theta, run_time=2.2)
        self.add_fixed_in_frame_mobjects(final_note)
        self.play(FadeIn(final_note), run_time=0.6)
        self.move_camera(theta=-35 * DEGREES, run_time=3.2)
        checkpoint(
            self,
            "final_3d",
            fixed={"title": title, "note": final_note},
            stack=stack,
        )
        self.wait(max(2.6, 32.5 - self.time))
