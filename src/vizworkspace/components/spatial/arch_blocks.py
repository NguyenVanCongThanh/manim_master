"""Isometric 2D-vector tensor blocks and Encoder-Decoder network diagrams."""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, UP, Polygon, VGroup

from vizworkspace.design.theme import T, label


def _shade_hex(hex_color, factor):
    raw = hex_color.lstrip("#")
    if len(raw) != 6:
        return hex_color
    rgb = [int(raw[i : i + 2], 16) for i in (0, 2, 4)]
    if factor >= 1.0:
        out = [round(c + (255 - c) * (factor - 1.0)) for c in rgb]
    else:
        out = [round(c * factor) for c in rgb]
    return "#" + "".join(f"{max(0, min(255, c)):02X}" for c in out)


class TensorBlock(VGroup):
    """PlotNeuralNet-inspired isometric cuboid representing a CNN/3D-CNN tensor.

    Drawn strictly with 2D vector Polygons (front, top, right) so edges stay
    razor sharp and fast to render in Cairo without ThreeDScene overhead.
    """

    def __init__(
        self,
        width=0.45,
        height=1.6,
        depth=0.35,
        *,
        color=T.cyan,
        opacity=0.92,
        stroke_color=T.border_dark,
        stroke_width=T.strokes.thin,
        title=None,
        subtitle=None,
        title_size=T.type_scale.label,
        subtitle_size=T.type_scale.micro,
        depth_angle=0.58,
    ):
        super().__init__()
        self.body_width = float(width)
        self.body_height = float(height)
        self.body_depth = float(depth)
        self.base_color = color
        dx = float(depth) * np.cos(depth_angle)
        dy = float(depth) * np.sin(depth_angle)
        hw, hh = width / 2.0, height / 2.0

        p_bl = np.array([-hw, -hh, 0.0])
        p_br = np.array([hw, -hh, 0.0])
        p_tr = np.array([hw, hh, 0.0])
        p_tl = np.array([-hw, hh, 0.0])
        off = np.array([dx, dy, 0.0])

        self.front = Polygon(
            p_bl,
            p_br,
            p_tr,
            p_tl,
            fill_color=color,
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        self.top = Polygon(
            p_tl,
            p_tr,
            p_tr + off,
            p_tl + off,
            fill_color=_shade_hex(color, 1.24),
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        self.side = Polygon(
            p_br,
            p_br + off,
            p_tr + off,
            p_tr,
            fill_color=_shade_hex(color, 0.72),
            fill_opacity=opacity,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        self.cuboid = VGroup(self.front, self.top, self.side)
        # Re-center cuboid around origin for balanced placement.
        self.cuboid.move_to(np.zeros(3))
        self.add(self.cuboid)

        self.top_label = None
        self.bottom_label = None
        if title:
            self.top_label = label(title, title_size, T.white, bold=True, limit=2.6)
            self.top_label.next_to(self.cuboid, UP, buff=0.1)
            self.add(self.top_label)
        if subtitle:
            self.bottom_label = label(subtitle, subtitle_size, T.muted, limit=2.8)
            self.bottom_label.next_to(self.cuboid, DOWN, buff=0.1)
            self.add(self.bottom_label)

    def set_highlight(self, color=None, opacity=0.95):
        c = self.base_color if color is None else color
        self.front.set_fill(c, opacity=opacity)
        self.top.set_fill(_shade_hex(c, 1.24), opacity=opacity)
        self.side.set_fill(_shade_hex(c, 0.72), opacity=opacity)
        return self

    def fade_dim(self, opacity=0.22):
        self.front.set_fill(opacity=opacity)
        self.top.set_fill(opacity=opacity)
        self.side.set_fill(opacity=opacity)
        for lbl in (self.top_label, self.bottom_label):
            if lbl is not None:
                lbl.set_opacity(max(0.25, opacity))
        return self

    def restore(self, opacity=0.92):
        self.set_highlight(self.base_color, opacity=opacity)
        for lbl in (self.top_label, self.bottom_label):
            if lbl is not None:
                lbl.set_opacity(1.0)
        return self

    def animate_focus(self, active=True, *, active_opacity=0.92, dim_opacity=0.2):
        """Return smooth fill/label opacity animations instead of instant mutation."""
        from manim import AnimationGroup

        target = active_opacity if active else dim_opacity
        lbl_op = 1.0 if active else max(0.25, dim_opacity)
        anims = [
            face.animate.set_fill(opacity=target) for face in (self.front, self.top, self.side)
        ]
        for lbl in (self.top_label, self.bottom_label):
            if lbl is not None:
                anims.append(lbl.animate.set_opacity(lbl_op))
        return AnimationGroup(*anims)


def block_size_from_shape(channels, spatial_max, *, min_w=0.26, max_w=0.95, min_h=0.55, max_h=2.0):
    """Map channel count and max spatial size monotonically onto (width, height, depth)."""
    w = min_w + (max_w - min_w) * min(1.0, np.log2(max(channels, 1)) / 9.0)
    h = min_h + (max_h - min_h) * min(1.0, np.sqrt(max(spatial_max, 1)) / 8.0)
    d = 0.22 + 0.30 * min(1.0, np.sqrt(max(spatial_max, 1)) / 8.0)
    return float(w), float(h), float(d)


class UNetDiagram(VGroup):
    """Configurable Encoder-Bottleneck-Decoder U-shaped vector architecture diagram.

    Reusable for 2D U-Net, 3D U-Net, V-Net, FPN, or generic autoencoders.
    Each stage tuple is `(channels, d, h, w)` (or `(channels, h, w)` for 2D).
    """

    def __init__(
        self,
        stages,
        bottleneck,
        *,
        encoder_color=T.cyan,
        bottleneck_color=T.purple,
        decoder_color=T.amber,
        skip_color=T.green,
        x_step=1.65,
        y_step=1.18,
        show_skip_slots=True,
    ):
        super().__init__()
        if len(stages) < 2:
            raise ValueError("Expected at least 2 encoder/decoder stages")
        self.stages = list(stages)
        self.bottleneck_spec = bottleneck
        self.encoder_color = encoder_color
        self.bottleneck_color = bottleneck_color
        self.decoder_color = decoder_color
        self.skip_color = skip_color
        self.n_levels = len(stages)

        self.blocks: dict[str, TensorBlock] = {}
        self.encoder_group = VGroup()
        self.decoder_group = VGroup()
        self.skip_slots_group = VGroup()

        def fmt(spec):
            if len(spec) == 4:
                c, d, h, w = spec
                return f"{c}", f"{d}×{h}×{w}", max(d, h, w)
            c, h, w = spec
            return f"{c}", f"{h}×{w}", max(h, w)

        # Encoder descending left wing
        for lv, spec in enumerate(self.stages):
            c_txt, s_txt, smax = fmt(spec)
            bw, bh, bd = block_size_from_shape(spec[0], smax, max_w=0.68, max_h=1.45, min_h=0.62)
            x = -(self.n_levels - lv) * x_step
            y = (self.n_levels / 2.0 - lv) * y_step + 0.35
            blk = TensorBlock(
                width=bw,
                height=bh,
                depth=bd,
                color=encoder_color,
                title=f"C={c_txt}",
                subtitle=s_txt,
                title_size=15,
                subtitle_size=13,
            ).move_to([x, y, 0.0])
            self.blocks[f"enc_{lv}"] = blk
            self.encoder_group.add(blk)

        # Bottleneck at bottom center
        bc_txt, bs_txt, bsmax = fmt(bottleneck)
        bbw, bbh, bbd = block_size_from_shape(
            bottleneck[0], bsmax, max_w=0.88, max_h=1.05, min_h=0.58
        )
        by = (self.n_levels / 2.0 - self.n_levels) * y_step + 0.35
        bblk = TensorBlock(
            width=bbw,
            height=bbh,
            depth=bbd,
            color=bottleneck_color,
            title=f"C={bc_txt}",
            subtitle=bs_txt,
            title_size=15,
            subtitle_size=13,
        ).move_to([0.0, by, 0.0])
        self.blocks["bottleneck"] = bblk

        # Decoder ascending right wing (with optional side-by-side skip-concat slot)
        for lv in range(self.n_levels - 1, -1, -1):
            spec = self.stages[lv]
            c_txt, s_txt, smax = fmt(spec)
            bw, bh, bd = block_size_from_shape(spec[0], smax, max_w=0.68, max_h=1.45, min_h=0.62)
            x = (self.n_levels - lv) * x_step
            y = (self.n_levels / 2.0 - lv) * y_step + 0.35
            dec_blk = TensorBlock(
                width=bw,
                height=bh,
                depth=bd,
                color=decoder_color,
                title=f"C={c_txt}",
                subtitle=s_txt,
                title_size=15,
                subtitle_size=13,
            ).move_to([x, y, 0.0])
            self.blocks[f"dec_{lv}"] = dec_blk
            self.decoder_group.add(dec_blk)
            if show_skip_slots:
                skip_blk = TensorBlock(
                    width=bw * 0.72,
                    height=bh,
                    depth=bd,
                    color=skip_color,
                    opacity=0.88,
                )
                skip_blk.cuboid.next_to(dec_blk.cuboid, LEFT, buff=0.05)
                skip_blk.move_to(
                    [
                        dec_blk.cuboid.get_left()[0] - skip_blk.width / 2.0 - 0.04,
                        dec_blk.cuboid.get_center()[1],
                        0.0,
                    ]
                )
                self.blocks[f"skip_{lv}"] = skip_blk
                self.skip_slots_group.add(skip_blk)

        self.add(self.encoder_group, bblk, self.skip_slots_group, self.decoder_group)

    def focus_only(self, active_keys, *, dim_opacity=0.2):
        active = set(active_keys)
        for key, blk in self.blocks.items():
            if key in active:
                blk.restore()
            else:
                blk.fade_dim(dim_opacity)
        return self

    def animate_focus(self, active_keys, *, active_opacity=0.92, dim_opacity=0.2):
        """Smoothly spotlight `active_keys` while dimming all other blocks."""
        from manim import AnimationGroup

        active = set(active_keys)
        return AnimationGroup(
            *(
                blk.animate_focus(
                    key in active, active_opacity=active_opacity, dim_opacity=dim_opacity
                )
                for key, blk in self.blocks.items()
            )
        )
