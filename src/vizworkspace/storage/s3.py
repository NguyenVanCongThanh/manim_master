"""S3-compatible object storage client (Backblaze B2, R2, MinIO, S3)."""

from __future__ import annotations

import mimetypes
import os
import tempfile
from pathlib import Path
from typing import Any

from vizworkspace.core.manifest import digest

from .config import StorageConfig

_MISSING_ERROR_CODES = {"404", "NoSuchKey", "NotFound"}
_MAX_PRESIGN_SECONDS = 604800  # 7 days (S3v4 limit)


def _create_client(config: StorageConfig) -> Any:
    try:
        import boto3
        from botocore.config import Config
    except ImportError as exc:
        raise ImportError(
            "Storage commands require boto3. Install with: uv sync --extra storage"
        ) from exc

    client_kwargs = {
        "signature_version": "s3v4",
        "s3": {"addressing_style": "path"},
    }
    try:
        boto_config = Config(
            **client_kwargs,
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        )
    except TypeError:
        boto_config = Config(**client_kwargs)

    return boto3.client(
        "s3",
        endpoint_url=config.endpoint,
        region_name=config.region,
        aws_access_key_id=config.access_key_id,
        aws_secret_access_key=config.secret_access_key,
        config=boto_config,
    )


def _is_not_found(exc: Exception) -> bool:
    response = getattr(exc, "response", None)
    if not isinstance(response, dict):
        return False
    code = str(response.get("Error", {}).get("Code", ""))
    return code in _MISSING_ERROR_CODES


class S3Storage:
    """Thin idempotent wrapper over an S3-compatible client."""

    def __init__(self, config: StorageConfig, client: Any = None) -> None:
        self.config = config
        self._client = client if client is not None else _create_client(config)

    def key(self, *parts: str) -> str:
        """Join configured prefix and path segments into a normalized object key."""
        cleaned = [self.config.prefix] if self.config.prefix else []
        for part in parts:
            stripped = part.strip("/")
            if stripped:
                cleaned.append(stripped)
        return "/".join(cleaned)

    def check(self) -> dict[str, Any]:
        """Verify read-only bucket connectivity with a single Class C list call."""
        list_prefix = f"{self.config.prefix}/" if self.config.prefix else ""
        self._client.list_objects_v2(
            Bucket=self.config.bucket,
            Prefix=list_prefix,
            MaxKeys=1,
        )
        return {"ok": True, **self.config.public_summary()}

    def head_object(self, key: str) -> dict[str, Any] | None:
        """Return object metadata or None if the object does not exist."""
        try:
            return self._client.head_object(Bucket=self.config.bucket, Key=key)
        except Exception as exc:
            if _is_not_found(exc):
                return None
            raise

    def upload_file(
        self,
        local_path: Path,
        key: str,
        *,
        sha256: str | None = None,
        content_type: str | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """Upload a local file if its SHA-256 differs from remote metadata."""
        if not local_path.is_file() or local_path.is_symlink():
            raise ValueError(f"Expected a regular file to upload: {local_path}")
        local_sha = sha256 or digest(local_path)
        size = local_path.stat().st_size

        if not force:
            head = self.head_object(key)
            if head is not None:
                remote_sha = (head.get("Metadata") or {}).get("sha256")
                if remote_sha == local_sha:
                    return {
                        "key": key,
                        "action": "skipped",
                        "sha256": local_sha,
                        "size": size,
                    }

        resolved_type = (
            content_type or mimetypes.guess_type(local_path.name)[0] or "application/octet-stream"
        )
        self._client.upload_file(
            str(local_path),
            self.config.bucket,
            key,
            ExtraArgs={
                "ContentType": resolved_type,
                "Metadata": {"sha256": local_sha},
            },
        )
        return {
            "key": key,
            "action": "uploaded",
            "sha256": local_sha,
            "size": size,
        }

    def download_file(
        self,
        key: str,
        dest: Path,
        *,
        force: bool = False,
    ) -> dict[str, Any]:
        """Atomically download a remote object, skipping when SHA-256 matches."""
        if dest.exists() and dest.is_symlink():
            raise ValueError(f"Refusing to overwrite symlink: {dest}")
        head = self.head_object(key)
        if head is None:
            raise FileNotFoundError(f"Remote object not found: {key}")

        remote_sha = (head.get("Metadata") or {}).get("sha256")
        if not force and dest.is_file() and remote_sha and digest(dest) == remote_sha:
            return {
                "key": key,
                "action": "skipped",
                "sha256": remote_sha,
                "size": dest.stat().st_size,
            }

        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=dest.parent,
                prefix=".tmp-",
                delete=False,
            ) as tmp:
                tmp_path = Path(tmp.name)
            self._client.download_file(self.config.bucket, key, str(tmp_path))
            os.replace(tmp_path, dest)
            tmp_path = None
        finally:
            if tmp_path is not None and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

        return {
            "key": key,
            "action": "downloaded",
            "sha256": remote_sha or digest(dest),
            "size": dest.stat().st_size,
        }

    def list_keys(self, prefix: str = "") -> list[dict[str, Any]]:
        """List objects under a relative prefix (prepends configured S3_PREFIX)."""
        base = self.key(prefix)
        if prefix.endswith("/") and base:
            full_prefix = f"{base}/"
        elif not prefix and self.config.prefix:
            full_prefix = f"{self.config.prefix}/"
        else:
            full_prefix = base

        items: list[dict[str, Any]] = []
        token: str | None = None
        while True:
            kwargs: dict[str, Any] = {"Bucket": self.config.bucket, "Prefix": full_prefix}
            if token:
                kwargs["ContinuationToken"] = token
            resp = self._client.list_objects_v2(**kwargs)
            for obj in resp.get("Contents", []) or []:
                last_mod = obj.get("LastModified")
                items.append(
                    {
                        "key": obj["Key"],
                        "size": int(obj.get("Size", 0)),
                        "last_modified": (
                            last_mod.isoformat()
                            if hasattr(last_mod, "isoformat")
                            else str(last_mod)
                            if last_mod is not None
                            else None
                        ),
                    }
                )
            if not resp.get("IsTruncated"):
                break
            token = resp.get("NextContinuationToken")
            if not token:
                break
        return items

    def presign_get(self, key: str, expires_in: int = 3600) -> str:
        """Generate a time-limited presigned GET URL for an object key."""
        if not (1 <= expires_in <= _MAX_PRESIGN_SECONDS):
            raise ValueError(f"expires_in must be between 1 and {_MAX_PRESIGN_SECONDS} seconds")
        return self._client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.config.bucket, "Key": key},
            ExpiresIn=expires_in,
        )

    def delete_prefix(self, prefix: str) -> dict[str, Any]:
        """Delete all objects under a non-empty relative prefix."""
        cleaned = prefix.strip("/")
        if not cleaned:
            raise ValueError("Refusing to delete with an empty prefix")
        target_prefix = f"{cleaned}/" if prefix.endswith("/") else cleaned
        items = self.list_keys(target_prefix)
        deleted: list[str] = []
        for item in items:
            self._client.delete_object(Bucket=self.config.bucket, Key=item["key"])
            deleted.append(item["key"])
        return {"prefix": target_prefix, "deleted": len(deleted), "keys": deleted}
