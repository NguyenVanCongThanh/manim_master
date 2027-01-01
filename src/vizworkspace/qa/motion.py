"""Minimal placeholder viewer UI assets and sample planning.

The previous viewer UI was archived to `archive/legacy-viewer/motion_viewer_ui.py`
so a new interface can be introduced later without breaking `viewer.py` or tests.
"""

from vizworkspace.core.timing import sample_times

VIEWER_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>vizworkspace viewer (placeholder)</title>
<link rel="stylesheet" href="/viewer.css">
</head>
<body>
<main>
  <h1>vizworkspace viewer</h1>
  <p>Legacy viewer UI has been archived to <code>archive/legacy-viewer/motion_viewer_ui.py</code>.</p>
  <p>Media catalog API remains available at <a href="/api/videos">/api/videos</a>.</p>
</main>
<script src="/viewer.js" defer></script>
</body>
</html>
"""

VIEWER_CSS = (
    "body{margin:4rem auto;max-width:640px;padding:0 1rem;background:#0b1320;"
    "color:#edf3fa;font:16px/1.6 system-ui,sans-serif}a{color:#95f3c7}"
)

VIEWER_JS = "/* Placeholder viewer script. See archive/legacy-viewer/motion_viewer_ui.py. */\n"


__all__ = ["VIEWER_CSS", "VIEWER_HTML", "VIEWER_JS", "sample_times"]
