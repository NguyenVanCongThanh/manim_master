# Review log — semantic-segmentation

## Hashes
- **Source digest:** `4fc18d2701c6` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `11.47 s`, `172` frames):** `0c119750f1f0e530c557db8b5b6086bc39c3bb114fe5c910848d848682bcd55f`
- **Final (`1920×1080 @ 60 fps`, `11.48 s`, `689` frames):** `2a6deedae75d4a8d257ea523a6c48bc43d93ea51ff5c0c105c6b8f5a72a52f57`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed on `final/contact-sheet.png`. Input image and per-pixel class mask are aligned side by side; `Sky`, `Ground`, and `Trees` labels match distinct mask colors cleanly with zero overlap, and both trees share one semantic label.
- **Content:** Verified by `tests/regression/test_lessons.py::test_geometry_and_regions`.
- **Continuous human playback:** Unverified — open `outputs/projects/semantic-segmentation/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.801` across `689` frames (`0.98–1.82 s`, `3.9–4.7 s`, `5.2–6.0 s`, `6.5–7.65 s`, closing hold `8.65–11.47 s`). Informational only; driven by deliberate class-reveal holds.
