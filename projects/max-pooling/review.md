# Review log — max-pooling

## Hashes
- **Source digest:** `051ed317d4bf` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `13.20 s`, `198` frames):** `2cfbf6c28a0745e06269453dde842ed903513f8ec2c8eba8ba2a0c347b5ac1ea`
- **Final (`1920×1080 @ 60 fps`, `12.85 s`, `771` frames):** `61fee870dc7fa80a61b0cc0dfbe6f4b2adeae73d2c80c6532f579b075293bf6a`
- *Previous final saved before handoff fix:* `outputs/cv-review/pool-before/` (`28337e9921f95b4a12e02cb8014e7287e839673ebc8a14e3bb52c973f65f99b9`).

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final2-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed on `final/contact-sheet.png` after comparing directly against `outputs/cv-review/pool-before/contact-sheet.png`. Previously, moving maxima collided with adjacent digits inside the grid (`99` at `3.00 s`, `86` at `6.42 s`, `83` at `9.00 s`). After the fix, each circled winner stays highlighted in place and its copied value appears cleanly in the open gutter between the input and output grids before seating into `7, 9, 6, 8`.
- **Content:** Re-verified after the final edit via `uv run pytest tests/regression/ tests/unit/test_cv_and_spatial.py -v` (`19 passed`).
- **Continuous human playback:** Unverified — open `outputs/projects/max-pooling/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Revisions applied after first final review
1. Replaced moving maximum travel across neighboring cells with a stationary winner highlight and a repeated value in the clear gutter between grids (see `outputs/cv-review/pool-before/` vs current `final/contact-sheet.png`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.527` across `771` frames (`1.0–1.78 s`, closing hold `10.65–12.83 s`). Informational only.
