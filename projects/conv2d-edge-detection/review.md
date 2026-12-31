# Review log — conv2d-edge-detection

## Hashes
- **Source digest:** `c3ce6892536d` (matches current workspace source)
- **Preview (`854×480 @ 15 fps`, `37.33 s`, `560` frames):** `32661eb136f16f1be93bde89e7b02eefdff2fb7cc98e3e7839e0ec729b0e9961`
- **Final (`1920×1080 @ 60 fps`, `36.70 s`, `2,202` frames):** `4b57013f1e9638bf5437f4bf1b6ce17dfe1418e2c7f238216b9dedc3aaa54d08`
- *Previous final superseded after shared library refactor:* `19a33953a30c027900f77f24e597dbf020aa248b20f65dae74692a52e8f65be1` (`36.25 s`).

## Verdicts
- **Technical:** Passed — `viz check`, `viz render`, and `viz inspect --motion-stats` passed on both preview and final; paginated contact sheets (`contact-sheet-01.png`, `contact-sheet-02.png`); `narration.toml` validated (`10` cues, `0` warnings, `subtitles.srt` + `subtitles.vtt` generated); all `10` layout checkpoints returned `issues: []`.
- **Browser playback (automated Chromium):** Passed on both `preview/review.html` and `final/review.html`; Chromium loaded all `10` subtitle cues from the local review page (logged in `outputs/cv-review/preview-browser.log` and `final-browser.log`, SHA-256 matched).
- **Visual (sampled frames / contact sheets):** Passed on `final/contact-sheet-01.png` and `final/contact-sheet-02.png`. Nearest-neighbor zoom edges stay sharp; `Patch (4,4)` locator sits cleanly in the dark margin; patch/kernel/product grids, colorbars, and the final `8×8` edge response map are legible with strong contrast. Minor note: at `16.50 s`, the departing `+28` copy travels just to the right of `= +28` before seating cleanly at `(4, 4)`.
- **Content:** Verified against an explicit reference calculation in `tests/regression/test_lessons.py::test_sobel` and `logic.py`: `(4, 4) -> +28`, `(4, 6) -> 0`, `(2, 2) -> -15`.
- **Continuous human playback:** Unverified — open `outputs/projects/conv2d-edge-detection/final/review.html` to replay normal and `0.5x`/`0.25x` loops.
- **Audio / subtitles:** Subtitles-only mode (`10` cues, `0` warnings; no local TTS CLI installed).

## Revisions applied after first preview
1. Increased `prod_grid` pitch (`0.48 -> 0.56`, size `18`) and `patch_grid`/`kernel_grid` pitch (`0.46 -> 0.50`, size `22`) after `IndexedGrid` caught tight glyph fit for `+16`.
2. Hid peripheral labels during Beat 2 close-up and shifted `zoom_center` + `ZoomLocator` leftward into clean dark negative space outside the image.
3. Increased vertical spacing above `"Elementwise products"` and replaced Pango `Transform` on discrete numeric updates with crisp crossfade (`FadeOut`/`FadeIn` on `rows`, `Transform` on `slots`).
4. Shortened subtitle cue `kernel` to clear the `> 22 chars/s` reading-speed warning.

## Informational near-still stats (`final`)
`near_still_fraction = 0.512` across `2,202` frames (`1.6–2.75 s`, `4.5–5.42 s`, `12.5–13.27 s`, `20.25–21.08 s`, closing hold `33.78–36.68 s`). Informational only.
