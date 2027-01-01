"""Unit and HTTP API tests for the viewer B2 storage console and JobManager."""

from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import pytest

from vizworkspace.core.manifest import digest
from vizworkspace.qa.jobs import DuplicateJobError, JobManager
from vizworkspace.qa.motion import VIEWER_CSS, VIEWER_HTML, VIEWER_JS
from vizworkspace.qa.viewer import create_server, discover_series, discover_videos
from vizworkspace.storage import (
    S3Storage,
    StorageConfig,
    share_series,
    summarize_remote_catalog,
)


class _FakeClientError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


class _FakeS3Client:
    def __init__(self) -> None:
        self.objects: dict[str, dict] = {}
        self.list_calls = 0

    def head_bucket(self, Bucket: str) -> dict:
        return {"Bucket": Bucket}

    def head_object(self, Bucket: str, Key: str) -> dict:
        if Key not in self.objects:
            raise _FakeClientError("404")
        obj = self.objects[Key]
        return {
            "ContentLength": len(obj["body"]),
            "ContentType": obj["content_type"],
            "Metadata": dict(obj["metadata"]),
        }

    def upload_file(
        self,
        Filename: str,
        Bucket: str,
        Key: str,
        ExtraArgs: dict | None = None,
    ) -> None:
        extra = ExtraArgs or {}
        self.objects[Key] = {
            "body": Path(Filename).read_bytes(),
            "content_type": extra.get("ContentType", "application/octet-stream"),
            "metadata": dict(extra.get("Metadata") or {}),
            "last_modified": datetime.now(UTC),
        }

    def download_file(self, Bucket: str, Key: str, Filename: str) -> None:
        if Key not in self.objects:
            raise _FakeClientError("NoSuchKey")
        Path(Filename).write_bytes(self.objects[Key]["body"])

    def list_objects_v2(
        self,
        Bucket: str,
        Prefix: str = "",
        MaxKeys: int = 1000,
        ContinuationToken: str | None = None,
    ) -> dict:
        self.list_calls += 1
        matching = sorted(k for k in self.objects if k.startswith(Prefix))
        start = int(ContinuationToken) if ContinuationToken else 0
        page = matching[start : start + MaxKeys]
        next_idx = start + MaxKeys
        resp: dict = {
            "Contents": [
                {
                    "Key": k,
                    "Size": len(self.objects[k]["body"]),
                    "LastModified": self.objects[k]["last_modified"],
                }
                for k in page
            ],
            "IsTruncated": next_idx < len(matching),
        }
        if resp["IsTruncated"]:
            resp["NextContinuationToken"] = str(next_idx)
        return resp

    def generate_presigned_url(
        self,
        ClientMethod: str,
        Params: dict,
        ExpiresIn: int,
    ) -> str:
        return f"https://example.invalid/{Params['Bucket']}/{Params['Key']}?exp={ExpiresIn}"


def _make_storage(prefix: str = "") -> tuple[S3Storage, _FakeS3Client]:
    cfg = StorageConfig(
        endpoint="https://s3.us-west-004.backblazeb2.com",
        region="us-west-004",
        bucket="viewer-test-bucket",
        access_key_id="secret-id-never-expose",
        secret_access_key="secret-key-never-expose",
        prefix=prefix,
    )
    fake = _FakeS3Client()
    return S3Storage(cfg, client=fake), fake


def _json_get(url: str) -> tuple[int, dict | list]:
    with urllib.request.urlopen(url) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def _json_post(
    url: str,
    payload: dict,
    *,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict]:
    req_headers = {"Content-Type": "application/json", "X-Viz-Request": "1"}
    if headers is not None:
        req_headers = headers
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=req_headers,
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def _wait_job(base: str, job_id: str, timeout: float = 5.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        _, job = _json_get(f"{base}/api/jobs/{job_id}")
        if job["status"] in ("done", "error"):
            return job
        time.sleep(0.05)
    raise AssertionError(f"Job {job_id} did not finish within {timeout}s")


def test_viewer_assets_safety():
    assert "innerHTML" not in VIEWER_JS
    assert "outerHTML" not in VIEWER_JS
    assert "insertAdjacentHTML" not in VIEWER_JS
    assert "/viewer.js" in VIEWER_HTML
    assert "--bg" in VIEWER_CSS


def test_job_manager_lifecycle():
    mgr = JobManager(max_workers=2, max_history=2)
    gate = threading.Event()
    try:
        j1 = mgr.submit("push", "project:a:mid", lambda: (gate.wait(2), {"ok": True})[1])
        with pytest.raises(DuplicateJobError):
            mgr.submit("push", "project:a:mid", lambda: {"ok": True})
        gate.set()

        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            cur = mgr.get(j1["id"])
            if cur and cur["status"] == "done":
                break
            time.sleep(0.02)
        assert mgr.get(j1["id"])["status"] == "done"

        def _boom():
            raise RuntimeError("boom")

        j2 = mgr.submit("pull", "project:b:final", _boom)
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            cur = mgr.get(j2["id"])
            if cur and cur["status"] == "error":
                break
            time.sleep(0.02)
        assert mgr.get(j2["id"])["error"] == "boom"

        j3 = mgr.submit("push", "project:c:final", lambda: {"ok": True})
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            cur = mgr.get(j3["id"])
            if cur and cur["status"] == "done":
                break
            time.sleep(0.02)
        assert len(mgr.list_jobs()) == 2
    finally:
        mgr.shutdown(wait=True)


def test_discover_order_and_series_share(tmp_path):
    for profile in ("preview", "mid", "final"):
        prof_dir = tmp_path / "outputs" / "projects" / "demo-proj" / profile
        prof_dir.mkdir(parents=True)
        (prof_dir / "video.mp4").write_bytes(b"mp4")

    videos = discover_videos(tmp_path)
    assert [v["profile"] for v in videos] == ["final", "mid", "preview"]

    sdir = tmp_path / "outputs" / "series" / "demo-series" / "final"
    sdir.mkdir(parents=True)
    (sdir / "video.mp4").write_bytes(b"series-mp4")
    (sdir / "chapters.txt").write_text("00:00 Intro\n")
    (sdir / "manifest.json").write_text(
        json.dumps({"title": "Demo Series", "sha256": "abc", "segments": [{}, {}]})
    )
    series = discover_series(tmp_path)
    assert len(series) == 1
    assert series[0]["series"] == "demo-series"
    assert series[0]["segments"] == 2
    assert series[0]["has_chapters"] is True

    storage, fake = _make_storage(prefix="viz")
    now = datetime.now(UTC)
    fake.objects["viz/renders/demo-proj/final/video.mp4"] = {
        "body": b"1234",
        "content_type": "video/mp4",
        "metadata": {},
        "last_modified": now,
    }
    fake.objects["viz/series/demo-series/final/video.mp4"] = {
        "body": b"56789",
        "content_type": "video/mp4",
        "metadata": {},
        "last_modified": now,
    }
    fake.objects["viz/bundles/demo-proj/abcdef123456.viz.zip"] = {
        "body": b"zip",
        "content_type": "application/zip",
        "metadata": {},
        "last_modified": now,
    }
    catalog = summarize_remote_catalog(storage)
    assert fake.list_calls == 1
    assert catalog["projects"][0]["project"] == "demo-proj"
    assert catalog["projects"][0]["total_bytes"] == 4
    assert catalog["series"][0]["series"] == "demo-series"
    assert catalog["bundles"][0]["filename"] == "abcdef123456.viz.zip"

    from unittest.mock import patch

    with patch(
        "vizworkspace.storage.sync.load_series", return_value={"series": {"id": "demo-series"}}
    ):
        shared = share_series(storage, "series/demo-series/series.toml", "final", expires_in=300)
        assert shared["series"] == "demo-series"
        assert "exp=300" in shared["url"]


def test_viewer_storage_http_api_and_security(tmp_path):
    storage, _fake = _make_storage()

    # Local project & series fixtures
    proj_dir = tmp_path / "outputs" / "projects" / "demo-proj" / "mid"
    proj_dir.mkdir(parents=True)
    proj_video = proj_dir / "video.mp4"
    proj_video.write_bytes(b"project-video-bytes")
    (proj_dir / "manifest.json").write_text(
        json.dumps({"project": "demo-proj", "profile": "mid", "sha256": digest(proj_video)})
    )

    series_dir = tmp_path / "outputs" / "series" / "demo-series" / "final"
    series_dir.mkdir(parents=True)
    series_video = series_dir / "video.mp4"
    series_video.write_bytes(b"series-video-bytes")
    (series_dir / "manifest.json").write_text(
        json.dumps({"series": "demo-series", "sha256": digest(series_video), "segments": [{}]})
    )

    server = create_server(0, root=tmp_path, storage_factory=lambda: storage)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        status_code, status = _json_get(f"{base}/api/storage/status")
        assert status_code == 200
        assert status["configured"] is True
        assert status["ok"] is True
        assert "secret-id-never-expose" not in json.dumps(status)
        assert "secret-key-never-expose" not in json.dumps(status)
        assert _fake.list_calls == 1

        # Cached status + remote reuse the single list call (0 extra Class C calls)
        _json_get(f"{base}/api/storage/remote")
        _json_get(f"{base}/api/storage/status")
        assert _fake.list_calls == 1

        # Explicit ?refresh=1 forces exactly one fresh list call
        _json_get(f"{base}/api/storage/status?refresh=1")
        assert _fake.list_calls == 2

        _, series_list = _json_get(f"{base}/api/series")
        assert series_list[0]["series"] == "demo-series"

        # CSRF checks: missing header and cross-origin rejected
        with pytest.raises(urllib.error.HTTPError) as exc:
            _json_post(
                f"{base}/api/storage/push",
                {"kind": "project", "id": "demo-proj", "profile": "mid"},
                headers={"Content-Type": "application/json"},
            )
        assert exc.value.code == 403

        with pytest.raises(urllib.error.HTTPError) as exc:
            _json_post(
                f"{base}/api/storage/push",
                {"kind": "project", "id": "demo-proj", "profile": "mid"},
                headers={
                    "Content-Type": "application/json",
                    "X-Viz-Request": "1",
                    "Origin": "https://evil.example",
                },
            )
        assert exc.value.code == 403

        # Invalid id rejected
        with pytest.raises(urllib.error.HTTPError) as exc:
            _json_post(
                f"{base}/api/storage/push",
                {"kind": "project", "id": "../bad", "profile": "mid"},
            )
        assert exc.value.code == 400

        # Push & pull project via async jobs
        code, push_job = _json_post(
            f"{base}/api/storage/push",
            {"kind": "project", "id": "demo-proj", "profile": "mid"},
        )
        assert code == 202
        finished_push = _wait_job(base, push_job["id"])
        assert finished_push["status"] == "done"
        assert finished_push["result"]["summary"]["uploaded"] == 2

        _, remote = _json_get(f"{base}/api/storage/remote")
        assert remote["projects"][0]["project"] == "demo-proj"

        # Share project
        code, shared = _json_post(
            f"{base}/api/storage/share",
            {"kind": "project", "id": "demo-proj", "profile": "mid", "expires_in": 3600},
        )
        assert code == 200
        assert "exp=3600" in shared["url"]

        # Remove local file and pull back
        proj_video.unlink()
        code, pull_job = _json_post(
            f"{base}/api/storage/pull",
            {"kind": "project", "id": "demo-proj", "profile": "mid"},
        )
        assert code == 202
        finished_pull = _wait_job(base, pull_job["id"])
        assert finished_pull["status"] == "done"
        assert proj_video.read_bytes() == b"project-video-bytes"

        # Push & share series
        code, s_push = _json_post(
            f"{base}/api/storage/push",
            {"kind": "series", "id": "demo-series", "profile": "final"},
        )
        assert code == 202
        assert _wait_job(base, s_push["id"])["status"] == "done"

        code, s_share = _json_post(
            f"{base}/api/storage/share",
            {"kind": "series", "id": "demo-series", "profile": "final", "expires_in": 120},
        )
        assert code == 200
        assert "exp=120" in s_share["url"]
        assert s_share["series"] == "demo-series"

        # Serve series media via HTTP Range
        req = urllib.request.Request(
            f"{base}/media/series/demo-series/final/video.mp4",
            headers={"Range": "bytes=0-5"},
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 206
            assert resp.read() == b"series"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_viewer_offline_fallback(tmp_path):
    def _missing():
        raise ValueError("Missing required storage environment variables")

    server = create_server(0, root=tmp_path, storage_factory=_missing)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urllib.request.urlopen(f"{base}/") as resp:
            assert resp.status == 200
        code, status = _json_get(f"{base}/api/storage/status")
        assert code == 200
        assert status["configured"] is False
        assert status["ok"] is False

        with pytest.raises(urllib.error.HTTPError) as exc:
            _json_get(f"{base}/api/storage/remote")
        assert exc.value.code == 503
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
