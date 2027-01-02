# Source Trace Evidence (Git revision `59eee87`)

All factual claims shown in `scene.py` are traced from local repository source at commit `59eee87`. Representative example hashes (`8c2e`, `9d10`, `a4f9`, `c71b`) and project IDs (`demo`, `draft`, `archive`) are illustrative placeholders representing real SHA-256 digests and kebab-case project directories.

| Claim / Stage | File & Symbol | Lines | Evidence Type | Notes |
|---|---|---|---|---|
| CLI dispatch for `check`, `render`, `inspect`, `storage`, `push`, `pull`, `share`, `view` | `src/vizworkspace/cli.py` (`run`) | 36–183 | Static read | Default profile is `mid` (`1280×720 @ 60 fps`) for `render`, `inspect`, `push`, `pull`, `share` (lines 222–228) |
| TOML validation, schema/id/engine check, AST class check, duration/keyframe validation | `src/vizworkspace/core/project.py` (`load`) | 41–97 | Static read | Rejects non-16:9, missing scene class, symlinks, invalid QA timing |
| Static LaTeX validation during `viz check` | `src/vizworkspace/cli.py` (`run` → `check_project_latex`) | 122–143 | Static read | Calls `qa.latex.check_project_latex(p.path)` before render |
| Advisory POSIX file locking (`LOCK_SH` on `project.lock`, `LOCK_EX` on `<profile>.lock`) | `src/vizworkspace/core/locking.py` (`lock_output`, `writer`) | 8–46 | Static read | Fails immediately on contending writers via `LOCK_NB` |
| Staged render into `TemporaryDirectory`, `VIZ_LAYOUT`, `probe()`, `manifest()`, `.prev/` snapshot, backup/rename promotion | `src/vizworkspace/engines/manim/runner.py` (`render`) | 20–89 | Static read | Restores backup on rename `OSError`; deletes backup after promotion |
| Render-affecting source digest & output manifest | `src/vizworkspace/core/manifest.py` (`source_hash`, `manifest`) | 50–97 | Static read | Excludes `.pyc`, `.md`, unrelated CLI/QA tooling; records `sha256`, `source`, `revision`, `lock` |
| Media probe checks video stream, resolution, fps, duration range, optional full decode | `src/vizworkspace/qa/probe.py` (`probe`) | 9–52 | Static read | Raises `ValueError` on mismatch or duration outside storyboard range |
| Stale-review guard and QA metadata output | `src/vizworkspace/qa/report.py` (`inspect`) | 14–69 | Static read | Raises `"Stale review: video or source changed. Render again."` if either digest mismatches (lines 19–20) |
| Frame extraction and contact-sheet generation via PyAV | `src/vizworkspace/qa/frames.py` (`extract`, `list_sheets`) | 19–77 | Static read | Emits `contact-sheet.png` (or paginated `contact-sheet-01.png`, ... when >16 marks) and `thumbnail.png` |
| S3/B2 configuration from env overriding `.env` | `src/vizworkspace/storage/config.py` (`load_storage_config`) | 66–99 | Static read | Enforces `https://` except loopback test endpoints |
| SHA-256 deduplicated upload, atomic `.tmp-*` + `os.replace` download, S3v4 presigned GET URL | `src/vizworkspace/storage/s3.py` (`S3Storage`) | 62–246 | Static read | `upload_file` checks `head_object().Metadata.sha256` (lines 109–118); `download_file` uses temp file + `os.replace` (lines 163–175); `presign_get` caps expiry at 7 days (line 16, 224–232) |
| High-level project sync and remote catalog summary | `src/vizworkspace/storage/sync.py` (`push_project_outputs`, `pull_project_outputs`, `share_project_by_id`, `summarize_remote_catalog`) | 103–540 | Static read | Uploads deliverables under `renders/<id>/<profile>/`; default `share` expiry is `86400` s (`24h`) per `cli.py:238` |
| Loopback-only HTTP server, 120s TTL storage cache, Range streaming (`206`), CSRF guard (`X-Viz-Request: 1`), async `JobManager` (`202`) | `src/vizworkspace/qa/viewer.py` (`discover_videos`, `_StorageCache`, `make_handler`, `serve`) & `src/vizworkspace/qa/jobs.py` (`JobManager`) | 62–664, 21–113 | Static read | Binds `127.0.0.1` (line 650); Range requests return `206 Partial Content` (line 386); POST push/pull return `202 Accepted` (line 600, 628) |
| Merged Local + Cloud catalog with `Synced`, `Local only`, `Cloud only` badges | `src/vizworkspace/qa/viewer_assets/viewer.js` (`syncBadgeMeta`, `buildMergedCatalog`) | 131–160 | Static read | Joins `localVideos` and `remote.projects` by `kind:id:profile` |

## Simplifications & Unknowns
- The animation shows a single representative project (`demo`, `mid` profile) and omits `series` assembly, `viz bundle` (`.viz.zip`), and `narration.toml` muxing per approved storyboard scope.
- `runner.py` rename promotion is depicted conceptually; as noted in `projects/render-journey/research.md`, POSIX rename sequence (`out -> backup`, `stage -> out`) is not a claim of crash-proof atomic directory exchange.
- Live Backblaze B2 credentials are not exercised by this scene.
