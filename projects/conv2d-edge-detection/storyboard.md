# conv2d-edge-detection

Audience: learners comfortable with 2D arrays and dot products who want visual intuition for 2D image filtering and CNN layers.
Prediction: before the output map fills in, predict which region produces a positive score, zero, and a negative score.
Evidence: `logic.py` verified against an explicit triple-loop reference and `correlate2d` / `convolve2d`.
Output: 16:9, 34–40 s target (`[32, 42]`), English labels + synchronized `narration.toml` subtitles, Cairo renderer.

| Time | Initial state | Trigger | Affected objects | Route and camera | Visible intermediate | Result | Viewer takeaway |
|---|---|---|---|---|---|---|---|
| 0–2.6 s | Blank dark field | Opening beat | Title, `10×10` grayscale `ImageRaster`, colorbar, prompt | Fixed overview | Crisp nearest-neighbor pixels appear | Image framed with row 0 at top | Brightness jumps sharply across columns 4–5 and around the left block |
| 2.6–5.4 s | Full image + prompt | Locate rising edge | Amber `3×3` patch box, `ZoomLocator`, numeric `IndexedGrid` overlay | Smooth `MovingCameraScene` zoom onto `(4,4)` patch | Nearest-neighbor pixels stay crisp as intensities `1` and `8` fade in over exact pixel centers | Zoomed patch shows sharp jump `1 → 8` | Every image pixel is just a number |
| 5.4–7.6 s | Zoomed patch | Start computation | Camera returns to overview; patch copy travels right | Copy moves to compute lane; original amber box stays on image | `Sobel Gx` kernel appears with diverging fills and `"Cross-correlation (no flip)"` | `Patch` and `Gx` sit side by side | Original image remains intact while a copy feeds the kernel |
| 7.6–15.2 s | `Patch` and `Gx` aligned | Pair and multiply | `3×3` product grid + column sum equation | Fixed camera; staggered row reveal | `-1, 0, 8 / -2, 0, 16 / -1, 0, 8` then `-4 + 0 + 32` | Total `+28` badge (warm orange) | Matching signs amplify rising edges |
| 15.2–17.8 s | `+28` badge | Place result | Empty `8×8` output raster + diverging colorbar | Copy lifts through clear space and flies to output cell `(4,4)` | Target slot outlines before arrival | Cell `(4,4)` lights up warm orange (`+28`) | Output position tracks window position |
| 17.8–22.8 s | Window at `(4,4)` | Slide onto flat region | Window slides right to `(4,6)`, patch updates | Fixed camera; medium tempo | All `8`s produce `-32 + 0 + 32` | `0` seated at `(4,6)` (neutral) | Uniform regions cancel out |
| 22.8–27.2 s | Window at `(4,6)` | Move to falling edge | Window slides to `(2,2)`, patch updates | Fixed camera; medium tempo | `6,6,1 → 1,1,1` yields `-19 + 0 + 4` | `-15` seated at `(2,2)` (cool blue) | Sign encodes edge direction |
| 27.2–32.6 s | 3 cells populated | Complete map | Compute lane clears; `Gx` centers between input & output | Fixed camera; fast sweep row-by-row | Each step reveals only the visited cell. Unseen cells have a dotted guide. | Complete `8×8` signed edge map | Same rule applied everywhere measures net left-to-right contrast |
| 32.6–36.5 s | Full map | Reading pause | Legend summary (`+`: dark→bright, `-`: bright→dark, `0`: zero net response) | Fixed camera | Stable hold for comparison | Final comparative frame | Positive and negative edges separate cleanly from flat background |
