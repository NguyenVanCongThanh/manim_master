"""Loopback-only shared HTTP viewer and Backblaze B2 console."""

from __future__ import annotations

import json
import mimetypes
import re
import threading
import time
import webbrowser
from collections.abc import Callable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from vizworkspace.core.paths import ROOT, confined
from vizworkspace.core.project import load, validate_id
from vizworkspace.engines.manim.profiles import PROFILES

from .frames import list_sheets
from .jobs import DuplicateJobError, JobManager
from .motion import VIEWER_CSS, VIEWER_HTML, VIEWER_JS

_ALLOWED_FILE = re.compile(
    r"^(?:video\.mp4|manifest\.json|technical\.json|layout\.json|thumbnail\.png|contact-sheet(?:-\d{2})?\.png|subtitles\.(?:vtt|srt)|frames/\d{3}\.png)$"
)
_ALLOWED_SERIES_FILE = re.compile(
    r"^(?:video\.mp4|manifest\.json|chapters\.txt|subtitles\.(?:vtt|srt))$"
)
_RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")
_JOB_ID_RE = re.compile(r"^[0-9a-f]{12}$")
_MAX_JSON_BODY_BYTES = 65536
_SECURITY_HEADERS = (
    (
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self'; media-src 'self'; img-src 'self'; object-src 'none'; frame-ancestors 'none'",
    ),
    ("X-Frame-Options", "DENY"),
    ("X-Content-Type-Options", "nosniff"),
    ("Cache-Control", "no-store"),
)
_PROFILE_ORDER = {
    name: idx for idx, name in enumerate(("final", "mid", "review", "preview", "smoke"))
}
_LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost"})


def _read_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _default_storage_factory():
    from vizworkspace.storage import S3Storage, load_storage_config

    return S3Storage(load_storage_config())


def discover_videos(root: Path | None = None) -> list[dict[str, Any]]:
    """List rendered project profiles under `<root>/outputs/projects`."""
    base = (root or ROOT) / "outputs" / "projects"
    if not base.is_dir():
        return []
    items: list[dict[str, Any]] = []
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


def discover_series(root: Path | None = None) -> list[dict[str, Any]]:
    """List assembled series profiles under `<root>/outputs/series`."""
    base = (root or ROOT) / "outputs" / "series"
    if not base.is_dir():
        return []
    items: list[dict[str, Any]] = []
    for series_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        try:
            validate_id(series_dir.name)
        except ValueError:
            continue
        for prof_dir in sorted(
            (p for p in series_dir.iterdir() if p.is_dir() and p.name in PROFILES),
            key=lambda p: _PROFILE_ORDER.get(p.name, 99),
        ):
            video = prof_dir / "video.mp4"
            if not video.is_file():
                continue
            manifest = _read_json(prof_dir / "manifest.json")
            segments = manifest.get("segments")
            items.append(
                {
                    "series": series_dir.name,
                    "profile": prof_dir.name,
                    "title": manifest.get("title") or series_dir.name,
                    "duration": manifest.get("duration"),
                    "sha256": manifest.get("sha256", ""),
                    "segments": len(segments) if isinstance(segments, list) else 0,
                    "has_subtitles": (prof_dir / "subtitles.vtt").is_file(),
                    "has_chapters": (prof_dir / "chapters.txt").is_file(),
                    "language": manifest.get("language", "en"),
                }
            )
    return items


def _resolve_media(root: Path, raw_path: str) -> Path | None:
    if raw_path.startswith("media/series/"):
        parts = raw_path.split("/", 4)
        if len(parts) != 5:
            return None
        _, _, series_id, prof, rel = parts
        try:
            validate_id(series_id)
        except ValueError:
            return None
        if prof not in PROFILES or not _ALLOWED_SERIES_FILE.fullmatch(rel):
            return None
        out_root = root / "outputs" / "series"
        try:
            prof_dir = confined(out_root, out_root / series_id / prof)
            target = confined(prof_dir, prof_dir / rel)
        except ValueError:
            return None
        return target if target.is_file() else None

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


def _load_real_project(project_id: str):
    try:
        return load(f"projects/{project_id}")
    except (OSError, ValueError):
        return load(f"examples/{project_id}")


def _validate_target(payload: dict[str, Any]) -> tuple[str, str, str]:
    kind = str(payload.get("kind", "project")).strip()
    if kind not in ("project", "series"):
        raise ValueError("kind must be 'project' or 'series'")
    item_id = str(payload.get("id", "")).strip()
    validate_id(item_id)
    profile = str(payload.get("profile", "")).strip()
    if profile not in PROFILES:
        raise ValueError(f"Invalid profile: {profile!r}")
    return kind, item_id, profile


def _as_bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    raise ValueError("Expected a boolean flag")


class _StorageCache:
    """Thread-safe TTL cache combining storage health and remote catalog into one list call."""

    def __init__(self, ttl_seconds: float = 120.0) -> None:
        self._ttl_seconds = ttl_seconds
        self._lock = threading.Lock()
        self._fetched_at: float | None = None
        self._status: dict[str, Any] | None = None
        self._remote: dict[str, Any] | None = None

    def invalidate(self) -> None:
        with self._lock:
            self._fetched_at = None
            self._status = None
            self._remote = None

    def get_snapshot(
        self,
        storage_factory: Callable[[], Any],
        *,
        force: bool = False,
    ) -> tuple[dict[str, Any], dict[str, Any] | None, int | None]:
        from vizworkspace.storage import summarize_remote_catalog

        with self._lock:
            now = time.monotonic()
            if (
                not force
                and self._fetched_at is not None
                and self._status is not None
                and self._remote is not None
                and (now - self._fetched_at) < self._ttl_seconds
            ):
                return self._status, self._remote, None

            try:
                storage = storage_factory()
            except (ImportError, ValueError) as exc:
                self._fetched_at = None
                self._status = None
                self._remote = None
                return (
                    {"configured": False, "ok": False, "error": str(exc)},
                    None,
                    HTTPStatus.SERVICE_UNAVAILABLE,
                )

            try:
                remote = summarize_remote_catalog(storage)
            except Exception as exc:  # noqa: BLE001
                self._fetched_at = None
                self._status = None
                self._remote = None
                return (
                    {
                        "configured": True,
                        "ok": False,
                        **storage.config.public_summary(),
                        "error": str(exc),
                    },
                    None,
                    HTTPStatus.BAD_GATEWAY,
                )

            status = {
                "configured": True,
                "ok": True,
                **storage.config.public_summary(),
            }
            self._fetched_at = now
            self._status = status
            self._remote = remote
            return status, remote, None


def make_handler(
    root: Path,
    storage_factory: Callable[[], Any] | None = None,
    job_manager: JobManager | None = None,
    storage_cache: _StorageCache | None = None,
):
    get_storage = storage_factory or _default_storage_factory
    jobs = job_manager or JobManager()
    cache = storage_cache or _StorageCache()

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

        def _send_json(self, data: Any, status: int = HTTPStatus.OK):
            payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self._send_bytes(payload, "application/json; charset=utf-8", status)

        def _verify_post_request(self) -> dict[str, Any] | None:
            if self.headers.get("X-Viz-Request") != "1":
                self._send_json(
                    {"error": "Missing required X-Viz-Request: 1 header"},
                    HTTPStatus.FORBIDDEN,
                )
                return None
            origin = self.headers.get("Origin")
            if origin:
                parsed = urlsplit(origin)
                if parsed.scheme not in ("http", "https") or parsed.hostname not in _LOCAL_HOSTS:
                    self._send_json(
                        {"error": "Cross-origin requests are not allowed"},
                        HTTPStatus.FORBIDDEN,
                    )
                    return None
            raw_len = self.headers.get("Content-Length")
            if raw_len is None:
                return {}
            try:
                length = int(raw_len)
            except ValueError:
                self._send_json({"error": "Invalid Content-Length"}, HTTPStatus.BAD_REQUEST)
                return None
            if length < 0:
                self._send_json({"error": "Invalid Content-Length"}, HTTPStatus.BAD_REQUEST)
                return None
            if length > _MAX_JSON_BODY_BYTES:
                self._send_json(
                    {"error": "Request body exceeds 64 KB limit"},
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                )
                return None
            raw_body = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                self._send_json({"error": "Invalid JSON body"}, HTTPStatus.BAD_REQUEST)
                return None
            if not isinstance(payload, dict):
                self._send_json({"error": "JSON body must be an object"}, HTTPStatus.BAD_REQUEST)
                return None
            return payload

        def _serve_file(self, target: Path):
            size = target.stat().st_size
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if target.suffix == ".vtt":
                ctype = "text/vtt; charset=utf-8"
            elif target.suffix == ".srt" or target.suffix == ".txt":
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

        def do_GET(self):
            parsed = urlsplit(self.path)
            path = unquote(parsed.path)
            query = parse_qs(parsed.query)
            force_refresh = query.get("refresh", ["0"])[0] == "1"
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
                self._send_json(discover_videos(root))
                return
            if path == "/api/series":
                self._send_json(discover_series(root))
                return
            if path == "/api/jobs":
                self._send_json({"jobs": jobs.list_jobs()})
                return
            if path.startswith("/api/jobs/"):
                job_id = path.removeprefix("/api/jobs/")
                if not _JOB_ID_RE.fullmatch(job_id):
                    self._send_json({"error": "Invalid job id"}, HTTPStatus.BAD_REQUEST)
                    return
                job = jobs.get(job_id)
                if job is None:
                    self._send_json({"error": "Job not found"}, HTTPStatus.NOT_FOUND)
                    return
                self._send_json(job)
                return
            if path == "/api/storage/status":
                status_data, _remote, _err_code = cache.get_snapshot(
                    get_storage, force=force_refresh
                )
                self._send_json(status_data)
                return
            if path == "/api/storage/remote":
                status_data, remote_data, err_code = cache.get_snapshot(
                    get_storage, force=force_refresh
                )
                if remote_data is None:
                    self._send_json(
                        {"error": status_data.get("error", "Storage unavailable")},
                        err_code or HTTPStatus.BAD_GATEWAY,
                    )
                    return
                self._send_json(remote_data)
                return

            target = _resolve_media(root, path.lstrip("/"))
            if target is None:
                self._send_bytes(b"Not found", "text/plain; charset=utf-8", HTTPStatus.NOT_FOUND)
                return
            self._serve_file(target)

        def do_POST(self):
            path = unquote(urlsplit(self.path).path)
            if path not in ("/api/storage/push", "/api/storage/pull", "/api/storage/share"):
                self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
                return
            payload = self._verify_post_request()
            if payload is None:
                return
            try:
                kind, item_id, profile = _validate_target(payload)
            except (ValueError, TypeError) as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return

            try:
                storage = get_storage()
            except (ImportError, ValueError) as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.SERVICE_UNAVAILABLE)
                return

            if path == "/api/storage/share":
                from vizworkspace.storage import share_project_by_id, share_series_by_id

                filename = str(payload.get("file", "video.mp4"))
                try:
                    expires_in = int(payload.get("expires_in", 86400))
                except (TypeError, ValueError):
                    self._send_json(
                        {"error": "expires_in must be an integer"}, HTTPStatus.BAD_REQUEST
                    )
                    return
                try:
                    if kind == "series":
                        res = share_series_by_id(
                            storage,
                            item_id,
                            profile,
                            filename=filename,
                            expires_in=expires_in,
                        )
                    else:
                        res = share_project_by_id(
                            storage,
                            item_id,
                            profile,
                            filename=filename,
                            expires_in=expires_in,
                        )
                except ValueError as exc:
                    status = (
                        HTTPStatus.NOT_FOUND
                        if "not found" in str(exc).lower()
                        else HTTPStatus.BAD_REQUEST
                    )
                    self._send_json({"error": str(exc)}, status)
                    return
                except Exception as exc:  # noqa: BLE001
                    self._send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
                    return
                self._send_json(res)
                return

            try:
                force = _as_bool(payload.get("force"), False)
                include_frames = _as_bool(payload.get("include_frames"), False)
                include_bundle = _as_bool(payload.get("include_bundle"), False)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return

            target_key = f"{kind}:{item_id}:{profile}"
            if path == "/api/storage/push":
                from vizworkspace.storage import (
                    push_project,
                    push_project_outputs,
                    push_series_by_id,
                )

                def _push_task():
                    try:
                        if kind == "series":
                            return push_series_by_id(
                                storage,
                                item_id,
                                profile,
                                force=force,
                                outputs_root=root,
                            )
                        if include_bundle and root.resolve() == ROOT.resolve():
                            proj = _load_real_project(item_id)
                            return push_project(
                                storage,
                                proj,
                                profile,
                                force=force,
                                include_frames=include_frames,
                                include_bundle=True,
                            )
                        if include_bundle:
                            raise ValueError(
                                "Bundle export is only supported for workspace projects"
                            )
                        return push_project_outputs(
                            storage,
                            item_id,
                            root / "outputs" / "projects" / item_id,
                            profile,
                            force=force,
                            include_frames=include_frames,
                        )
                    finally:
                        cache.invalidate()

                try:
                    job = jobs.submit("push", target_key, _push_task)
                except DuplicateJobError as exc:
                    self._send_json({"error": str(exc)}, HTTPStatus.CONFLICT)
                    return
                self._send_json(job, HTTPStatus.ACCEPTED)
                return

            from vizworkspace.storage import pull_project_outputs, pull_series_by_id

            def _pull_task():
                try:
                    if kind == "series":
                        return pull_series_by_id(
                            storage,
                            item_id,
                            profile,
                            force=force,
                            outputs_root=root,
                        )
                    return pull_project_outputs(
                        storage,
                        item_id,
                        root / "outputs" / "projects" / item_id,
                        profile,
                        force=force,
                        include_frames=include_frames,
                    )
                finally:
                    cache.invalidate()

            try:
                job = jobs.submit("pull", target_key, _pull_task)
            except DuplicateJobError as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.CONFLICT)
                return
            self._send_json(job, HTTPStatus.ACCEPTED)

        def log_message(self, format, *args):
            return

    return ViewerHandler


class ViewerServer(ThreadingHTTPServer):
    """ThreadingHTTPServer that owns and cleanly shuts down its JobManager."""

    def __init__(self, server_address, handler_class, job_manager: JobManager):
        self.job_manager = job_manager
        super().__init__(server_address, handler_class)

    def server_close(self) -> None:
        self.job_manager.shutdown(wait=False)
        super().server_close()


def create_server(
    port: int = 8765,
    root: Path | None = None,
    storage_factory: Callable[[], Any] | None = None,
) -> ViewerServer:
    """Create a loopback-only shared viewer server."""
    jobs = JobManager()
    handler = make_handler(root or ROOT, storage_factory=storage_factory, job_manager=jobs)
    return ViewerServer(("127.0.0.1", port), handler, jobs)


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
