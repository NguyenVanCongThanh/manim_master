# Review log — conv2d-edge-detection

## Hashes
- **Preview (`854×480 @ 15 fps`, `37.00 s`):** `34122517e5a2290badcc66d09e32c32c40706e5fdf6ca10f7b9ee327101d789d`
- **Final (`1920×1080 @ 60 fps`, `36.25 s`):** `19a33953a30c027900f77f24e597dbf020aa248b20f65dae74692a52e8f65be1`

## Verdicts
- **Technical:** Passed — full FFmpeg `-xerror` decode, `2,175` frames checked, paginated contact sheets (`contact-sheet-01.png`, `contact-sheet-02.png`), `narration.toml` validated (`10` cues, `0` warnings, `subtitles.srt` + `subtitles.vtt` generated), all `5` layout checkpoints returned `issues: []` with zero `text_warnings`.
- **Visual (sampled frames & 1080p stills):** Passed on inspected stills (`frames/004.png`, `frames/025.png`, both contact sheets). Nearest-neighbor pixel edges remain razor sharp during zoom; `ZoomLocator` floats cleanly in the dark margin; patch/kernel/product cells and colorbars are legible with strong contrast; discrete crossfade eliminates mid-transition glyph warping.
- **Motion:** Sampled transitions verified via contact sheets; **continuous real-time human playback in `review.html` remains Unverified** (open `outputs/projects/conv2d-edge-detection/final/review.html` to replay normal and `0.5x`/`0.25x` loops). Minor note: around `16.50 s` the departing `+28` copy briefly crosses the right side of the sum equation before heading to `(4, 4)`.
- **Content:** Verified mathematically against an explicit triple-loop cross-correlation in `logic.py` and against `convolve2d` (`rot180(Gx) = -Gx`): `(4, 4) -> +28`, `(4, 6) -> 0`, `(2, 2) -> -15`.
- **Audio:** Subtitles-only mode (no local TTS CLI installed; muxing pipeline verified separately in `tests/unit/test_cv_and_spatial.py` using FFmpeg + PyAV + ffprobe).

## Revisions applied after first preview
1. Increased `prod_grid` pitch (`0.48 -> 0.56`, size `18`) and `patch_grid`/`kernel_grid` pitch (`0.46 -> 0.50`, size `22`) after `IndexedGrid` caught tight glyph fit for `+16`.
2. Hid peripheral labels during Beat 2 close-up and shifted `zoom_center` + `ZoomLocator` leftward into clean dark negative space outside the image.
3. Increased vertical spacing above `"Elementwise products"` and replaced Pango `Transform` on discrete numeric updates with crisp crossfade (`FadeOut`/`FadeIn` on `rows`, `Transform` on `slots`).
4. Shortened subtitle cue `kernel` to clear the `> 22 chars/s` reading-speed warning.

## Informational near-still stats (`final`)
`near_still_fraction = 0.415` across `2,175` frames (reading pauses at `1.6–2.75 s`, `4.5–5.42 s`, `12.52–13.55 s`, `20.1–21.07 s`, `21.8–22.9 s`, `26.3–27.22 s`, and closing hold `33.1–36.23 s`). Informational only.
