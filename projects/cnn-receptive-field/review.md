# Review log — cnn-receptive-field

## Hashes
- **Source digest:** `3070696aa6d0` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `12.67 s`, `190` frames):** `df05a0718424f1d3dca3b1cb506d76d728f7add876c3d04363fab6cfee1ceef0`
- **Final (`1920×1080 @ 60 fps`, `12.70 s`, `762` frames):** `651fd683424de56aaa6dbf571c0f45d05225c849cbaaf759fbcc439948165b12`

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; `1` layout checkpoint (`answer`) returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html` (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheet):** Passed with minor transition note on `final/contact-sheet.png`. All three grids, blue `3×3` sweeps, and the final `5×5` (`25`-pixel) highlight are sharp and clearly aligned. Minor note: at `3.00 s`, two amber dots briefly overlap inside the right output square during the initial transition before settling.
- **Content:** Verified by `tests/regression/test_lessons.py::test_local_operators` (`SUPPORT == set(np.ndindex(5, 5))`).
- **Continuous human playback:** Unverified — open `outputs/projects/cnn-receptive-field/final/review.html` to replay normal and slowed loops.
- **Audio / subtitles:** None (`narration.mode = "none"`).

## Informational near-still stats (`final`)
`near_still_fraction = 0.407` across `762` frames (`0.77–2.07 s`, closing hold `10.50–12.68 s`). Informational only.
