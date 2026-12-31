# Review log — optical-flow

## Hashes
- **Source digest:** `d92fc57222b2` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `11.47 s`, `172` frames):** `eac18772e1670ed339ec24e960d32bf80696381aaba89342d937d970712bef44`
- **Final (`1920×1080 @ 60 fps`, `11.50 s`, `690` frames):** `895089bd2ec9c01ce4865559efd6ae4fbc86f5562a43cc2ef15f8b40b9af186b`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed on `final/contact-sheet.png`. Dashed source box, shifted solid box, all four amber displacement arrows, and `Δx = +3  Δy = +2` readout are crisp with clear separation.
- **Content:** Verified by `tests/regression/test_lessons.py::test_geometry_and_regions` (`FLOW == [[3, 2]] * 4`).
- **Continuous human playback:** Unverified — open `outputs/projects/optical-flow/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.673` across `690` frames (`0.77–1.85 s`, closing hold `8.05–11.48 s`). Informational only.
