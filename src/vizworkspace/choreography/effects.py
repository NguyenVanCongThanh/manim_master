"""Reusable 3Blue1Brown-style Cairo-safe optical accents, HUD headers, and meters."""

from __future__ import annotations

import numpy as np
from manim import (
    LEFT,
    RIGHT,
    UP,
    Line,
    Rectangle,
    ShowPassingFlash,
    VGroup,
)

from vizworkspace.design.theme import T, Theme, label, tex


def glow_stroke(vmob, *, color=None, core_width=None, halo_opacity=0.22, theme: Theme = T):
    """Wrap a curve/arrow with soft layered halo strokes for subtle 3B1B optical bloom."""
    c = color if color is not None else vmob.get_stroke_color()
    w = theme.strokes.connector if core_width is None else core_width
    outer = vmob.copy().set_stroke(color=c, width=w * 3.4, opacity=halo_opacity * 0.45)
    inner = vmob.copy().set_stroke(color=c, width=w * 2.0, opacity=halo_opacity)
    vmob.set_stroke(color=c, width=w, opacity=1.0)
    return VGroup(outer, inner, vmob)


def passing_pulse(path, *, color=None, time_width=0.42, width=None, theme: Theme = T):
    """Return a crisp glowing pulse animation traveling along `path`."""
    c = theme.yellow_light if color is None else color
    w = theme.strokes.emphasis * 1.35 if width is None else width
    flash_copy = path.copy().set_stroke(color=c, width=w, opacity=1.0)
    return ShowPassingFlash(flash_copy, time_width=time_width)


def hud_header(
    title_text: str,
    *,
    right_label: str | None = None,
    right_tex: str | None = None,
    accent: str | None = None,
    show_rule: bool = True,
    theme: Theme = T,
) -> VGroup:
    """Create a unified screen-space header bar with 3B1B serif typography."""
    title = label(
        title_text,
        theme.type_scale.title - 6,
        theme.white,
        bold=True,
        limit=7.8,
        theme=theme,
    ).move_to([-6.35, 3.30, 0.0], aligned_edge=LEFT)
    group = VGroup(title)
    tag_color = theme.muted if accent is None else accent
    if right_tex is not None:
        tag = tex(right_tex, size=theme.type_scale.body + 4, color=tag_color, theme=theme).move_to(
            [6.35, 3.30, 0.0], aligned_edge=RIGHT
        )
        group.add(tag)
    elif right_label is not None:
        tag = label(
            right_label,
            theme.type_scale.label,
            tag_color,
            italic=True,
            limit=5.4,
            theme=theme,
        ).move_to([6.35, 3.30, 0.0], aligned_edge=RIGHT)
        group.add(tag)
    if show_rule:
        rule = Line(
            [-6.35, 2.90, 0.0],
            [6.35, 2.90, 0.0],
            color=theme.border_subtle,
            stroke_width=theme.strokes.hairline,
        )
        group.add(rule)
    return group


class MeterBar(VGroup):
    """Unified, smooth-animating progress/intuition gauge styled from global Theme."""

    def __init__(
        self,
        title_text: str,
        color: str,
        frac: float = 0.0,
        *,
        width: float = 2.6,
        height: float = 0.20,
        theme: Theme = T,
    ):
        super().__init__()
        self.bar_width = float(width)
        self.bar_height = float(height)
        self.color = color
        self.track = Rectangle(
            width=self.bar_width,
            height=self.bar_height,
            stroke_color=theme.border_default,
            stroke_width=theme.strokes.thin,
            fill_color=theme.surface,
            fill_opacity=0.92,
        )
        self.fill = self._make_fill(frac)
        self.title = label(
            title_text, theme.type_scale.label - 1, color, bold=True, limit=width + 0.6, theme=theme
        ).next_to(self.track, UP, buff=0.09)
        self.add(self.track, self.fill, self.title)

    def _make_fill(self, frac: float) -> Rectangle:
        clamped = float(np.clip(frac, 0.0, 1.0))
        inner_w = max(0.04, (self.bar_width - 0.03) * clamped)
        bar = Rectangle(
            width=inner_w,
            height=self.bar_height - 0.03,
            stroke_width=0.0,
            fill_color=self.color,
            fill_opacity=0.95,
        )
        bar.align_to(self.track, LEFT).shift(RIGHT * 0.015)
        bar.set_y(self.track.get_y())
        return bar

    def animate_to(self, frac: float):
        """Return a smooth animation resizing the fill bar anchored at its left edge."""
        target = self._make_fill(frac)
        return self.fill.animate.become(target)


def subtle_floor_grid(
    width: float = 14.0,
    height: float = 6.0,
    *,
    step: float = 1.0,
    y_offset: float = -1.75,
    z_offset: float = 0.0,
    opacity: float = 0.48,
    theme: Theme = T,
) -> VGroup:
    """Create a restrained 3D horizontal reference plane (`X–Z`) for spatial depth cues."""
    lines = VGroup()
    xs = np.arange(-width / 2.0, width / 2.0 + 1e-6, step)
    zs = np.arange(-height / 2.0, height / 2.0 + 1e-6, step)
    for x in xs:
        lines.add(
            Line(
                np.array([x, y_offset, z_offset - height / 2.0]),
                np.array([x, y_offset, z_offset + height / 2.0]),
                color=theme.grid_line,
                stroke_width=theme.strokes.hairline,
                stroke_opacity=opacity,
            )
        )
    for z in zs:
        lines.add(
            Line(
                np.array([-width / 2.0, y_offset, z_offset + z]),
                np.array([width / 2.0, y_offset, z_offset + z]),
                color=theme.grid_line,
                stroke_width=theme.strokes.hairline,
                stroke_opacity=opacity,
            )
        )
    return lines
