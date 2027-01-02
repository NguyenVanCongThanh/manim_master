# Visual QA Review — `project-lifecycle` (`mid`)

## Artifact Identity
- **Video**: `outputs/projects/project-lifecycle/mid/video.mp4`
- **Profile**: `mid` (`1280×720 @ 60 fps`, H.264 / `yuv420p`)
- **Duration**: `45.75 s` (within `qa.duration = [38, 54]`)
- **Video SHA-256**: `e8d0b50af661b92ba31c730107b58bf0be6717d83f56a06af768bf3fd929c846`
- **Source hash**: `c5b625e547dac5d2015995d56691f7129c84c5f7fd05bebcf`
- **Git revision**: `59eee87db392456160504ac6a454dbef1804faca`
- **Manim CE**: `0.22.1`
- **Audio**: AAC LC, `48000 Hz`, stereo, `45.632 s`, `mean_volume: -30.3 dB`, `max_volume: -12.9 dB` (procedural `ambient_bed` + event `cue`s verified via `ffmpeg -af volumedetect`)

## Automated Checks
- `uv run ruff check projects/project-lifecycle`: passed (`All checks passed!`)
- `uv run viz check projects/project-lifecycle --json`: passed (`valid: true`, `latex_valid: true`, zero LaTeX issues)
- `uv run viz inspect projects/project-lifecycle --json --motion-stats`: `technical: "Passed"`, `2745` decoded frames, `near_still_fraction: 0.464` (reading pauses after each gate consequence)
- Layout checkpoints (`layout.json`): **6 / 6 poses with `issues: []`** and zero `_viz_shrunk` text warnings:
  - `overview_start` (`3.50 s`): `[]`
  - `render_promoted` (`11.25 s`): `[]`
  - `qa_verified` (`17.95 s`): `[]`
  - `b2_synced` (`28.25 s`): `[]`
  - `viewer_merged` (`38.40 s`): `[]`
  - `overview_end` (`43.30 s`): `[]`

## Visual Inspection (`contact-sheet-01.png`, `contact-sheet-02.png`)
- **First pass fixes applied**:
  1. Initial render failed `probe()` at `37.45 s` (below `[38, 54] s`) — paced reading pauses and transitions up to `45.75 s`.
  2. In `render_promoted`, opaque `solid_box` covered inner chips and `.prev/` overlapped `source` — fixed `z_index=-2` with `fill_opacity=0.22`, moved `.prev/` cleanly right of `outputs/demo/mid/`, and centered the promotion caption.
  3. `_cmd_bar` separator `·` lacked horizontal spacing — updated `.arrange(RIGHT, buff=0.22)` with standalone `·`.
  4. Edge-clipped ghost stations peeked into zoomed camera views (Acts 2 & 4) — faded off-focus edge stations to `0.0`.
  5. Safe-frame warnings on `cmd`, `share_pill`, and `browser` — widened zoomed cameras and adjusted vertical anchors; all 6 checkpoints now report `[]`.
  6. Wrapped `.tmp → os.replace` in a dark-backed `_badge` at `z_index=3` so the pull arc never slashes through text, and trimmed `ambient_bed` from `47.0 s` to `45.6 s`.
- **Second pass inspection**:
  - Typography (`Latin Modern Roman` / `Latin Modern Mono`), contrast, spacing, and semantic colors (`cyan`/`amber`/`green`/`purple`/`red`/`yellow`) read cleanly across all 6 acts in both contact sheets.
  - `outputs/demo/mid/`, stale-hash guard (`9d10` vs `8c2e`), 2×2 `contact-sheet.png`, B2 idempotent `skipped (0 B)` + `technical.json (c71b)` re-push, `viz share`, and the `viz view` merged catalog + `206 Range` player + `POST /pull (202)` flip are clear and unobstructed.
  - Minor cosmetic note: at `22.87 s` (mid-flight during B2 Pass 1), chips briefly glide across the horizontal Bezier arc strokes before settling cleanly at `24.50 s`.

## Unverified Checks
- Interactive real-time playback in a browser via `uv run viz view` (at 1× speed and A/B slow loops) and subjective audio listening were not performed in this automated CLI environment; static inspection used contact sheets (`contact-sheet-01.png`, `contact-sheet-02.png`) and `ffmpeg -af volumedetect`.

## Reproduction Commands
```sh
uv run viz check projects/project-lifecycle --json
rm -rf outputs/projects/project-lifecycle/cache
uv run viz render projects/project-lifecycle
uv run viz inspect projects/project-lifecycle --json --motion-stats
uv run viz view
```
