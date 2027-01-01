"""Global 3Blue1Brown-inspired design tokens, stroke hierarchy, and font registration.

Pure-Python module at import time: Manim and ManimPango are imported lazily so CLI,
QA, and pure-NumPy domain modules can import palette/stroke tokens with zero overhead.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

_DEFAULT_FONT_DIRS = (
    "/usr/share/texmf/fonts/opentype/public/lm",
    "/usr/local/share/fonts/lm",
)

_FONT_FILE_GLOBS = (
    "lmroman10-*.otf",
    "lmmono10-*.otf",
    "lmsans10-*.otf",
)

_FONT_CANDIDATES = {
    "serif": ("Latin Modern Roman", "STIXGeneral", "Noto Serif", "DejaVu Serif"),
    "mono": ("Latin Modern Mono", "Noto Sans Mono", "DejaVu Sans Mono"),
    "sans": ("Latin Modern Sans", "Noto Sans", "DejaVu Sans"),
}


@dataclass(frozen=True)
class Strokes:
    """Single global stroke-width scale shared across grids, prisms, arcs, and overlays."""

    hairline: float = 0.8
    thin: float = 1.2
    normal: float = 1.8
    connector: float = 2.6
    emphasis: float = 3.2
    halo: float = 8.0


@dataclass(frozen=True)
class TypeScale:
    """Consistent typographic hierarchy sized for 16:9 1080p and 360px review thumbnails."""

    title: int = 38
    section: int = 28
    math: int = 36
    body: int = 22
    caption: int = 20
    label: int = 19
    micro: int = 16


S = Strokes()
TS = TypeScale()


@lru_cache(maxsize=1)
def register_bundled_fonts() -> tuple[str, ...]:
    """Register installed Latin Modern OpenType faces with ManimPango once per process.

    Conda/micromamba builds of Pango may not scan `/usr/share/texmf/fonts/opentype/public/lm`,
    so registering those files in-process eliminates silent fallback to DejaVu Sans without
    touching global system font configuration.
    """
    extra_env = os.getenv("VIZ_FONT_DIRS", "")
    search_dirs = [
        Path(p) for p in (*_DEFAULT_FONT_DIRS, *(d for d in extra_env.split(os.pathsep) if d))
    ]
    registered: list[str] = []
    try:
        import manimpango
    except ImportError:
        return ()
    for directory in search_dirs:
        if not directory.is_dir():
            continue
        for pattern in _FONT_FILE_GLOBS:
            for font_file in sorted(directory.glob(pattern)):
                if manimpango.register_font(str(font_file)):
                    registered.append(str(font_file))
    return tuple(registered)


def available_fonts() -> set[str]:
    """Return font families currently visible to ManimPango (after local registration)."""
    register_bundled_fonts()
    try:
        import manimpango
    except ImportError:
        return set()
    return set(manimpango.list_fonts())


def resolve_font(role: str) -> str:
    """Pick the highest-priority installed font family for `serif`, `mono`, or `sans`."""
    candidates = _FONT_CANDIDATES[role]
    installed = available_fonts()
    for name in candidates:
        if name in installed:
            return name
    return candidates[-1]


@dataclass(frozen=True)
class Theme:
    """Semantic palette, border hierarchy, typography, and stroke tokens."""

    name: str = "3b1b"
    bg: str = "#000000"
    surface: str = "#0E131D"
    surface_alt: str = "#161D2B"
    white: str = "#F4F6FA"
    muted: str = "#9AA5B4"

    # 3Blue1Brown-aligned semantic hues (matching Manim CE BLUE_C / TEAL_C / GREEN_C / etc.)
    cyan: str = "#58C4DD"
    blue: str = "#58C4DD"
    blue_light: str = "#9CDCEB"
    blue_dark: str = "#236B8E"

    teal: str = "#5CD0B3"
    teal_dark: str = "#49A88F"

    green: str = "#83C167"
    green_light: str = "#C9E2AE"
    green_dark: str = "#699C52"

    amber: str = "#F0AC5F"
    amber_light: str = "#F7C797"
    amber_dark: str = "#C78D46"

    yellow: str = "#F7D96F"
    yellow_light: str = "#FFF1B6"
    yellow_dark: str = "#E8C11C"

    purple: str = "#9A72AC"
    purple_light: str = "#CAA3E8"
    purple_dark: str = "#644172"

    red: str = "#FC6255"
    red_light: str = "#F7A1A3"
    red_dark: str = "#CF5044"

    # Unified neutral & border hierarchy
    border_subtle: str = "#2D3646"
    border_default: str = "#4B5668"
    border_strong: str = "#7B8798"
    border_dark: str = "#0A0E17"
    grid_line: str = "#1A2230"

    # Typography aligned with LaTeX Computer Modern / 3Blue1Brown
    font: str = "Latin Modern Roman"
    mono: str = "Latin Modern Mono"
    sans: str = "Latin Modern Sans"

    strokes: Strokes = field(default_factory=Strokes)
    type_scale: TypeScale = field(default_factory=TypeScale)


CLASSIC_3B1B = Theme()

MIDNIGHT_THEME = Theme(
    name="midnight",
    bg="#0B1020",
    surface="#182238",
    surface_alt="#202D48",
    white="#F1F5F9",
    muted="#A7B5CA",
    cyan="#38BDF8",
    blue="#38BDF8",
    blue_light="#7DD3FC",
    blue_dark="#0284C7",
    purple="#A78BFA",
    purple_light="#C4B5FD",
    purple_dark="#6D28D9",
    green="#4ADE80",
    green_light="#86EFAC",
    green_dark="#15803D",
    amber="#FBBF24",
    amber_light="#FDE68A",
    amber_dark="#B45309",
    red="#FB7185",
    red_light="#FDA4AF",
    red_dark="#BE123C",
    border_subtle="#334155",
    border_default="#475B7A",
    border_strong="#64748B",
    border_dark="#091321",
    grid_line="#1E293B",
    font="Noto Sans",
    mono="DejaVu Sans Mono",
    sans="Noto Sans",
)

THEMES: dict[str, Theme] = {
    "3b1b": CLASSIC_3B1B,
    "midnight": MIDNIGHT_THEME,
}


def get_theme(name: str | None = None) -> Theme:
    """Return the active theme (selected via argument or `VIZ_THEME`, default `'3b1b'`)."""
    key = (name or os.getenv("VIZ_THEME") or "3b1b").strip().lower()
    if key not in THEMES:
        raise ValueError(f"Unknown theme {key!r}; expected one of {sorted(THEMES)}")
    return THEMES[key]


T = get_theme()


def _pick_family(theme: Theme, *, mono: bool, sans: bool) -> str:
    installed = available_fonts()
    desired = theme.mono if mono else (theme.sans if sans else theme.font)
    if desired in installed:
        return desired
    role = "mono" if mono else ("sans" if sans else "serif")
    for fallback in _FONT_CANDIDATES[role]:
        if fallback in installed:
            return fallback
    return desired


def apply_theme(scene, theme: Theme = T) -> Theme:
    """Configure background color and register bundled fonts for any Manim scene."""
    register_bundled_fonts()
    scene.camera.background_color = theme.bg
    return theme


def label(
    value,
    size=24,
    color=None,
    *,
    bold=False,
    italic=False,
    mono=False,
    sans=False,
    limit=12,
    theme: Theme = T,
):
    """Create a Pango `Text` label using unified theme typography and shrink tracking.

    Use `mono=True` strictly for literal code, array indices, or config identifiers.
    """
    from manim import BOLD, ITALIC, NORMAL, Text

    family = _pick_family(theme, mono=mono, sans=sans)
    obj = Text(
        str(value),
        font=family,
        font_size=size,
        weight=BOLD if bold else NORMAL,
        slant=ITALIC if italic else NORMAL,
        color=theme.white if color is None else color,
        disable_ligatures=mono,
    )
    natural_width = obj.width
    if natural_width > limit:
        scale_factor = limit / natural_width
        obj.scale_to_fit_width(limit)
        obj._viz_shrunk = {
            "text": str(value)[:48],
            "from_size": size,
            "scale": round(scale_factor, 3),
            "effective_size": round(size * scale_factor, 1),
        }
    return obj


def tex(expr, size=None, color=None, *, theme: Theme = T):
    """Create a LaTeX `MathTex` expression matched visually to `Latin Modern Roman`."""
    from manim import MathTex

    return MathTex(
        str(expr),
        font_size=theme.type_scale.math if size is None else size,
        color=theme.white if color is None else color,
    )
