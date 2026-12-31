import numpy as np
from logic import GX, IMAGE, SPEC, partial_map, step_detail
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    MovingCameraScene,
    ReplacementTransform,
    Square,
    Transform,
    VGroup,
    config,
)

from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.spatial import ColorbarScale, ImageRaster, ZoomLocator
from vizworkspace.design.colormaps import map_values, rgb_to_hex
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint

POS_COLOR = "#FC9E38"
NEG_COLOR = "#4DA3FF"
ZERO_COLOR = "#7D8DA6"


def _signed(v):
    iv = round(v)
    return f"+{iv}" if iv > 0 else str(iv)


def _fills(arr, mode, vmin=None, vmax=None):
    rgb = map_values(arr, mode=mode, vmin=vmin, vmax=vmax)
    return [
        [rgb_to_hex(rgb[r, c] / 255.0) for c in range(arr.shape[1])] for r in range(arr.shape[0])
    ]


def _resp_color(val):
    if val > 0:
        return POS_COLOR
    if val < 0:
        return NEG_COLOR
    return ZERO_COLOR


def _make_patch_grid(patch, *, pitch=0.50, size=22):
    return IndexedGrid(
        patch.tolist(),
        pitch=pitch,
        size=size,
        brackets=False,
        renderer="text",
        fills=_fills(patch, "gray", vmin=0, vmax=9),
        slot_stroke_color="#3B4D6B",
        slot_stroke_width=1.0,
    )


def _make_prod_grid(products, *, pitch=0.56, size=18):
    return IndexedGrid(
        products.tolist(),
        pitch=pitch,
        size=size,
        brackets=False,
        renderer="text",
        fills=_fills(products, "diverging", vmin=-16, vmax=16),
        value_format=_signed,
        slot_stroke_color="#3B4D6B",
        slot_stroke_width=1.0,
    )


def _sum_equation(col_sums, total, center_xy):
    x, y = center_xy
    c0, c1, c2 = (_signed(v) for v in col_sums)
    parts = VGroup(
        label(c0, 24, _resp_color(col_sums[0]), mono=True, bold=True, limit=1.2),
        label("+", 22, T.muted, mono=True, limit=0.5),
        label(c1, 24, _resp_color(col_sums[1]), mono=True, bold=True, limit=1.2),
        label("+", 22, T.muted, mono=True, limit=0.5),
        label(c2, 24, _resp_color(col_sums[2]), mono=True, bold=True, limit=1.2),
        label("=", 22, T.muted, mono=True, limit=0.5),
        label(_signed(total), 27, _resp_color(total), mono=True, bold=True, limit=1.4),
    ).arrange(RIGHT, buff=0.14)
    return parts.move_to([x, y, 0])


class Main(MovingCameraScene):
    def construct(self):
        self.camera.background_color = T.bg
        self.camera.frame.save_state()

        # Overview anchors inside SafeFrame(margin=0.05): x in [-6.4, 6.4], y in [-3.6, 3.6].
        in_pos = np.array([-4.25, 0.20, 0.0])
        out_pos = np.array([4.45, 0.20, 0.0])
        patch_pos = np.array([-1.08, 1.48, 0.0])
        kernel_pos = np.array([1.08, 1.48, 0.0])
        prod_pos = np.array([0.00, -0.78, 0.0])
        sum_xy = (0.00, -2.18)
        note_pos = np.array([0.00, -2.98, 0.0])

        title = label("Sobel Edge Detection", 33, T.white, bold=True, limit=6.2).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        subtitle = label("Cross-correlation (no flip)", 18, T.muted, mono=True, limit=4.5).move_to(
            [6.05, 3.08, 0], aligned_edge=RIGHT
        )

        input_raster = ImageRaster(
            IMAGE,
            pitch=0.34,
            colormap="gray",
            vmin=0,
            vmax=9,
            pixel_scale=24,
            border_color="#475B7A",
            border_width=1.6,
        ).move_to(in_pos)
        input_title = label("Input 10×10", 21, T.muted, bold=True, limit=3.0).next_to(
            input_raster, UP, buff=0.22
        )
        input_bar = ColorbarScale(
            0, 9, mode="gray", length=2.7, thickness=0.18, tick_size=16, title="Intensity"
        ).next_to(input_raster, DOWN, buff=0.28)
        prompt = label("Where does brightness jump left to right?", 24, T.white, limit=7.8).move_to(
            [1.55, 0.25, 0]
        )

        # Beat 1: Opening image (0.0 -> ~2.6 s)
        self.add(title, subtitle)
        self.play(
            FadeIn(input_raster),
            FadeIn(input_title),
            FadeIn(input_bar),
            run_time=1.0,
        )
        self.play(FadeIn(prompt, shift=0.12 * UP), run_time=0.6)
        self.wait(1.0)
        checkpoint(
            self,
            "opening",
            title=title,
            input_img=input_raster,
            input_bar=input_bar,
            prompt=prompt,
        )

        # Beat 2: Zoom semantic bridge onto rising edge patch (4, 4) (~2.6 -> ~5.4 s)
        r0, c0 = 4, 4
        win_box = input_raster.patch_frame(r0, c0, 3, 3, color=POS_COLOR, stroke_width=3.2)
        numeric_overlay = input_raster.extract_numeric_patch(
            r0, c0, 3, 3, size=14, renderer="text", color_cells=False
        )
        for r in range(3):
            for c in range(3):
                val = int(IMAGE[r0 + r, c0 + c])
                numeric_overlay.cell(r, c).set_color("#0B1320" if val >= 5 else "#F8FAFC")

        zoom_center = input_raster.pixel_center(r0 + 1, c0 + 1)
        zoom_width = 5.4
        scale = zoom_width / config.frame_width
        locator = ZoomLocator(input_raster, r0, c0, 3, 3, width=1.15, color=POS_COLOR)
        locator.scale(scale * 1.15).move_to(
            zoom_center + LEFT * (zoom_width * 0.42) + DOWN * (zoom_width * 0.10)
        )
        locator_lbl = label("Patch (4,4)", 18, POS_COLOR, mono=True, limit=3.0).scale(scale)
        locator_lbl.next_to(locator, DOWN, buff=0.06)

        self.play(FadeOut(prompt), Create(win_box), run_time=0.55)
        self.play(
            self.camera.frame.animate.set_width(zoom_width).move_to(zoom_center + LEFT * 0.72),
            FadeOut(title),
            FadeOut(subtitle),
            FadeOut(input_title),
            FadeOut(input_bar),
            FadeIn(numeric_overlay),
            FadeIn(locator),
            FadeIn(locator_lbl),
            run_time=1.35,
        )
        self.wait(0.9)
        checkpoint(self, "zoom_patch", patch=numeric_overlay, locator=locator)

        # Beat 3: Return to overview and copy patch into compute lane (~5.4 -> ~7.6 s)
        d0 = step_detail(r0, c0)
        patch_grid = _make_patch_grid(d0["patch"]).move_to(patch_pos)
        patch_lbl = label("Patch", 20, T.white, bold=True, limit=1.6).next_to(
            patch_grid, UP, buff=0.18
        )
        times_sym = label("×", 28, T.muted, mono=True, limit=0.6).move_to(
            (patch_pos + kernel_pos) / 2
        )
        kernel_grid = IndexedGrid(
            GX.astype(int).tolist(),
            pitch=0.50,
            size=22,
            brackets=False,
            renderer="text",
            fills=_fills(GX, "diverging", vmin=-2, vmax=2),
            value_format=_signed,
            slot_stroke_color="#3B4D6B",
            slot_stroke_width=1.0,
        ).move_to(kernel_pos)
        kernel_lbl = label("Sobel Gx", 20, T.white, bold=True, limit=2.0).next_to(
            kernel_grid, UP, buff=0.18
        )

        self.play(
            self.camera.frame.animate.restore(),
            FadeOut(locator),
            FadeOut(locator_lbl),
            FadeIn(title),
            FadeIn(subtitle),
            FadeIn(input_title),
            FadeIn(input_bar),
            run_time=1.0,
        )
        patch_copy = numeric_overlay.copy()
        self.play(
            FadeOut(numeric_overlay),
            ReplacementTransform(patch_copy, patch_grid),
            FadeIn(patch_lbl),
            FadeIn(times_sym),
            FadeIn(kernel_grid),
            FadeIn(kernel_lbl),
            run_time=1.2,
        )

        # Beat 4: Slow derivation #1 for (4, 4) -> +28 (~7.6 -> ~15.2 s)
        prod_grid = _make_prod_grid(d0["products"]).move_to(prod_pos)
        prod_lbl = label("Elementwise products", 19, T.muted, limit=3.2).next_to(
            prod_grid, UP, buff=0.16
        )
        self.play(FadeIn(prod_lbl), FadeIn(prod_grid.slots), run_time=0.6)
        for row_idx in range(3):
            copies = [patch_grid.cell(row_idx, c).copy() for c in range(3)]
            k_copies = [kernel_grid.cell(row_idx, c).copy() for c in range(3)]
            self.play(
                LaggedStart(
                    *(
                        ReplacementTransform(
                            VGroup(copies[c], k_copies[c]), prod_grid.cell(row_idx, c)
                        )
                        for c in range(3)
                    ),
                    lag_ratio=0.18,
                ),
                run_time=1.45,
            )
        self.wait(0.65)
        sum_eq = _sum_equation(d0["col_sums"], d0["total"], sum_xy)
        pos_note = label("Rising edge (dark → bright) gives +28", 22, POS_COLOR, limit=6.2).move_to(
            note_pos
        )
        self.play(
            LaggedStart(*(FadeIn(part, shift=0.1 * UP) for part in sum_eq), lag_ratio=0.12),
            run_time=1.2,
        )
        self.play(FadeIn(pos_note), run_time=0.6)
        checkpoint(
            self,
            "compute_pos",
            input_img=input_raster,
            patch=patch_grid,
            kernel=kernel_grid,
            products=prod_grid,
            sums=sum_eq,
        )
        self.wait(0.35)

        # Beat 5: Reveal 8x8 output raster and seat +28 at (4, 4) (~15.2 -> ~17.8 s)
        filled = [(r0, c0)]
        out_raster = ImageRaster(
            partial_map([]),
            pitch=0.36,
            colormap="diverging",
            vmin=-28,
            vmax=28,
            pixel_scale=28,
            border_color="#475B7A",
            border_width=1.6,
        ).move_to(out_pos)
        out_title = label("Response 8×8", 21, T.muted, bold=True, limit=3.0).next_to(
            out_raster, UP, buff=0.22
        )
        out_bar = ColorbarScale(
            -28, 28, mode="diverging", length=2.55, thickness=0.18, tick_size=16, title="Gx score"
        ).next_to(out_raster, DOWN, buff=0.28)
        out_box = out_raster.patch_frame(r0, c0, 1, 1, color=POS_COLOR, stroke_width=2.8)
        badge = sum_eq[-1].copy()

        self.play(
            FadeIn(out_raster),
            FadeIn(out_title),
            FadeIn(out_bar),
            Create(out_box),
            run_time=0.95,
        )
        updated = out_raster.update_values(partial_map(filled), pixel_scale=28)
        self.play(
            badge.animate.move_to(out_raster.pixel_center(r0, c0)).scale(0.65),
            run_time=0.95,
        )
        self.play(
            FadeOut(badge),
            Transform(out_raster.image, updated),
            run_time=0.55,
        )
        self.wait(0.15)
        checkpoint(
            self,
            "seat_pos",
            input_img=input_raster,
            patch=patch_grid,
            kernel=kernel_grid,
            products=prod_grid,
            output_img=out_raster,
        )

        # Beat 6: Faster derivation #2 -> flat bright interior (4, 6) = 0 (~17.8 -> ~22.8 s)
        r1, c1 = 4, 6
        d1 = step_detail(r1, c1)
        filled.append((r1, c1))
        next_patch = _make_patch_grid(d1["patch"]).move_to(patch_pos)
        next_prod = _make_prod_grid(d1["products"]).move_to(prod_pos)
        next_eq = _sum_equation(d1["col_sums"], d1["total"], sum_xy)
        flat_note = label("Flat region cancels out to 0", 22, T.muted, limit=6.2).move_to(note_pos)

        self.play(
            win_box.animate.move_to(
                input_raster.current_coords().patch_center(r1, c1, 3, 3)
            ).set_stroke(ZERO_COLOR),
            out_box.animate.move_to(out_raster.pixel_center(r1, c1)).set_stroke(ZERO_COLOR),
            FadeOut(pos_note),
            run_time=0.9,
        )
        # Crossfade discrete values cleanly rather than morphing glyph contours.
        self.play(
            Transform(patch_grid.slots, next_patch.slots),
            Transform(prod_grid.slots, next_prod.slots),
            FadeOut(patch_grid.rows),
            FadeOut(prod_grid.rows),
            FadeOut(sum_eq),
            FadeIn(next_patch.rows),
            FadeIn(next_prod.rows),
            FadeIn(next_eq),
            FadeIn(flat_note),
            run_time=1.25,
        )
        patch_grid.remove(patch_grid.rows)
        patch_grid.rows = next_patch.rows
        patch_grid.add(patch_grid.rows)
        prod_grid.remove(prod_grid.rows)
        prod_grid.rows = next_prod.rows
        prod_grid.add(prod_grid.rows)
        sum_eq = next_eq
        self.wait(0.95)
        badge1 = sum_eq[-1].copy()
        updated1 = out_raster.update_values(partial_map(filled), pixel_scale=28)
        self.play(
            badge1.animate.move_to(out_raster.pixel_center(r1, c1)).scale(0.65), run_time=0.75
        )
        self.play(FadeOut(badge1), Transform(out_raster.image, updated1), run_time=0.55)
        self.wait(0.5)

        # Beat 7: Faster derivation #3 -> falling edge (2, 2) = -15 (~22.8 -> ~27.2 s)
        r2, c2 = 2, 2
        d2 = step_detail(r2, c2)
        filled.append((r2, c2))
        next_patch2 = _make_patch_grid(d2["patch"]).move_to(patch_pos)
        next_prod2 = _make_prod_grid(d2["products"]).move_to(prod_pos)
        next_eq2 = _sum_equation(d2["col_sums"], d2["total"], sum_xy)
        neg_note = label(
            "Falling edge (bright → dark) gives -15", 22, NEG_COLOR, limit=6.4
        ).move_to(note_pos)

        self.play(
            win_box.animate.move_to(
                input_raster.current_coords().patch_center(r2, c2, 3, 3)
            ).set_stroke(NEG_COLOR),
            out_box.animate.move_to(out_raster.pixel_center(r2, c2)).set_stroke(NEG_COLOR),
            FadeOut(flat_note),
            run_time=0.9,
        )
        self.play(
            Transform(patch_grid.slots, next_patch2.slots),
            Transform(prod_grid.slots, next_prod2.slots),
            FadeOut(patch_grid.rows),
            FadeOut(prod_grid.rows),
            FadeOut(sum_eq),
            FadeIn(next_patch2.rows),
            FadeIn(next_prod2.rows),
            FadeIn(next_eq2),
            FadeIn(neg_note),
            run_time=1.15,
        )
        patch_grid.remove(patch_grid.rows)
        patch_grid.rows = next_patch2.rows
        patch_grid.add(patch_grid.rows)
        prod_grid.remove(prod_grid.rows)
        prod_grid.rows = next_prod2.rows
        prod_grid.add(prod_grid.rows)
        sum_eq = next_eq2
        self.wait(0.65)
        badge2 = sum_eq[-1].copy()
        updated2 = out_raster.update_values(partial_map(filled), pixel_scale=28)
        self.play(
            badge2.animate.move_to(out_raster.pixel_center(r2, c2)).scale(0.65), run_time=0.75
        )
        self.play(FadeOut(badge2), Transform(out_raster.image, updated2), run_time=0.5)
        self.wait(0.4)

        # Beat 8: Clear scratchpad, center Gx, fast row-by-row sweep (~27.2 -> ~32.6 s)
        center_kernel = np.array([0.05, 0.20, 0.0])
        self.play(
            FadeOut(
                VGroup(patch_grid, patch_lbl, times_sym, prod_grid, prod_lbl, sum_eq, neg_note)
            ),
            kernel_grid.animate.move_to(center_kernel).scale(1.12),
            kernel_lbl.animate.move_to(center_kernel + UP * 1.18),
            run_time=0.95,
        )
        oh, ow = SPEC.out_shape
        in_cc = input_raster.current_coords()
        row_rt = 4.0 / oh
        win_box.set_stroke(T.amber)
        out_box.set_stroke(T.amber)
        for row_idx in range(oh):
            win_box.move_to(in_cc.patch_center(row_idx, 0, 3, 3))
            out_box.move_to(out_raster.pixel_center(row_idx, 0))
            for col_idx in range(ow):
                if (row_idx, col_idx) not in filled:
                    filled.append((row_idx, col_idx))
            target_in = in_cc.patch_center(row_idx, ow - 1, 3, 3)
            target_out = out_raster.pixel_center(row_idx, ow - 1)
            row_img = out_raster.update_values(partial_map(filled), pixel_scale=28)
            self.play(
                win_box.animate.move_to(target_in),
                out_box.animate.move_to(target_out),
                Transform(out_raster.image, row_img),
                run_time=row_rt,
            )
        self.play(FadeOut(win_box), FadeOut(out_box), run_time=0.45)

        # Beat 9: Clean closing summary (~32.6 -> ~36.5 s)
        summary = (
            VGroup(
                VGroup(
                    Square(side_length=0.22, fill_color=POS_COLOR, fill_opacity=1, stroke_width=0),
                    label("Rising (+)", 20, POS_COLOR, limit=2.2),
                ).arrange(RIGHT, buff=0.12),
                VGroup(
                    Square(side_length=0.22, fill_color=NEG_COLOR, fill_opacity=1, stroke_width=0),
                    label("Falling (-)", 20, NEG_COLOR, limit=2.2),
                ).arrange(RIGHT, buff=0.12),
                VGroup(
                    Square(
                        side_length=0.22,
                        fill_color="#172136",
                        fill_opacity=1,
                        stroke_color="#536682",
                        stroke_width=1.2,
                    ),
                    label("Flat (0)", 20, T.muted, limit=2.0),
                ).arrange(RIGHT, buff=0.12),
            )
            .arrange(RIGHT, buff=0.6)
            .move_to([0.05, -2.92, 0])
        )
        self.play(FadeIn(summary, shift=0.1 * UP), run_time=0.65)
        checkpoint(
            self,
            "final_map",
            title=title,
            input_img=input_raster,
            kernel=kernel_grid,
            output_img=out_raster,
            summary=summary,
        )
        self.wait(3.0)
