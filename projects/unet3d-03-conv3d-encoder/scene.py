import numpy as np
from logic import CONV_SPEC, ENCODER_STAGES, OUT_3, PATCH_5, POOL_4, POOLED_2
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    FadeIn,
    FadeOut,
    Scene,
    VGroup,
)

from vizworkspace.components.spatial import VoxelGrid3D
from vizworkspace.design.colormaps import rgb_to_hex
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


def _gray_hex(val, vmax=9.0):
    t = float(np.clip(val / vmax, 0.0, 1.0))
    c = 0.14 + 0.78 * t
    return rgb_to_hex((c * 0.92, c * 0.96, c))


def _patch_colors(arr, vmax=9.0):
    d, h, w = arr.shape
    return [[[_gray_hex(arr[z, y, x], vmax) for x in range(w)] for y in range(h)] for z in range(d)]


def _subcube(origin, size):
    oz, oy, ox = origin
    sz, sy, sx = size
    return [(oz + dz, oy + dy, ox + dx) for dz in range(sz) for dy in range(sy) for dx in range(sx)]


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("3D Convolution & Encoder", 34, T.white, bold=True, limit=7.5).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        sub = label("Conv3d (no flip) + MaxPool3d", 18, T.cyan, mono=True, limit=4.8).move_to(
            [6.05, 3.08, 0], aligned_edge=RIGHT
        )
        self.add(title, sub)

        # Beat 1-3: 5x5x5 CT patch * 3x3x3 kernel -> 3x3x3 output cube.
        in_cube = VoxelGrid3D(
            (5, 5, 5),
            voxel_size=0.36,
            gap=0.04,
            colors=_patch_colors(PATCH_5),
            stroke_color="#334155",
            stroke_width=0.9,
            opacity=0.95,
        ).move_to([-3.25, 0.05, 0])
        in_lbl = label("CT patch  5×5×5", 20, T.white, mono=True, bold=True, limit=3.8).next_to(
            in_cube, UP, buff=0.22
        )

        out_cube = VoxelGrid3D(
            (3, 3, 3),
            voxel_size=0.40,
            gap=0.06,
            fill_color="#162033",
            stroke_color="#475B7A",
            stroke_width=1.1,
            opacity=0.40,
        ).move_to([3.35, 0.05, 0])
        out_lbl = label("Feature map  3×3×3", 20, T.amber, mono=True, bold=True, limit=4.0).next_to(
            out_cube, UP, buff=0.22
        )

        mid_op = (
            VGroup(
                label("3×3×3 kernel", 21, T.amber, mono=True, bold=True, limit=2.8),
                label("27 weights (3 slices)", 17, T.muted, limit=3.2),
                Arrow(LEFT * 0.9, RIGHT * 0.9, color=T.amber, stroke_width=3.0),
            )
            .arrange(DOWN, buff=0.14)
            .move_to([0.2, 0.12, 0])
        )

        self.play(
            FadeIn(in_cube),
            FadeIn(in_lbl),
            FadeIn(out_cube),
            FadeIn(out_lbl),
            FadeIn(mid_op),
            run_time=1.1,
        )
        self.wait(0.8)

        base_colors = _patch_colors(PATCH_5)

        def paint_window(origin, out_pos):
            for z, y, x in np.ndindex(5, 5, 5):
                in_cube.set_voxel_style([(z, y, x)], color=base_colors[z][y][x], opacity=0.32)
            active = _subcube(origin, (3, 3, 3))
            in_cube.set_voxel_style(active, color=T.amber, opacity=0.92, stroke_color="#FFF7ED")
            resp = float(OUT_3[out_pos])
            c_out = T.green if resp > 0 else (T.cyan if resp < 0 else "#64748B")
            out_cube.set_voxel_style([out_pos], color=c_out, opacity=0.98, stroke_color="#F8FAFC")
            return resp

        readout = label(
            "Step (0, 0, 0)  →  27 products summed", 22, T.amber, mono=True, limit=9.5
        ).move_to([0.0, -2.92, 0])
        # Slow first output voxel
        r0 = paint_window(CONV_SPEC.origin(0, 0, 0), (0, 0, 0))
        readout_val = label(
            f"out[0,0,0] = {r0:+.0f}  (z=0..2, y=0..2, x=0..2)", 21, T.green, mono=True, limit=9.5
        ).move_to([0.0, -2.92, 0])
        self.play(FadeIn(readout), run_time=0.8)
        self.wait(1.5)
        self.play(FadeOut(readout), FadeIn(readout_val), run_time=0.6)
        checkpoint(
            self,
            "conv3d_first",
            title=title,
            in_cube=in_cube,
            out_cube=out_cube,
            readout=readout_val,
        )
        self.wait(1.8)

        # Medium steps across x, y, then z to prove 3D motion across slices!
        steps = [
            ((0, 0, 1), 0.75),
            ((0, 1, 2), 0.55),
            ((1, 1, 1), 0.55),
            ((2, 2, 2), 0.50),
        ]
        prev_lbl = readout_val
        for pos, dt in steps:
            val = paint_window(CONV_SPEC.origin(*pos), pos)
            new_lbl = label(
                f"out[{pos[0]},{pos[1]},{pos[2]}] = {val:+.0f}  (slice depth z={pos[0]}..{pos[0] + 2})",
                21,
                T.amber,
                mono=True,
                limit=9.5,
            ).move_to([0.0, -2.92, 0])
            self.play(FadeOut(prev_lbl), run_time=0.18)
            self.play(FadeIn(new_lbl), run_time=max(0.25, dt - 0.18))
            prev_lbl = new_lbl
            self.wait(0.35)

        # Fill remaining output voxels quickly
        for pos in np.ndindex(3, 3, 3):
            resp = float(OUT_3[pos])
            out_cube.set_voxel_style(
                [pos],
                color=T.green if resp > 0 else (T.cyan if resp < 0 else "#64748B"),
                opacity=0.95,
            )
        self.wait(1.2)

        # Beat 4: 2x2x2 MaxPool3d shrinking 4x4x4 -> 2x2x2
        self.play(
            FadeOut(in_cube),
            FadeOut(in_lbl),
            FadeOut(out_cube),
            FadeOut(out_lbl),
            FadeOut(mid_op),
            FadeOut(prev_lbl),
            run_time=0.6,
        )
        p_in = VoxelGrid3D(
            (4, 4, 4),
            voxel_size=0.40,
            gap=0.05,
            colors=_patch_colors(POOL_4),
            stroke_color="#334155",
            opacity=0.88,
        ).move_to([-3.8, 0.25, 0])
        p_in_lbl = label("4×4×4  (64 voxels)", 19, T.white, mono=True, limit=3.8).next_to(
            p_in, UP, buff=0.2
        )
        p_in.set_voxel_style(
            _subcube((0, 0, 0), (2, 2, 2)), color=T.cyan, opacity=0.96, stroke_color="#F8FAFC"
        )

        p_out = VoxelGrid3D(
            (2, 2, 2),
            voxel_size=0.52,
            gap=0.08,
            fill_color="#162033",
            stroke_color="#475B7A",
            opacity=0.45,
        ).move_to([0.2, 0.25, 0])
        p_out_lbl = label("2×2×2  (8 voxels)", 19, T.cyan, mono=True, limit=3.8).next_to(
            p_out, UP, buff=0.2
        )
        p_out.set_voxel_style([(0, 0, 0)], color=T.amber, opacity=0.98, stroke_color="#FFF7ED")
        pool_arrow = Arrow([-2.0, 0.25, 0], [-1.0, 0.25, 0], color=T.cyan, stroke_width=3.2)
        pool_note = label(
            f"MaxPool3d (2×2×2, stride 2): 8 voxels → 1 max ({int(POOLED_2[0, 0, 0])})",
            20,
            T.cyan,
            mono=True,
            limit=10.5,
        ).move_to([0.0, -2.92, 0])

        self.play(
            FadeIn(p_in),
            FadeIn(p_in_lbl),
            FadeIn(pool_arrow),
            FadeIn(p_out),
            FadeIn(p_out_lbl),
            FadeIn(pool_note),
            run_time=1.0,
        )
        self.wait(1.6)
        for pos in np.ndindex(2, 2, 2):
            p_out.set_voxel_style([pos], color=T.amber, opacity=0.92, stroke_color="#FFF7ED")
        self.wait(1.0)

        # Beat 5: Encoder shape ladder right side
        ladder = VGroup()
        for name, shape_s in ENCODER_STAGES:
            col = T.purple if name == "Bottleneck" else (T.cyan if "Pool" in name else T.white)
            row = VGroup(
                label(name, 17, col, bold=("Pool" not in name), limit=1.9),
                label(shape_s, 17, col, mono=True, limit=2.6),
            ).arrange(RIGHT, buff=0.22)
            ladder.add(row)
        ladder.arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([4.15, 0.15, 0])
        ladder_lbl = label("C × D×H×W", 18, T.muted, mono=True, limit=3.0).next_to(
            ladder, UP, buff=0.2
        )
        end_note = label(
            "Each pooling stage cuts volume 8× while channels double", 21, T.green, limit=10.5
        ).move_to([0.0, -2.92, 0])
        self.play(
            FadeOut(pool_note),
            FadeIn(ladder_lbl),
            FadeIn(ladder),
            FadeIn(end_note),
            run_time=1.2,
        )
        checkpoint(
            self,
            "pool_and_ladder",
            title=title,
            p_in=p_in,
            p_out=p_out,
            ladder=ladder,
            note=end_note,
        )
        self.wait(max(2.6, 31.0 - self.time))
