import numpy as np
from logic import (
    CLASS_LEGEND,
    FEATURED_SLOT,
    FEATURED_Z,
    MPR_CT,
    MPR_MASK,
    ROI_ORIGIN,
    ROI_SHAPE,
    SLICE_INDICES,
    SPACING,
    VOL_ABDOMEN,
    VOL_FULL_NORM,
    VOLUME_HU,
)
from manim import (
    DEGREES,
    LEFT,
    RIGHT,
    UP,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Group,
    Rectangle,
    Square,
    ThreeDScene,
    VGroup,
)

from vizworkspace.components.spatial import ImageRaster, SegmentationOverlay, VolumeSliceStack
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


class Main(ThreeDScene):
    def construct(self):
        self.camera.background_color = T.bg
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        title = label("Inside a 3D CT Volume", 34, T.white, bold=True, limit=7.5).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        badge = label(
            f"{VOLUME_HU.shape[0]}×{VOLUME_HU.shape[1]}×{VOLUME_HU.shape[2]}  ·  {SPACING[0]:.0f} mm iso",
            19,
            T.cyan,
            mono=True,
            limit=4.5,
        ).move_to([6.05, 3.08, 0], aligned_edge=RIGHT)
        note = label("One axial view hides 29 slices behind it", 22, T.muted, limit=8.5).move_to(
            [0.0, -3.05, 0]
        )
        self.add_fixed_in_frame_mobjects(title, badge, note)

        # Beat 1-2: 3D stack tilt & slice separation (0.0 -> ~10.0 s)
        stack = VolumeSliceStack(
            VOL_ABDOMEN,
            slice_indices=SLICE_INDICES,
            pitch=0.032,
            spacing=0.30,
            colormap="gray",
            vmin=0.0,
            vmax=1.0,
            box_color="#64748B",
            box_width=1.6,
            slice_border_color="#3B4D6B",
        )
        # Eye vector matching final pose phi=62°, theta=-52° for clean Cairo back-to-front order.
        phi, theta = 62 * DEGREES, -52 * DEGREES
        eye = np.array(
            [
                10 * np.sin(phi) * np.cos(theta),
                10 * np.sin(phi) * np.sin(theta),
                10 * np.cos(phi),
            ]
        )
        stack.apply_depth_order(eye)
        self.add(stack)
        self.wait(1.0)
        self.move_camera(phi=phi, theta=theta, run_time=2.2)
        self.play(*stack.separate(0.14), run_time=1.3)

        highlight = stack.highlight_frame(FEATURED_SLOT, color=T.amber, stroke_width=3.6)
        self.play(Create(highlight), FadeOut(note), run_time=0.7)
        z_lbl = label(
            f"Featured slice z = {FEATURED_Z}", 22, T.amber, mono=True, limit=4.5
        ).move_to([0.0, -3.05, 0])
        self.add_fixed_in_frame_mobjects(z_lbl)
        self.move_camera(theta=-40 * DEGREES, run_time=2.2)
        checkpoint(
            self,
            "tilted_stack",
            fixed={"title": title, "badge": badge, "z_lbl": z_lbl},
            stack=stack,
        )
        self.wait(1.2)

        # Beat 3: Return to crisp 2D board for HU windowing comparison (~10.0 -> ~16.2 s)
        self.play(FadeOut(stack), FadeOut(highlight), FadeOut(z_lbl), run_time=0.7)
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        raw_img = ImageRaster(
            VOL_FULL_NORM[FEATURED_Z],
            pitch=0.034,
            colormap="gray",
            vmin=0.0,
            vmax=1.0,
            border_color="#475B7A",
        ).move_to([-3.35, 0.12, 0])
        raw_t = label("Raw HU [-1100, +1207]", 20, T.muted, mono=True, limit=4.6).next_to(
            raw_img, UP, buff=0.22
        )
        win_img = ImageRaster(
            VOL_ABDOMEN[FEATURED_Z],
            pitch=0.034,
            colormap="gray",
            vmin=0.0,
            vmax=1.0,
            border_color=T.cyan,
            border_width=2.0,
        ).move_to([3.35, 0.12, 0])
        win_t = label("Abdomen window (C=45, W=320)", 20, T.cyan, mono=True, limit=5.2).next_to(
            win_img, UP, buff=0.22
        )
        arrow_lbl = label("HU Window\n→", 20, T.amber, bold=True, limit=2.1).move_to([0.0, 0.12, 0])
        win_note = label(
            "Soft organs stand out clearly for segmentation", 22, T.green, limit=8.5
        ).move_to([0.0, -2.95, 0])

        self.add_fixed_in_frame_mobjects(raw_img, raw_t)
        self.play(FadeIn(raw_img), FadeIn(raw_t), run_time=0.7)
        self.wait(0.8)
        self.add_fixed_in_frame_mobjects(arrow_lbl, win_img, win_t)
        self.play(FadeIn(arrow_lbl), FadeIn(win_img), FadeIn(win_t), run_time=1.1)
        self.add_fixed_in_frame_mobjects(win_note)
        self.play(FadeIn(win_note), run_time=0.5)
        checkpoint(
            self,
            "hu_window",
            fixed={
                "title": title,
                "raw": Group(raw_img, raw_t),
                "win": Group(win_img, win_t),
                "note": win_note,
            },
        )
        self.wait(1.6)

        # Beat 4-5: Multi-planar views + real multi-organ mask + 16x64x64 ROI (~16.2 -> ~30.0 s)
        self.play(
            FadeOut(raw_img),
            FadeOut(raw_t),
            FadeOut(arrow_lbl),
            FadeOut(win_img),
            FadeOut(win_t),
            FadeOut(win_note),
            run_time=0.6,
        )

        ax_ov = SegmentationOverlay(
            MPR_CT["axial"],
            np.zeros_like(MPR_MASK["axial"]),
            pitch=0.036,
            vmin=0.0,
            vmax=1.0,
            alpha=0.50,
            contour=True,
            border_color=T.cyan,
        ).move_to([-3.3, 0.18, 0])
        ax_t = label(f"Axial  z={FEATURED_Z}", 20, T.cyan, mono=True, limit=3.8).next_to(
            ax_ov, UP, buff=0.2
        )

        cor_ov = SegmentationOverlay(
            MPR_CT["coronal"],
            np.zeros_like(MPR_MASK["coronal"]),
            pitch=0.036,
            vmin=0.0,
            vmax=1.0,
            alpha=0.50,
            contour=True,
        ).move_to([2.9, 1.05, 0])
        cor_t = label("Coronal  (X–Z)", 19, T.muted, mono=True, limit=3.8).next_to(
            cor_ov, UP, buff=0.14
        )

        sag_ov = SegmentationOverlay(
            MPR_CT["sagittal"],
            np.zeros_like(MPR_MASK["sagittal"]),
            pitch=0.036,
            vmin=0.0,
            vmax=1.0,
            alpha=0.50,
            contour=True,
        ).move_to([2.9, -0.78, 0])
        sag_t = label("Sagittal  (Y–Z)", 19, T.muted, mono=True, limit=3.8).next_to(
            sag_ov, UP, buff=0.14
        )

        self.add_fixed_in_frame_mobjects(ax_ov, ax_t, cor_ov, cor_t, sag_ov, sag_t)
        self.play(
            FadeIn(ax_ov),
            FadeIn(ax_t),
            FadeIn(cor_ov),
            FadeIn(cor_t),
            FadeIn(sag_ov),
            FadeIn(sag_t),
            run_time=1.0,
        )
        self.wait(1.6)

        legend = (
            VGroup(
                *(
                    VGroup(
                        Square(side_length=0.2, fill_color=col, fill_opacity=1, stroke_width=0),
                        label(name, 19, col, bold=True, limit=1.6),
                    ).arrange(RIGHT, buff=0.1)
                    for name, col in CLASS_LEGEND
                )
            )
            .arrange(RIGHT, buff=0.42)
            .move_to([0.0, -2.55, 0])
        )

        self.add_fixed_in_frame_mobjects(legend)
        self.play(
            ax_ov.reveal_mask(MPR_MASK["axial"], alpha=0.48, contour=True),
            cor_ov.reveal_mask(MPR_MASK["coronal"], alpha=0.48, contour=True),
            sag_ov.reveal_mask(MPR_MASK["sagittal"], alpha=0.48, contour=True),
            FadeIn(legend),
            run_time=1.2,
        )
        self.wait(1.2)

        # Draw exact 64x64 ROI crop box over the axial slice.
        _, y0, x0 = ROI_ORIGIN
        _, rh, rw = ROI_SHAPE
        cc = ax_ov.coords.shifted(ax_ov.image.get_center())
        roi_w, roi_h = cc.patch_size(rh, rw)
        roi_rect = DashedVMobject(
            Rectangle(width=roi_w, height=roi_h, stroke_color=T.amber, stroke_width=3.2).move_to(
                cc.patch_center(y0, x0, rh, rw)
            ),
            num_dashes=28,
        )
        roi_note = label(
            "3D U-Net input ROI: 16×64×64 voxels (TotalSegmentator CT)",
            21,
            T.amber,
            mono=True,
            limit=11.0,
        ).move_to([0.0, -3.12, 0])
        self.add_fixed_in_frame_mobjects(roi_rect, roi_note)
        self.play(Create(roi_rect), FadeIn(roi_note), run_time=1.0)
        checkpoint(
            self,
            "mpr_and_roi",
            fixed={
                "title": title,
                "axial": Group(ax_ov, ax_t),
                "coronal": Group(cor_ov, cor_t),
                "sagittal": Group(sag_ov, sag_t),
                "legend": legend,
                "note": roi_note,
            },
        )
        self.wait(max(2.4, 30.0 - self.time))
