"""Optional S3-compatible object storage integration (Backblaze B2, R2, S3)."""

from .config import StorageConfig, load_storage_config, parse_dotenv
from .s3 import S3Storage
from .sync import (
    pull_project,
    pull_project_outputs,
    pull_series,
    pull_series_by_id,
    push_project,
    push_project_outputs,
    push_series,
    push_series_by_id,
    share_project,
    share_project_by_id,
    share_series,
    share_series_by_id,
    summarize_remote_catalog,
)

__all__ = [
    "S3Storage",
    "StorageConfig",
    "load_storage_config",
    "parse_dotenv",
    "pull_project",
    "pull_project_outputs",
    "pull_series",
    "pull_series_by_id",
    "push_project",
    "push_project_outputs",
    "push_series",
    "push_series_by_id",
    "share_project",
    "share_project_by_id",
    "share_series",
    "share_series_by_id",
    "summarize_remote_catalog",
]
