# Backblaze B2 Object Storage

Optional S3-compatible storage integration lets you back up rendered artifacts, share presigned links, and sync assembled series without bloating Git or local disk. All local workflows (`viz render`, `viz inspect`, `viz view`, `viz doctor`) continue to work completely offline without `boto3` or cloud credentials.

## Install optional dependency

```sh
uv sync --extra storage
```

## Configuration

Copy `.env.example` to `.env` (already ignored by Git) and fill in your Backblaze B2 Application Key values. Environment variables override values in `.env`.

| Variable | Description |
| --- | --- |
| `S3_ENDPOINT` | B2 S3-compatible endpoint, e.g. `https://s3.us-west-004.backblazeb2.com` |
| `S3_REGION` | Bucket region, e.g. `us-west-004` |
| `S3_BUCKET` | Target bucket name |
| `S3_ACCESS_KEY_ID` | Backblaze B2 `keyID` |
| `S3_SECRET_ACCESS_KEY` | Backblaze B2 `applicationKey` |
| `S3_PREFIX` | Optional key prefix prepended to all uploaded/listed keys |

### Recommended key permissions

Create a scoped Application Key restricted to a single bucket (and prefix if desired) with only:

- `listBuckets` (optional)
- `readFiles`
- `writeFiles`
- `deleteFiles` (only if you manage cleanup via CLI)

## Object key layout

```text
<prefix>/renders/<project-id>/<profile>/video.mp4
<prefix>/renders/<project-id>/<profile>/manifest.json
<prefix>/renders/<project-id>/<profile>/technical.json
<prefix>/renders/<project-id>/<profile>/layout.json
<prefix>/renders/<project-id>/<profile>/subtitles.srt
<prefix>/renders/<project-id>/<profile>/subtitles.vtt
<prefix>/renders/<project-id>/<profile>/thumbnail.png
<prefix>/renders/<project-id>/<profile>/contact-sheet-*.png
<prefix>/series/<series-id>/<profile>/video.mp4
<prefix>/series/<series-id>/<profile>/manifest.json
<prefix>/series/<series-id>/<profile>/chapters.txt
<prefix>/bundles/<project-id>/<source-hash[:12]>.viz.zip
```

Temporary directories (`cache/`, `logs/`, `.prev/`) and symlinks are never uploaded. Individual `frames/*.png` are only transferred when `--include-frames` is passed.

## Commands

```sh
# Check read-only connectivity (never prints secrets)
uv run viz storage check

# List remote objects under an optional relative prefix
uv run viz storage list --prefix renders/

# Upload a rendered project profile (SHA-256 idempotent)
uv run viz push projects/attention-dot-product --profile final

# Include a portable .viz.zip bundle and extracted frames
uv run viz push projects/attention-dot-product --profile final --include-bundle --include-frames

# Pull a remote profile back into outputs/projects/<id>/<profile>/
uv run viz pull projects/attention-dot-product --profile final

# Generate a presigned GET URL (default 86400s / 24h, max 7 days)
uv run viz share projects/attention-dot-product --profile final --expires 86400

# Push or pull an assembled series (auto-detected for series/* or *.toml)
uv run viz push series/unet-3d/series.toml --profile final
uv run viz pull series/unet-3d/series.toml --profile final

# Generate a presigned URL for an assembled series
uv run viz share series/unet-3d/series.toml --profile final --expires 86400
```

## Web viewer & local HTTP API

Launch the loopback-only reviewer and Backblaze B2 console:

```sh
uv run viz view
```

The UI merges local renders (`outputs/projects/`, `outputs/series/`) with remote Backblaze B2 objects so each profile shows **Synced**, **Local only**, or **Cloud only**. Remote status and catalog are populated in a single `list_objects_v2` call and cached in memory for 120 seconds (refreshed on demand via **Refresh** / `?refresh=1` or automatically invalidated after push/pull jobs) to minimize Backblaze B2 Class C transactions. It includes playback speed presets, A–B loop controls, contact sheet previews, metadata inspection, one-click push/pull jobs, presigned share link generation with clipboard copy, and live transfer job tracking.

All API routes are served on `127.0.0.1` only. `POST` requests require the `X-Viz-Request: 1` header and a local `Origin` (when sent) to prevent cross-site requests.

| Method & Route | Purpose |
| --- | --- |
| `GET /api/videos` | List local project profiles |
| `GET /api/series` | List local assembled series profiles |
| `GET /api/storage/status` | Check B2 configuration and read-only connectivity (never returns secrets) |
| `GET /api/storage/remote` | Summarize remote `renders/`, `series/`, and `bundles/` |
| `POST /api/storage/push` | Queue a background push job (`202 Accepted` with `job_id`) |
| `POST /api/storage/pull` | Queue a background pull job (`202 Accepted` with `job_id`) |
| `POST /api/storage/share` | Generate a presigned GET URL for a project or series artifact |
| `GET /api/jobs` / `GET /api/jobs/<id>` | Poll background transfer job status and summaries |

## Lifecycle rules (cost control)

In Backblaze B2 bucket settings, consider adding Lifecycle Rules to:

- Hide/delete `renders/*/(smoke|preview)/` objects after 30 days.
- Keep `renders/*/final/`, `series/*/final/`, and `bundles/` indefinitely.
- Auto-abort incomplete large file uploads after 1 day.
