"""Shared viewer UI assets and motion sample planning."""

from pathlib import Path

from vizworkspace.core.timing import sample_times

_ASSETS_DIR = Path(__file__).with_name("viewer_assets")

VIEWER_HTML = (_ASSETS_DIR / "index.html").read_text(encoding="utf-8")
VIEWER_CSS = (_ASSETS_DIR / "viewer.css").read_text(encoding="utf-8")
VIEWER_JS = (_ASSETS_DIR / "viewer.js").read_text(encoding="utf-8")

__all__ = ["VIEWER_CSS", "VIEWER_HTML", "VIEWER_JS", "sample_times"]
