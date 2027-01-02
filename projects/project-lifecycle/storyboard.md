# project-lifecycle

## Overview
- **Audience**: Developers and contributors using `manim_master` who know Python and CLI tools, wanting an accurate mental model of how a project moves from source code to cloud-synced visual review.
- **Core question / prediction**: Follow one project artifact and its SHA-256 fingerprint across 4 gates (`Source` → `Render & QA` → `Backblaze B2` → `viz view`). Which gate rejects a stale inspection, and which gate skips redundant cloud transfers?
- **Primary evidence**: Source trace at Git revision `59eee87` (`cli.py`, `core/project.py`, `core/locking.py`, `core/manifest.py`, `engines/manim/runner.py`, `qa/probe.py`, `qa/report.py`, `qa/frames.py`, `storage/config.py`, `storage/s3.py`, `storage/sync.py`, `qa/viewer.py`, `qa/jobs.py`, `qa/viewer_assets/viewer.js`).
- **Renderer & profile**: Manim CE 0.22.1 (`MovingCameraScene`, Cairo), default `mid` profile (`1280×720 @ 60 fps`), `CLASSIC_3B1B` theme (`#000000` canvas, `Latin Modern Roman` / `Latin Modern Mono`), procedural SFX (`ambient_bed` + event cues).
- **Target duration**: ~46 s (`qa.duration = [38, 54]`), legible at both `1280 px` and `360 px` preview widths.

## Visual Architecture & Continuity
- **Persistent global anchor**: A 4-station horizontal pipeline spine (`x = -5.1, -1.7, +1.7, +5.1`, `y = 1.65`) stays anchored across every camera zoom and restore:
  1. **Source** (`projects/demo/`) — `T.cyan`
  2. **Render & QA** (`outputs/demo/mid/`) — `T.amber` (staging) → `T.green` (verified)
  3. **Backblaze B2** (`s3://bucket/renders/`) — `T.purple`
  4. **`viz view`** (`127.0.0.1:8765`) — `T.cyan` / `T.green`
- **Focal object**: One project packet carrying two cryptographic tags — `source: 8c2e` (render-affecting source digest) and `sha256: a4f9` (rendered MP4 digest) — so the viewer tracks identity and integrity across every handoff.
- **Extreme poses**:
  - *Opening & closing pose*: Full 4-station spine visible (`frame width = 14.2`).
  - *Densest intermediate pose*: Act 4 (`viz view` UI viewport at `t ≈ 35 s`) where Local (`GET /api/videos`) and Remote (`GET /api/storage/remote`, 120s TTL) merge into 3 sync states (`Synced`, `Local only`, `Cloud only`) alongside a Range-streamed mini player.
- **Hardest transition**: Act 3 → Act 4 (`t = 29–31 s`) — transitioning from B2 object-level SHA-256 deduplication into the `viz view` loopback server where both local outputs and B2 remote catalog converge into one merged list, then triggering an async `POST /api/storage/pull` back to local disk.

## Beat Sheet

| Time | Initial state | Trigger | Affected objects | Route and camera | Visible intermediate | Result | Viewer takeaway |
|---|---|---|---|---|---|---|---|
| **0–5 s** (`intro`) | Empty `#000000` canvas; title appears | Establish the end-to-end question | 4 pipeline stations, connecting rails, `project.toml` + `scene.py` tokens at Station 1 | Fixed overview (`width = 14.2`) | Stations light left-to-right; `source: 8c2e` tag attaches to Station 1 | Full 4-stage map established; focal source packet ready | One source digest anchors the whole pipeline |
| **5–12 s** (`render_stage`) | Source packet at Station 1; Station 2 empty | `viz check` → `viz render` (`runner.py:render`) | Source copy, `mid.lock` badge, dashed amber `tmp/` staging box, `video.mp4` + `manifest.json` | Smooth zoom into Stations 1–2 (`width ≈ 9.4`) | `load()` + LaTeX check green tick → `mid.lock` locks Station 2 → Manim renders into `tmp/stage/` (`1280×720@60`) → `probe()` checks resolution/fps/duration → `manifest.json` seals `source: 8c2e` + `sha256: a4f9` | Staging swaps into `outputs/demo/mid/` (prior metadata saved to `.prev/`) | Unverified renders never touch the published profile folder |
| **12–19 s** (`qa_inspect`) | Promoted `video.mp4` + `manifest.json` at Station 2 | `viz inspect` (`qa/report.py:inspect`) | Hash comparator, stale-gate indicator, `contact-sheet.png` + `technical.json` | Hold zoomed on Station 2 (`width ≈ 9.2`) | Re-hashes video & source: brief red branch shows `9d10 != 8c2e` → `"Stale review: blocked"`; matching `8c2e == 8c2e` opens green gate → PyAV extracts keyframes into 2×2 `contact-sheet.png` + `technical.json` | Station 2 holds verified QA bundle (`Local only` badge) | Inspection refuses stale builds and ties QA evidence to exact hashes |
| **19–30 s** (`b2_sync`) | Verified bundle at Station 2; empty B2 bucket at Station 3 | `viz push` (`sync.py` → `s3.py`), then repeat push & `viz share` | 4 deliverable tokens (`video.mp4`, `manifest.json`, `technical.json`, `contact-sheet.png`), `Metadata.sha256`, presigned URL pill | Smooth pan onto Stations 2–3 (`width ≈ 9.6`) | Pass 1: `head_object() -> 404` → all 4 files stream across purple arcs to `renders/demo/mid/` with `Metadata.sha256`. Pass 2 (idempotency): `video.mp4` matches `a4f9 == a4f9` → **skipped (0 B)**; changed `technical.json` uploads alone. `viz share` emits S3v4 presigned GET URL (`24h`) | B2 mirrors deliverables with zero redundant uploads | `Metadata.sha256` makes B2 sync idempotent and shareable via presigned URLs |
| **30–41 s** (`viewer_merge`) | Outputs on Local (Station 2) and B2 (Station 3); Station 4 activates | `viz view` (`qa/viewer.py:serve` on `127.0.0.1:8765`) | Two API feed arcs, literal browser viewport frame, 3 catalog rows, mini video player, `JobManager` pull arc | Glide to Stations 2–4 (`width ≈ 10.4`), centered on Station 4 | `GET /api/videos` (local) + `GET /api/storage/remote` (120s TTL cache) merge via `buildMergedCatalog()` into `Synced`, `Local only`, `Cloud only`. Player streams `/media/.../video.mp4` (`206 Partial Content` Range). Clicking **Pull** on `Cloud only` sends `POST /api/storage/pull` (`X-Viz-Request: 1`) → `JobManager` (`202`) → atomic `.tmp -> os.replace` back to local disk | `Cloud only` row flips to `Synced`; local playback & cloud sync live in one console | `viz view` merges local and cloud catalogs safely over loopback HTTP |
| **41–46 s** (`summary`) | Viewer active at Station 4 | Restore global context | Full 4-station spine + unbroken `sha256: a4f9` pulse + closing takeaway | `Restore` camera to full overview (`width = 14.2`) | Soft pulse travels from `Source` → `Render & QA` → `Backblaze B2` → `viz view` | All 4 stations aligned with closing summary caption; 1.8 s reading hold | One SHA-256 chain links code, QA, B2 storage, and local review |

## Proposed `project.toml` QA Sampling
- `qa.duration = [38, 54]`
- `qa.keyframes = [3.5, 9.5, 16.5, 24.5, 28.5, 35.5, 39.5, 44.5]`
- `[motion]` windows:
  - `Render staging and atomic promotion = [5.5, 11.5]`
  - `QA stale-hash guard and contact sheet = [12.5, 18.5]`
  - `B2 SHA-256 deduplicated push and share = [20.0, 29.5]`
  - `viz view catalog merge and async pull = [31.0, 40.5]`
