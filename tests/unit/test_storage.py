"""Unit tests for Backblaze B2 / S3-compatible storage integration."""

from __future__ import annotations

import json
from argparse import Namespace
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from vizworkspace.cli import run
from vizworkspace.core.manifest import digest
from vizworkspace.storage import (
    S3Storage,
    StorageConfig,
    load_storage_config,
    parse_dotenv,
    pull_project,
    pull_series,
    push_project,
    push_series,
    share_project,
)


class _FakeClientError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


class _FakeS3Client:
    """Minimal in-memory S3 client for unit tests (zero network calls)."""

    def __init__(self) -> None:
        self.objects: dict[str, dict] = {}
        self.upload_calls = 0
        self.download_calls = 0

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
        self.upload_calls += 1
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
        self.download_calls += 1
        Path(Filename).write_bytes(self.objects[Key]["body"])

    def list_objects_v2(
        self,
        Bucket: str,
        Prefix: str = "",
        MaxKeys: int = 1000,
        ContinuationToken: str | None = None,
    ) -> dict:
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

    def delete_object(self, Bucket: str, Key: str) -> dict:
        self.objects.pop(Key, None)
        return {"Deleted": True}


def _make_storage(prefix: str = "") -> tuple[S3Storage, _FakeS3Client]:
    cfg = StorageConfig(
        endpoint="https://s3.us-west-004.backblazeb2.com",
        region="us-west-004",
        bucket="test-bucket",
        access_key_id="secret-key-id",
        secret_access_key="super-secret-value",
        prefix=prefix,
    )
    fake = _FakeS3Client()
    return S3Storage(cfg, client=fake), fake


def test_parse_dotenv_and_load_config(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# comment\n\n"
        "S3_ENDPOINT='https://s3.us-west-004.backblazeb2.com/'\n"
        'S3_REGION="us-west-004"\n'
        "S3_BUCKET=my-bucket\n"
        "S3_ACCESS_KEY_ID=file-key\n"
        "S3_SECRET_ACCESS_KEY=file-secret\n"
        "S3_PREFIX=/manim/\n"
    )
    parsed = parse_dotenv(env_file)
    assert parsed["S3_BUCKET"] == "my-bucket"
    assert parsed["S3_ENDPOINT"] == "https://s3.us-west-004.backblazeb2.com/"

    cfg = load_storage_config(
        env={"S3_BUCKET": "env-bucket"},
        dotenv_path=env_file,
    )
    assert cfg.bucket == "env-bucket"
    assert cfg.endpoint == "https://s3.us-west-004.backblazeb2.com"
    assert cfg.prefix == "manim"
    assert cfg.access_key_id == "file-key"
    assert cfg.public_summary() == {
        "endpoint": "https://s3.us-west-004.backblazeb2.com",
        "region": "us-west-004",
        "bucket": "env-bucket",
        "prefix": "manim",
    }

    with pytest.raises(ValueError, match="Missing required storage environment variables"):
        load_storage_config(env={}, dotenv_path=tmp_path / "missing.env")

    with pytest.raises(ValueError, match="https://"):
        load_storage_config(
            env={
                "S3_ENDPOINT": "http://insecure.example.com",
                "S3_REGION": "us-west-004",
                "S3_BUCKET": "b",
                "S3_ACCESS_KEY_ID": "k",
                "S3_SECRET_ACCESS_KEY": "s",
            },
            dotenv_path=None,
        )


def test_storage_check_upload_download_list_and_presign(tmp_path):
    storage, fake = _make_storage(prefix="viz")
    check = storage.check()
    assert check["ok"] is True
    assert "access_key_id" not in check
    assert "secret_access_key" not in check

    src = tmp_path / "sample.mp4"
    src.write_bytes(b"video-bytes-123")
    key = storage.key("renders", "demo", "mid", "video.mp4")
    assert key == "viz/renders/demo/mid/video.mp4"

    first = storage.upload_file(src, key)
    assert first["action"] == "uploaded"
    assert fake.upload_calls == 1

    second = storage.upload_file(src, key)
    assert second["action"] == "skipped"
    assert fake.upload_calls == 1

    forced = storage.upload_file(src, key, force=True)
    assert forced["action"] == "uploaded"
    assert fake.upload_calls == 2

    listed = storage.list_keys("renders/demo/mid/")
    assert [item["key"] for item in listed] == [key]

    dest = tmp_path / "downloaded" / "video.mp4"
    dl1 = storage.download_file(key, dest)
    assert dl1["action"] == "downloaded"
    assert dest.read_bytes() == b"video-bytes-123"
    assert fake.download_calls == 1

    dl2 = storage.download_file(key, dest)
    assert dl2["action"] == "skipped"
    assert fake.download_calls == 1

    dl3 = storage.download_file(key, dest, force=True)
    assert dl3["action"] == "downloaded"
    assert fake.download_calls == 2

    url = storage.presign_get(key, expires_in=3600)
    assert key in url
    with pytest.raises(ValueError, match="expires_in"):
        storage.presign_get(key, expires_in=0)
    with pytest.raises(ValueError, match="expires_in"):
        storage.presign_get(key, expires_in=999999)

    with pytest.raises(ValueError, match="empty prefix"):
        storage.delete_prefix("")
    deleted = storage.delete_prefix("renders/demo/mid/")
    assert deleted["deleted"] == 1
    assert deleted["keys"] == [key]
    assert storage.list_keys("renders/demo/mid/") == []


def test_push_pull_share_project(demo):
    storage, fake = _make_storage()
    profile_dir = demo.output / "mid"
    profile_dir.mkdir(parents=True)
    video = profile_dir / "video.mp4"
    video.write_bytes(b"mp4-content")
    manifest = {
        "project": demo.path.name,
        "profile": "mid",
        "source": "abcdef1234567890",
        "sha256": digest(video),
    }
    (profile_dir / "manifest.json").write_text(json.dumps(manifest))
    (profile_dir / "contact-sheet-01.png").write_bytes(b"sheet")
    (profile_dir / "frames").mkdir()
    (profile_dir / "frames" / "001.png").write_bytes(b"frame")
    (demo.output / "cache").mkdir()
    (demo.output / "cache" / "partial.mp4").write_bytes(b"ignore-me")

    res = push_project(storage, demo, "mid")
    assert res["summary"]["uploaded"] == 3
    keys = {item["key"] for item in res["files"]}
    assert keys == {
        f"renders/{demo.path.name}/mid/video.mp4",
        f"renders/{demo.path.name}/mid/manifest.json",
        f"renders/{demo.path.name}/mid/contact-sheet-01.png",
    }

    res_with_extras = push_project(storage, demo, "mid", include_frames=True, include_bundle=True)
    assert res_with_extras["bundle"] is not None
    assert res_with_extras["bundle"]["key"] == f"bundles/{demo.path.name}/abcdef123456.viz.zip"
    assert f"renders/{demo.path.name}/mid/frames/001.png" in {
        item["key"] for item in res_with_extras["files"]
    }

    shared = share_project(storage, demo, "mid", filename="video.mp4", expires_in=600)
    assert shared["key"] == f"renders/{demo.path.name}/mid/video.mp4"
    assert "exp=600" in shared["url"]

    with pytest.raises(ValueError, match="Invalid artifact filename"):
        share_project(storage, demo, "mid", filename="../video.mp4")

    with pytest.raises(ValueError, match="Remote artifact not found"):
        share_project(storage, demo, "mid", filename="missing.mp4")

    # Remove local video and pull back without frames
    video.unlink()
    pulled = pull_project(storage, demo, "mid", include_frames=False)
    assert video.read_bytes() == b"mp4-content"
    assert pulled["summary"]["downloaded"] == 1
    assert pulled["summary"]["skipped"] == 2

    # Path traversal key must be rejected
    bad_key = f"renders/{demo.path.name}/mid/../escape.txt"
    fake.objects[bad_key] = {
        "body": b"bad",
        "content_type": "text/plain",
        "metadata": {},
        "last_modified": datetime.now(UTC),
    }
    with pytest.raises(ValueError, match="Unsafe remote relative path"):
        pull_project(storage, demo, "mid")

    with pytest.raises(ValueError, match="No remote artifacts found"):
        pull_project(storage, demo, "final")


def test_push_pull_series(tmp_path, monkeypatch):
    storage, _fake = _make_storage()
    series_id = "demo-series"
    series_file = tmp_path / "series.toml"
    series_file.write_text(
        f'[series]\nid = "{series_id}"\n\n[[segments]]\nproject = "projects/demo"\n'
    )
    series_dir = tmp_path / "outputs" / "series" / series_id / "final"
    series_dir.mkdir(parents=True)
    video = series_dir / "video.mp4"
    video.write_bytes(b"series-mp4")
    (series_dir / "manifest.json").write_text(json.dumps({"series": series_id}))
    (series_dir / "chapters.txt").write_text("00:00 Intro\n")

    with (
        patch("vizworkspace.storage.sync.ROOT", tmp_path),
        patch("vizworkspace.storage.sync.load_series", return_value={"series": {"id": series_id}}),
    ):
        pushed = push_series(storage, series_file, "final")
        assert pushed["summary"]["uploaded"] == 3
        video.unlink()
        pulled = pull_series(storage, series_file, "final")
        assert pulled["summary"]["downloaded"] == 1
        assert video.read_bytes() == b"series-mp4"


def test_cli_storage_dispatch(demo):
    storage, _fake = _make_storage()
    profile_dir = demo.output / "mid"
    profile_dir.mkdir(parents=True)
    video = profile_dir / "video.mp4"
    video.write_bytes(b"cli-mp4")
    (profile_dir / "manifest.json").write_text(json.dumps({"source": "1234567890ab"}))

    with (
        patch("vizworkspace.storage.load_storage_config", return_value=storage.config),
        patch("vizworkspace.storage.S3Storage", return_value=storage),
    ):
        chk = run(Namespace(command="storage", action="check", prefix=""))
        assert chk["ok"] is True

        pushed = run(
            Namespace(
                command="push",
                name=str(demo.path),
                profile="mid",
                force=False,
                include_frames=False,
                include_bundle=False,
                series=False,
            )
        )
        assert pushed["summary"]["uploaded"] == 2

        listed = run(Namespace(command="storage", action="list", prefix="renders/"))
        assert len(listed["objects"]) == 2

        shared = run(
            Namespace(
                command="share",
                name=str(demo.path),
                profile="mid",
                file="video.mp4",
                expires=120,
                series=False,
            )
        )
        assert "exp=120" in shared["url"]

        video.unlink()
        pulled = run(
            Namespace(
                command="pull",
                name=str(demo.path),
                profile="mid",
                force=False,
                include_frames=False,
                series=False,
            )
        )
        assert pulled["summary"]["downloaded"] == 1
        assert video.read_bytes() == b"cli-mp4"
