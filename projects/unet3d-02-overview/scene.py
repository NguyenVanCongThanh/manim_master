from logic import BOTTLENECK, INPUT_SHAPE, OUT_CLASSES, STAGES
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    Rectangle,
    Scene,
    VGroup,
)

from vizworkspace.choreography.network import route_skip_arc
from vizworkspace.components.spatial import UNetDiagram
from vizworkspace.design.theme import T, label
from vizworkspace.qa.checkpoints import checkpoint


def _meter(title_text, color, frac, width=2.4):
    bg = Rectangle(
        width=width,
        height=0.22,
        stroke_color="#475B7A",
        stroke_width=1.2,
        fill_color="#141C30",
        fill_opacity=1,
    )
    fill = Rectangle(
        width=max(0.05, width * frac),
        height=0.20,
        stroke_width=0,
        fill_color=color,
        fill_opacity=0.95,
    )
    fill.align_to(bg, LEFT).shift(RIGHT * 0.01)
    txt = label(title_text, 17, color, bold=True, limit=2.6).next_to(bg, UP, buff=0.08)
    return VGroup(bg, fill, txt)


class Main(Scene):
    def construct(self):
        self.camera.background_color = T.bg
        title = label("The 3D U-Net Blueprint", 34, T.white, bold=True, limit=7.2).move_to(
            [-6.05, 3.08, 0], aligned_edge=LEFT
        )
        shape_tag = label(
            f"Input 1×{INPUT_SHAPE[0]}×{INPUT_SHAPE[1]}×{INPUT_SHAPE[2]}  →  {OUT_CLASSES} classes",
            18,
            T.muted,
            mono=True,
            limit=5.0,
        ).move_to([6.05, 3.08, 0], aligned_edge=RIGHT)
        self.add(title, shape_tag)

        diagram = (
            UNetDiagram(
                stages=STAGES,
                bottleneck=BOTTLENECK,
                x_step=1.68,
                y_step=1.02,
                show_skip_slots=True,
            )
            .scale(0.88)
            .move_to([0.0, -0.08, 0])
        )

        # Vertical connector arrows (down-pool on left, up-conv on right).
        down_arrows = VGroup()
        for lv in range(len(STAGES)):
            src = diagram.blocks[f"enc_{lv}"].cuboid
            dst = (
                diagram.blocks[f"enc_{lv + 1}"].cuboid
                if lv + 1 < len(STAGES)
                else diagram.blocks["bottleneck"].cuboid
            )
            down_arrows.add(
                Arrow(
                    src.get_right() + DOWN * 0.12,
                    dst.get_left() + UP * 0.18,
                    buff=0.10,
                    color=T.cyan,
                    stroke_width=2.6,
                    max_tip_length_to_length_ratio=0.22,
                )
            )
        up_arrows = VGroup()
        for lv in range(len(STAGES) - 1, -1, -1):
            src = (
                diagram.blocks["bottleneck"].cuboid
                if lv == len(STAGES) - 1
                else diagram.blocks[f"dec_{lv + 1}"].cuboid
            )
            dst = diagram.blocks[f"dec_{lv}"].cuboid
            up_arrows.add(
                Arrow(
                    src.get_right() + UP * 0.08,
                    diagram.blocks[f"skip_{lv}"].cuboid.get_left() + DOWN * 0.16,
                    buff=0.08,
                    color=T.amber,
                    stroke_width=2.6,
                    max_tip_length_to_length_ratio=0.22,
                )
            )

        skip_arcs = VGroup(
            *(
                route_skip_arc(
                    diagram.blocks[f"enc_{lv}"],
                    diagram.blocks[f"skip_{lv}"],
                    color=T.green,
                    stroke_width=2.8,
                )
                for lv in range(len(STAGES))
            )
        )

        # Two role headings tucked cleanly below the title row and above each wing.
        enc_hdr = label("Encoder (3D Conv + Pool)", 18, T.cyan, bold=True, limit=4.2).move_to(
            [diagram.blocks["enc_0"].get_center()[0] + 0.35, 2.38, 0]
        )
        dec_hdr = label("Decoder (Up-conv + Conv)", 18, T.amber, bold=True, limit=4.2).move_to(
            [diagram.blocks["dec_0"].get_center()[0] - 0.35, 2.38, 0]
        )

        # Quantitative intuition meters ("Where" vs "What") bottom-left and bottom-right.
        where_m = _meter("Spatial Detail (Where)", T.cyan, 1.0).move_to([-4.65, -3.00, 0])
        what_m = _meter("3D Context (What)", T.purple, 0.18).move_to([4.65, -3.00, 0])

        self.play(FadeIn(diagram.encoder_group), FadeIn(enc_hdr), run_time=1.0)
        self.play(
            FadeIn(diagram.blocks["bottleneck"]),
            FadeIn(diagram.decoder_group),
            FadeIn(dec_hdr),
            FadeIn(where_m),
            FadeIn(what_m),
            run_time=1.1,
        )
        self.wait(1.0)

        # Beat 2: Sweep down encoder showing the resolution vs context trade-off.
        fracs = [(1.0, 0.22), (0.62, 0.52), (0.34, 0.80)]
        for lv, (wf, cf) in enumerate(fracs):
            diagram.focus_only([f"enc_{lv}"], dim_opacity=0.22)
            new_where = _meter("Spatial Detail (Where)", T.cyan, wf).move_to(where_m)
            new_what = _meter("3D Context (What)", T.purple, cf).move_to(what_m)
            self.play(
                Create(down_arrows[lv]),
                where_m[1].animate.become(new_where[1]),
                what_m[1].animate.become(new_what[1]),
                run_time=1.25,
            )
            self.wait(0.3)

        # Beat 3: Hold on bottleneck.
        diagram.focus_only(["bottleneck"], dim_opacity=0.22)
        new_where = _meter("Spatial Detail (Where)", T.cyan, 0.14).move_to(where_m)
        new_what = _meter("3D Context (What)", T.purple, 1.0).move_to(what_m)
        bn_note = label("Smallest 3D grid · Broadest context", 18, T.purple, limit=4.6).move_to(
            [0.0, -3.05, 0]
        )
        self.play(
            where_m[1].animate.become(new_where[1]),
            what_m[1].animate.become(new_what[1]),
            FadeIn(bn_note),
            run_time=1.2,
        )
        checkpoint(
            self,
            "bottleneck",
            title=title,
            diagram=diagram,
            where=where_m,
            what=what_m,
            note=bn_note,
        )
        self.wait(1.8)

        # Beat 4: Ascend decoder.
        self.play(FadeOut(bn_note), run_time=0.35)
        for i, lv in enumerate(range(len(STAGES) - 1, -1, -1)):
            diagram.focus_only([f"dec_{lv}"], dim_opacity=0.22)
            wf = [0.34, 0.62, 1.0][i]
            nw = _meter("Spatial Detail (Where)", T.cyan, wf).move_to(where_m)
            self.play(Create(up_arrows[i]), where_m[1].animate.become(nw[1]), run_time=1.15)
            self.wait(0.25)

        # Beat 5: Restore entire U and draw horizontal skip connections.
        for blk in diagram.blocks.values():
            blk.restore()
        skip_note = label(
            "Skip connections = Copy & Concat along channels", 20, T.green, bold=True, limit=8.8
        ).move_to([0.0, -3.04, 0])
        self.play(
            FadeOut(where_m),
            FadeOut(what_m),
            FadeIn(diagram.skip_slots_group),
            *(Create(arc) for arc in skip_arcs),
            FadeIn(skip_note),
            run_time=1.8,
        )
        checkpoint(
            self,
            "full_u",
            title=title,
            enc_hdr=enc_hdr,
            dec_hdr=dec_hdr,
            diagram=diagram,
            skip_note=skip_note,
        )
        self.wait(max(2.6, 26.0 - self.time))
