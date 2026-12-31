"""Compatibility exports for existing projects."""

from vizworkspace.core.narration import MAX_READING_CPS, Cue, NarrationSpec, load_narration
from vizworkspace.media.audio import mux_audio
from vizworkspace.media.subtitles import render_srt, render_vtt, write_subtitles

__all__ = [
    "MAX_READING_CPS",
    "Cue",
    "NarrationSpec",
    "load_narration",
    "mux_audio",
    "render_srt",
    "render_vtt",
    "write_subtitles",
]
