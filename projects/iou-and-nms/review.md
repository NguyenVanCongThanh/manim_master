# Review log — iou-and-nms

## Hashes
- **Source digest:** `3eea5933dd01` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `11.47 s`, `172` frames):** `acd75abba5b42675671e1daecadd2948d8dc275d3cf75be1da2972be43407da1`
- **Final (`1920×1080 @ 60 fps`, `11.48 s`, `689` frames):** `ca489b00af25d259896d72bfd79fc7c91399d6fe5c2405b2a6083139304b27df`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed on `final/contact-sheet.png`. Bounding boxes `A 0.94` and `B 0.81`, shaded intersection `6`, union `10`, `IoU = 6/10 = 0.60`, and suppression of `B` are crisp and uncluttered.
- **Content:** Verified by `tests/regression/test_lessons.py::test_geometry_and_regions`.
- **Continuous human playback:** Unverified — open `outputs/projects/iou-and-nms/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.828` across `689` frames (`5.5–6.85 s`, closing hold `8.8–11.47 s`). Informational only; driven by deliberate comparison holds.
