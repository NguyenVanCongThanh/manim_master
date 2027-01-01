"""Configuration loading for S3-compatible object storage (e.g. Backblaze B2)."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from vizworkspace.core.paths import ROOT

_REQUIRED_KEYS = (
    "S3_ENDPOINT",
    "S3_REGION",
    "S3_BUCKET",
    "S3_ACCESS_KEY_ID",
    "S3_SECRET_ACCESS_KEY",
)


@dataclass(frozen=True)
class StorageConfig:
    endpoint: str
    region: str
    bucket: str
    access_key_id: str
    secret_access_key: str
    prefix: str = ""

    def public_summary(self) -> dict[str, str]:
        """Return non-secret connection details safe for CLI output and logs."""
        return {
            "endpoint": self.endpoint,
            "region": self.region,
            "bucket": self.bucket,
            "prefix": self.prefix,
        }


def parse_dotenv(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file without shell evaluation."""
    if not path.is_file():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        values[key] = val
    return values


def _validate_endpoint(endpoint: str) -> str:
    cleaned = endpoint.strip().rstrip("/")
    allowed_http = cleaned.startswith(("http://127.0.0.1", "http://localhost"))
    if not cleaned.startswith("https://") and not allowed_http:
        raise ValueError(
            "S3_ENDPOINT must use https:// (or http://localhost / http://127.0.0.1 for local tests)"
        )
    return cleaned


def load_storage_config(
    env: Mapping[str, str] | None = None,
    dotenv_path: Path | None = ROOT / ".env",
) -> StorageConfig:
    """Load storage configuration from environment variables overriding .env."""
    merged: dict[str, str] = {}
    if dotenv_path is not None:
        merged.update(parse_dotenv(dotenv_path))
    source_env = os.environ if env is None else env
    for key in (*_REQUIRED_KEYS, "S3_PREFIX"):
        if key in source_env and source_env[key] is not None:
            merged[key] = source_env[key]

    missing = [key for key in _REQUIRED_KEYS if not merged.get(key, "").strip()]
    if missing:
        raise ValueError(
            f"Missing required storage environment variables: {', '.join(missing)}. "
            "Set them in the environment or copy .env.example to .env."
        )

    endpoint = _validate_endpoint(merged["S3_ENDPOINT"])
    prefix = merged.get("S3_PREFIX", "").strip().strip("/")
    return StorageConfig(
        endpoint=endpoint,
        region=merged["S3_REGION"].strip(),
        bucket=merged["S3_BUCKET"].strip(),
        access_key_id=merged["S3_ACCESS_KEY_ID"].strip(),
        secret_access_key=merged["S3_SECRET_ACCESS_KEY"].strip(),
        prefix=prefix,
    )
