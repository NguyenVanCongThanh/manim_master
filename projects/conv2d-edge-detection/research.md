# Research and evidence

## Core question
How does a `3×3` Sobel horizontal-derivative kernel (`Gx`) convert raw pixel intensities into a signed vertical edge map?

## Mathematical definitions
- **Cross-correlation vs. mathematical convolution:** Deep-learning `Conv2d` libraries compute **cross-correlation** (`correlate2d`), summing elementwise products without rotating the kernel. Mathematical convolution rotates the kernel by 180° first. Because `Gx = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]` satisfies `rot180(Gx) = -Gx`, rotating it flips every output sign. This film explicitly labels and computes **cross-correlation (no kernel flip)**.
- **Coordinate system:** Row `0` is at the top of the image and increases downward; column `0` is at the left and increases rightward. Conversions go exclusively through `ImageCoords`.
- **Valid sliding window:** `input = 10×10`, `kernel = 3×3`, `stride = 1`, `padding = 0`, `dilation = 1` → `output = 8×8`. Output cell `(out_r, out_c)` corresponds to input patch `[out_r : out_r + 3, out_c : out_c + 3]`.

## Fixture and verified outputs
At (0, 1), rows of 1, 1 and 6 are individually constant, so Gx is zero despite a vertical change in brightness. The display uses 0 to 9 for inputs and −28 to 28 for responses. Unvisited cells have separate dots.

Uses deterministic integer fixture `sample_edge_image(10)` (`components.cv`), with intensities in `{1, 4, 6, 8}` so mental verification stays effortless:
- **Rising wall edge** `out = (4, 4)` (input rows `4..6`, cols `4..6`): all `1` on the left, all `8` on the right → column sums `-4 + 0 + 32 = +28` (warm orange).
- **Flat bright interior** `out = (4, 6)` (input rows `4..6`, cols `6..8`): all `8` → column sums `-32 + 0 + 32 = 0` (neutral slate).
- **Falling block edge** `out = (2, 2)` (input rows `2..4`, cols `2..4`): two `6`s and a `1` on left, all `1` on right → column sums `-19 + 0 + 4 = -15` (cool blue).
- Soft transition pixels (`4` at rows `7..8`, col `4`) also gently reduce the right-wall edge magnitude from `+28` to `+19` in the final map.

## Simplifications and limits
- Uses single-channel synthetic integer intensities rather than noisy 8-bit photographs.
- Shows only `Gx` (vertical edges / horizontal brightness change). `Gy`, gradient magnitude `sqrt(Gx² + Gy²)`, and padding modes are deferred to follow-up lessons.
- No audio track is bundled yet; `narration.toml` provides validated English subtitle cues synced to each beat.
