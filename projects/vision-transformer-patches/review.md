# Review log — vision-transformer-patches

## Hashes
- **Source digest:** `c3aa1a8f3ec2` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `12.07 s`, `181` frames):** `bae7a47db1295003c7dcc5c359b4596298647ac97d636c62fbb181b429554b6d`
- **Final (`1920×1080 @ 60 fps`, `11.80 s`, `708` frames):** `4d4e9c1de441c8f876348adaad8458eb2095ac17701453358c377949a5c5b9b3`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed settled poses with transition overlap note on `final/contact-sheet.png`. The final `4×4` output (`1 2 5 6` / `3 4 7 8` / `9 10 13 14` / `11 12 15 16`) is clean and color-coded by patch. Mid-transfer note: at `3.00–8.00 s`, flying digit copies cross directly over neighboring input and destination digits (e.g., `7`/`6`, `1`/`2`, `4`/`3`, `8`/`3`, `13`/`14`, `12`/`11`). Consider a future follow-up using a clear transfer lane or fade-in repeat like `max-pooling`.
- **Content:** Verified by `tests/regression/test_lessons.py::test_geometry_and_regions` (`[[1, 2, 5, 6], [3, 4, 7, 8], [9, 10, 13, 14], [11, 12, 15, 16]]`).
- **Continuous human playback:** Unverified — open `outputs/projects/vision-transformer-patches/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.4` across `708` frames (closing hold `9.6–11.78 s`). Informational only.
