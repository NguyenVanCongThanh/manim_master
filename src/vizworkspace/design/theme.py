from dataclasses import dataclass

from manim import BOLD, NORMAL, Text


@dataclass(frozen=True)
class Theme:
    bg: str = "#0B1020"
    surface: str = "#182238"
    white: str = "#F1F5F9"
    muted: str = "#A7B5CA"
    cyan: str = "#38BDF8"
    purple: str = "#A78BFA"
    green: str = "#4ADE80"
    amber: str = "#FBBF24"
    red: str = "#FB7185"
    font: str = "Noto Sans"
    mono: str = "DejaVu Sans Mono"


T = Theme()


def label(value, size=26, color=T.white, *, bold=False, mono=False, limit=12, theme=T):
    obj = Text(
        str(value),
        font=theme.mono if mono else theme.font,
        font_size=size,
        weight=BOLD if bold else NORMAL,
        color=color,
        disable_ligatures=True,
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
