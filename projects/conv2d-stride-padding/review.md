# Review log — conv2d-stride-padding

## Hashes
- **Source digest:** `725ae08ce0ad` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `12.93 s`, `194` frames):** `527368d5a8552bb4b280995dd0f6d669677b6b6f07d4fdc9b461a083cafdd771`
- **Final (`1920×1080 @ 60 fps`, `12.58 s`, `755` frames):** `934d9b111c22700210045fbce9b2cf2589b54b43c52ac753135691286a065bd4`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final (restarted cleanly after an interrupted parallel job); `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final2-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed on `final/contact-sheet.png`. Dashed zero-padding cells are visually distinct from interior pixels, stride-2 `3×3` windows align cleanly, and all four sums (`12`, `16`, `24`, `28`) render clearly in both the calculation lane and the `2×2` output grid with no overlap.
- **Content:** Verified by `tests/regression/test_lessons.py::test_local_operators` (`[[12, 16], [24, 28]]`) and `tests/unit/test_cv_and_spatial.py`.
- **Continuous human playback:** Unverified — open `outputs/projects/conv2d-stride-padding/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.469` across `755` frames (closing hold `10.4–12.57 s`). Informational only.
