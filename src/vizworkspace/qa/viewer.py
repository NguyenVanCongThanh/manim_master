"""Loopback-only shared HTTP viewer for all rendered videos under outputs/projects/."""

import json
import mimetypes
import re
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from vizworkspace.core.paths import ROOT, confined
from vizworkspace.core.project import validate_id
from vizworkspace.engines.manim.profiles import PROFILES

from .frames import list_sheets
from .motion import VIEWER_CSS, VIEWER_HTML, VIEWER_JS

_ALLOWED_FILE = re.compile(
    r"^(?:video\.mp4|manifest\.json|technical\.json|layout\.json|thumbnail\.png|contact-sheet(?:-\d{2})?\.png|subtitles\.(?:vtt|srt)|frames/\d{3}\.png)$"
)
_RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")
_SECURITY_HEADERS = (
    (
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self'; media-src 'self'; img-src 'self'; object-src 'none'; frame-ancestors 'none'",
    ),
    ("X-Frame-Options", "DENY"),
    ("X-Content-Type-Options", "nosniff"),
    ("Cache-Control", "no-store"),
)
_PROFILE_ORDER = {name: idx for idx, name in enumerate(("final", "review", "preview", "smoke"))}


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def discover_videos(root: Path | None = None) -> list[dict]:
    """List rendered project profiles under `<root>/outputs/projects`."""
    base = (root or ROOT) / "outputs" / "projects"
    if not base.is_dir():
        return []
    items: list[dict] = []
    for proj_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        try:
            validate_id(proj_dir.name)
        except ValueError:
            continue
        for prof_dir in sorted(
            (p for p in proj_dir.iterdir() if p.is_dir() and p.name in PROFILES),
            key=lambda p: _PROFILE_ORDER.get(p.name, 99),
        ):
            video = prof_dir / "video.mp4"
            if not video.is_file():
                continue
            tech = _read_json(prof_dir / "technical.json")
            manifest = _read_json(prof_dir / "manifest.json")
            items.append(
                {
                    "project": proj_dir.name,
                    "profile": prof_dir.name,
                    "width": tech.get("width"),
                    "height": tech.get("height"),
                    "fps": tech.get("fps") or PROFILES[prof_dir.name][2],
                    "duration": tech.get("duration"),
                    "sha256": tech.get("sha256") or manifest.get("sha256", ""),
                    "motion": tech.get("motion", {}),
                    "sheets": tech.get("sheets") or list_sheets(prof_dir),
                    "has_subtitles": (prof_dir / "subtitles.vtt").is_file(),
                    "has_technical": (prof_dir / "technical.json").is_file(),
                    "language": tech.get("language", "en"),
                }
            )
    return items


def _resolve_media(root: Path, raw_path: str) -> Path | None:
    parts = raw_path.split("/", 3)
    if len(parts) != 4 or parts[0] != "media":
        return None
    _, proj, prof, rel = parts
    try:
        validate_id(proj)
    except ValueError:
        return None
    if prof not in PROFILES or not _ALLOWED_FILE.fullmatch(rel):
        return None
    out_root = root / "outputs" / "projects"
    try:
        prof_dir = confined(out_root, out_root / proj / prof)
        target = confined(prof_dir, prof_dir / rel)
    except ValueError:
        return None
    return target if target.is_file() else None


def _parse_range(header: str, size: int) -> tuple[int, int] | None:
    match = _RANGE_RE.fullmatch(header.strip())
    if not match or size <= 0:
        return None
    start_s, end_s = match.groups()
    if not start_s and not end_s:
        return None
    if start_s:
        start = int(start_s)
        end = int(end_s) if end_s else size - 1
    else:
        suffix = int(end_s)
        if suffix <= 0:
            return None
        start = max(0, size - suffix)
        end = size - 1
    if start >= size or end < start:
        return None
    return start, min(end, size - 1)


def make_handler(root: Path):
    class ViewerHandler(BaseHTTPRequestHandler):
        def _send_headers(self, status: int, content_type: str, length: int, extra=()):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(length))
            for k, v in _SECURITY_HEADERS:
                self.send_header(k, v)
            for k, v in extra:
                self.send_header(k, v)
            self.end_headers()

        def _send_bytes(self, body: bytes, content_type: str, status: int = HTTPStatus.OK):
            self._send_headers(status, content_type, len(body))
            self.wfile.write(body)

        def do_GET(self):
            path = unquote(urlsplit(self.path).path)
            if path in ("/", "/index.html"):
                self._send_bytes(VIEWER_HTML.encode("utf-8"), "text/html; charset=utf-8")
                return
            if path == "/viewer.css":
                self._send_bytes(VIEWER_CSS.encode("utf-8"), "text/css; charset=utf-8")
                return
            if path == "/viewer.js":
                self._send_bytes(VIEWER_JS.encode("utf-8"), "application/javascript; charset=utf-8")
                return
            if path == "/api/videos":
                payload = json.dumps(discover_videos(root), ensure_ascii=False).encode("utf-8")
                self._send_bytes(payload, "application/json; charset=utf-8")
                return
            target = _resolve_media(root, path.lstrip("/"))
            if target is None:
                self._send_bytes(b"Not found", "text/plain; charset=utf-8", HTTPStatus.NOT_FOUND)
                return
            size = target.stat().st_size
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if target.suffix == ".vtt":
                ctype = "text/vtt; charset=utf-8"
            elif target.suffix == ".srt":
                ctype = "text/plain; charset=utf-8"
            range_hdr = self.headers.get("Range")
            extra = [("Accept-Ranges", "bytes")]
            if range_hdr:
                span = _parse_range(range_hdr, size)
                if span is None:
                    self._send_headers(
                        HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE,
                        "text/plain; charset=utf-8",
                        0,
                        [("Content-Range", f"bytes */{size}")],
                    )
                    return
                start, end = span
                length = end - start + 1
                extra.append(("Content-Range", f"bytes {start}-{end}/{size}"))
                self._send_headers(HTTPStatus.PARTIAL_CONTENT, ctype, length, extra)
                with target.open("rb") as fh:
                    fh.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = fh.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
                return
            self._send_headers(HTTPStatus.OK, ctype, size, extra)
            with target.open("rb") as fh:
                while chunk := fh.read(65536):
                    self.wfile.write(chunk)

        def log_message(self, format, *args):
            return

    return ViewerHandler


def create_server(port: int = 8765, root: Path | None = None) -> ThreadingHTTPServer:
    """Create a loopback-only shared viewer server."""
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(root or ROOT))


def serve(port: int = 8765, *, open_browser: bool = True, root: Path | None = None) -> dict:
    """Run the shared viewer on 127.0.0.1 until interrupted."""
    server = create_server(port, root=root)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Serving vizworkspace viewer at {url} (Ctrl-C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return {"url": url, "stopped": True}
