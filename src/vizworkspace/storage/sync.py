"""High-level sync helpers for project renders, series outputs, and bundles."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vizworkspace.core.bundle import export_bundle
from vizworkspace.core.locking import lock_output
from vizworkspace.core.manifest import source_hash
from vizworkspace.core.paths import ROOT, confined
from vizworkspace.core.project import validate_id
from vizworkspace.media.assemble import load_series

from .s3 import S3Storage

_PROJECT_EXACT_FILES = (
    "video.mp4",
    "manifest.json",
    "technical.json",
    "layout.json",
    "subtitles.srt",
    "subtitles.vtt",
    "thumbnail.png",
)

_SERIES_EXACT_FILES = (
    "video.mp4",
    "manifest.json",
    "chapters.txt",
    "subtitles.srt",
    "subtitles.vtt",
)


def _is_regular_file(path: Path) -> bool:
    return path.is_file() and not path.is_symlink()


def _safe_relative_parts(rel: str) -> str:
    if not rel or "\\" in rel or rel.startswith("/"):
        raise ValueError(f"Unsafe remote relative path: {rel!r}")
    parts = Path(rel).parts
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"Unsafe remote relative path: {rel!r}")
    return "/".join(parts)


def _validate_share_filename(filename: str) -> str:
    if not filename or "/" in filename or "\\" in filename or filename in (".", ".."):
        raise ValueError(f"Invalid artifact filename: {filename!r}")
    return filename


def _strip_configured_prefix(storage: S3Storage, key: str) -> str:
    if storage.config.prefix:
        prefix = f"{storage.config.prefix}/"
        if key.startswith(prefix):
            return key[len(prefix) :]
    return key


def _collect_project_deliverables(
    profile_dir: Path, *, include_frames: bool = False
) -> list[tuple[str, Path]]:
    items: list[tuple[str, Path]] = []
    for name in _PROJECT_EXACT_FILES:
        candidate = profile_dir / name
        if _is_regular_file(candidate):
            items.append((name, confined(profile_dir, candidate)))
    for candidate in sorted(profile_dir.glob("contact-sheet*.png")):
        if _is_regular_file(candidate):
            items.append((candidate.name, confined(profile_dir, candidate)))
    if include_frames:
        frames_dir = profile_dir / "frames"
        if frames_dir.is_dir() and not frames_dir.is_symlink():
            for candidate in sorted(frames_dir.glob("*.png")):
                if _is_regular_file(candidate):
                    rel = f"frames/{candidate.name}"
                    items.append((rel, confined(profile_dir, candidate)))
    return items


def _collect_series_deliverables(profile_dir: Path) -> list[tuple[str, Path]]:
    items: list[tuple[str, Path]] = []
    for name in _SERIES_EXACT_FILES:
        candidate = profile_dir / name
        if _is_regular_file(candidate):
            items.append((name, confined(profile_dir, candidate)))
    return items


def _summarize_transfers(results: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"uploaded": 0, "downloaded": 0, "skipped": 0, "bytes": 0}
    for entry in results:
        action = entry.get("action")
        if action in counts:
            counts[action] += 1
        counts["bytes"] += int(entry.get("size", 0))
    return counts


def push_project_outputs(
    storage: S3Storage,
    project_id: str,
    output_dir: Path,
    profile: str = "mid",
    *,
    force: bool = False,
    include_frames: bool = False,
) -> dict[str, Any]:
    """Upload rendered deliverables for a project output directory."""
    validate_id(project_id)
    profile_dir = output_dir / profile
    video = profile_dir / "video.mp4"
    manifest_file = profile_dir / "manifest.json"
    if not _is_regular_file(video) or not _is_regular_file(manifest_file):
        raise ValueError(
            f"Project {project_id} is not rendered for profile '{profile}' "
            "(missing video.mp4 or manifest.json)"
        )

    deliverables = _collect_project_deliverables(profile_dir, include_frames=include_frames)
    results = []
    for rel, path in deliverables:
        key = storage.key("renders", project_id, profile, rel)
        results.append(storage.upload_file(path, key, force=force))

    return {
        "project": project_id,
        "profile": profile,
        "prefix": f"{storage.key('renders', project_id, profile)}/",
        "summary": _summarize_transfers(results),
        "bundle": None,
        "files": results,
    }


def push_project(
    storage: S3Storage,
    project,
    profile: str = "mid",
    *,
    force: bool = False,
    include_frames: bool = False,
    include_bundle: bool = False,
) -> dict[str, Any]:
    """Upload rendered deliverables (and optional .viz.zip bundle) for a project profile."""
    payload = push_project_outputs(
        storage,
        project.path.name,
        project.output,
        profile,
        force=force,
        include_frames=include_frames,
    )
    if include_bundle:
        manifest_file = project.output / profile / "manifest.json"
        manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
        src_hash = str(manifest_data.get("source") or source_hash(project))
        bundle_path = export_bundle(project, include_outputs=True)
        bundle_key = storage.key("bundles", project.path.name, f"{src_hash[:12]}.viz.zip")
        bundle_result = storage.upload_file(bundle_path, bundle_key, force=force)
        payload["bundle"] = bundle_result
        payload["files"].append(bundle_result)
        payload["summary"] = _summarize_transfers(payload["files"])
    return payload


def pull_project_outputs(
    storage: S3Storage,
    project_id: str,
    output_dir: Path,
    profile: str = "mid",
    *,
    force: bool = False,
    include_frames: bool = False,
) -> dict[str, Any]:
    """Download remote deliverables for a project profile into output_dir/<profile>."""
    validate_id(project_id)
    prefix_rel = f"renders/{project_id}/{profile}/"
    full_prefix = f"{storage.key('renders', project_id, profile)}/"
    remote_items = storage.list_keys(prefix_rel)
    if not remote_items:
        raise ValueError(
            f"No remote artifacts found for {project_id}/{profile} under {full_prefix}"
        )

    profile_dir = output_dir / profile
    if profile_dir.exists() and profile_dir.is_symlink():
        raise ValueError(f"Refusing to write into symlink directory: {profile_dir}")

    to_download: list[tuple[str, Path]] = []
    for item in remote_items:
        remote_key = item["key"]
        if not remote_key.startswith(full_prefix):
            continue
        raw_rel = remote_key[len(full_prefix) :]
        if not raw_rel or raw_rel.endswith("/"):
            continue
        rel = _safe_relative_parts(raw_rel)
        if rel.startswith("frames/") and not include_frames:
            continue
        dest = confined(profile_dir, profile_dir / rel)
        to_download.append((remote_key, dest))

    if not to_download:
        raise ValueError(
            f"No downloadable artifacts found for {project_id}/{profile} under {full_prefix}"
        )

    results = []
    with lock_output(output_dir, project_id, profile):
        profile_dir.mkdir(parents=True, exist_ok=True)
        for remote_key, dest in to_download:
            results.append(storage.download_file(remote_key, dest, force=force))

    return {
        "project": project_id,
        "profile": profile,
        "prefix": full_prefix,
        "destination": str(profile_dir),
        "summary": _summarize_transfers(results),
        "files": results,
    }


def pull_project(
    storage: S3Storage,
    project,
    profile: str = "mid",
    *,
    force: bool = False,
    include_frames: bool = False,
) -> dict[str, Any]:
    """Download remote deliverables for a project profile into outputs/projects/<id>/<profile>."""
    return pull_project_outputs(
        storage,
        project.path.name,
        project.output,
        profile,
        force=force,
        include_frames=include_frames,
    )


def share_project_by_id(
    storage: S3Storage,
    project_id: str,
    profile: str = "mid",
    *,
    filename: str = "video.mp4",
    expires_in: int = 86400,
) -> dict[str, Any]:
    """Generate a presigned GET URL for an uploaded project artifact by ID."""
    validate_id(project_id)
    safe_name = _validate_share_filename(filename)
    key = storage.key("renders", project_id, profile, safe_name)
    if storage.head_object(key) is None:
        raise ValueError(f"Remote artifact not found: {key}. Push it first with 'viz push'.")
    url = storage.presign_get(key, expires_in=expires_in)
    return {
        "project": project_id,
        "profile": profile,
        "key": key,
        "expires_in": expires_in,
        "url": url,
    }


def share_project(
    storage: S3Storage,
    project,
    profile: str = "mid",
    *,
    filename: str = "video.mp4",
    expires_in: int = 86400,
) -> dict[str, Any]:
    """Generate a presigned GET URL for an uploaded project artifact."""
    return share_project_by_id(
        storage,
        project.path.name,
        profile,
        filename=filename,
        expires_in=expires_in,
    )


def push_series_by_id(
    storage: S3Storage,
    series_id: str,
    profile: str = "final",
    *,
    force: bool = False,
    outputs_root: Path | None = None,
) -> dict[str, Any]:
    """Upload assembled deliverables for a series ID and profile."""
    validate_id(series_id)
    base_root = outputs_root if outputs_root is not None else ROOT
    profile_dir = base_root / "outputs" / "series" / series_id / profile
    video = profile_dir / "video.mp4"
    manifest_file = profile_dir / "manifest.json"
    if not _is_regular_file(video) or not _is_regular_file(manifest_file):
        raise ValueError(
            f"Series {series_id} is not assembled for profile '{profile}' "
            "(missing video.mp4 or manifest.json)"
        )

    deliverables = _collect_series_deliverables(profile_dir)
    results = []
    for rel, path in deliverables:
        key = storage.key("series", series_id, profile, rel)
        results.append(storage.upload_file(path, key, force=force))

    return {
        "series": series_id,
        "profile": profile,
        "prefix": f"{storage.key('series', series_id, profile)}/",
        "summary": _summarize_transfers(results),
        "files": results,
    }


def push_series(
    storage: S3Storage,
    series_path: str | Path,
    profile: str = "final",
    *,
    force: bool = False,
    outputs_root: Path | None = None,
) -> dict[str, Any]:
    """Upload assembled deliverables for a series profile."""
    cfg = load_series(series_path)
    return push_series_by_id(
        storage,
        cfg["series"]["id"],
        profile,
        force=force,
        outputs_root=outputs_root,
    )


def pull_series_by_id(
    storage: S3Storage,
    series_id: str,
    profile: str = "final",
    *,
    force: bool = False,
    outputs_root: Path | None = None,
) -> dict[str, Any]:
    """Download assembled deliverables for a series ID and profile."""
    validate_id(series_id)
    prefix_rel = f"series/{series_id}/{profile}/"
    full_prefix = f"{storage.key('series', series_id, profile)}/"
    remote_items = storage.list_keys(prefix_rel)
    if not remote_items:
        raise ValueError(
            f"No remote artifacts found for series {series_id}/{profile} under {full_prefix}"
        )

    base_root = outputs_root if outputs_root is not None else ROOT
    series_root = base_root / "outputs" / "series" / series_id
    profile_dir = series_root / profile
    if profile_dir.exists() and profile_dir.is_symlink():
        raise ValueError(f"Refusing to write into symlink directory: {profile_dir}")

    to_download: list[tuple[str, Path]] = []
    for item in remote_items:
        remote_key = item["key"]
        if not remote_key.startswith(full_prefix):
            continue
        raw_rel = remote_key[len(full_prefix) :]
        if not raw_rel or raw_rel.endswith("/"):
            continue
        rel = _safe_relative_parts(raw_rel)
        dest = confined(profile_dir, profile_dir / rel)
        to_download.append((remote_key, dest))

    if not to_download:
        raise ValueError(
            f"No downloadable artifacts found for series {series_id}/{profile} under {full_prefix}"
        )

    results = []
    with lock_output(series_root, series_id, profile):
        profile_dir.mkdir(parents=True, exist_ok=True)
        for remote_key, dest in to_download:
            results.append(storage.download_file(remote_key, dest, force=force))

    return {
        "series": series_id,
        "profile": profile,
        "prefix": full_prefix,
        "destination": str(profile_dir),
        "summary": _summarize_transfers(results),
        "files": results,
    }


def pull_series(
    storage: S3Storage,
    series_path: str | Path,
    profile: str = "final",
    *,
    force: bool = False,
    outputs_root: Path | None = None,
) -> dict[str, Any]:
    """Download assembled deliverables for a series profile."""
    cfg = load_series(series_path)
    return pull_series_by_id(
        storage,
        cfg["series"]["id"],
        profile,
        force=force,
        outputs_root=outputs_root,
    )


def share_series_by_id(
    storage: S3Storage,
    series_id: str,
    profile: str = "final",
    *,
    filename: str = "video.mp4",
    expires_in: int = 86400,
) -> dict[str, Any]:
    """Generate a presigned GET URL for an uploaded series artifact by ID."""
    validate_id(series_id)
    safe_name = _validate_share_filename(filename)
    key = storage.key("series", series_id, profile, safe_name)
    if storage.head_object(key) is None:
        raise ValueError(f"Remote artifact not found: {key}. Push it first with 'viz push'.")
    url = storage.presign_get(key, expires_in=expires_in)
    return {
        "series": series_id,
        "profile": profile,
        "key": key,
        "expires_in": expires_in,
        "url": url,
    }


def share_series(
    storage: S3Storage,
    series_path: str | Path,
    profile: str = "final",
    *,
    filename: str = "video.mp4",
    expires_in: int = 86400,
) -> dict[str, Any]:
    """Generate a presigned GET URL for an uploaded series artifact."""
    cfg = load_series(series_path)
    return share_series_by_id(
        storage,
        cfg["series"]["id"],
        profile,
        filename=filename,
        expires_in=expires_in,
    )


def summarize_remote_catalog(storage: S3Storage) -> dict[str, Any]:
    """Summarize remote renders, series, and bundles stored in the configured bucket."""
    projects_map: dict[tuple[str, str], dict[str, Any]] = {}
    series_map: dict[tuple[str, str], dict[str, Any]] = {}
    bundles: list[dict[str, Any]] = []

    def _accumulate(
        bucket: dict[tuple[str, str], dict[str, Any]],
        id_field: str,
        item_id: str,
        profile: str,
        rel_file: str,
        size: int,
        last_modified: str | None,
    ) -> None:
        group_key = (item_id, profile)
        entry = bucket.get(group_key)
        if entry is None:
            entry = {
                id_field: item_id,
                "profile": profile,
                "files": 0,
                "total_bytes": 0,
                "has_video": False,
                "last_modified": last_modified,
            }
            bucket[group_key] = entry
        entry["files"] += 1
        entry["total_bytes"] += size
        if rel_file == "video.mp4":
            entry["has_video"] = True
        if last_modified and (not entry["last_modified"] or last_modified > entry["last_modified"]):
            entry["last_modified"] = last_modified

    for item in storage.list_keys("renders/"):
        rel = _strip_configured_prefix(storage, item["key"])
        parts = rel.split("/", 3)
        if len(parts) == 4 and parts[0] == "renders" and parts[3]:
            _accumulate(
                projects_map,
                "project",
                parts[1],
                parts[2],
                parts[3],
                int(item.get("size", 0)),
                item.get("last_modified"),
            )

    for item in storage.list_keys("series/"):
        rel = _strip_configured_prefix(storage, item["key"])
        parts = rel.split("/", 3)
        if len(parts) == 4 and parts[0] == "series" and parts[3]:
            _accumulate(
                series_map,
                "series",
                parts[1],
                parts[2],
                parts[3],
                int(item.get("size", 0)),
                item.get("last_modified"),
            )

    for item in storage.list_keys("bundles/"):
        rel = _strip_configured_prefix(storage, item["key"])
        parts = rel.split("/", 2)
        if len(parts) == 3 and parts[0] == "bundles" and parts[2]:
            bundles.append(
                {
                    "project": parts[1],
                    "filename": parts[2],
                    "key": item["key"],
                    "size": int(item.get("size", 0)),
                    "last_modified": item.get("last_modified"),
                }
            )

    return {
        "projects": [projects_map[k] for k in sorted(projects_map)],
        "series": [series_map[k] for k in sorted(series_map)],
        "bundles": sorted(bundles, key=lambda b: (b["project"], b["filename"])),
    }
