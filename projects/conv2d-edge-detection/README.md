# conv2d-edge-detection

English Computer Vision pilot demonstrating a continuous bridge from a discrete grayscale image raster (`10×10`) to a zoomed `3×3` numeric patch, signed Sobel `Gx` cross-correlation, elementwise products and column sums, and a full `8×8` edge-response sweep.

Reproduce from the repository root:

```sh
uv run viz check projects/conv2d-edge-detection
uv run viz preview projects/conv2d-edge-detection
uv run viz inspect projects/conv2d-edge-detection --motion-stats
uv run viz render projects/conv2d-edge-detection
uv run viz inspect projects/conv2d-edge-detection --profile final --motion-stats
```

Includes `narration.toml` exporting synchronized `subtitles.srt` and `subtitles.vtt` (embedded in `review.html`). No external audio or TTS key is required.
