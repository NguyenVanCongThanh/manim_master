# Reviewing motion

## Technical evidence

Run check, render and inspect on the same profile. Inspect verifies the video and source hashes, probes dimensions, frame rate and duration, decodes with FFmpeg and samples by timestamps using PyAV. See technical.json. It records successful technical checks only. The contact sheet and full PNGs live beside video.mp4.

Choose moments of highest density and add operation windows in project.toml. Seconds start at zero. Endpoints must be strictly inside the rendered duration.

```toml
[motion]
"Carry the sum" = [11.9, 13.3]
"Change the key" = [13.55, 14.43]
```

Inspect adds departure, midpoint and arrival frames. With [optional narration](workflow.md#narration), `viz check` validates the cue sheet and paths against the declared duration ceiling. Render checks actual duration, muxes supplied audio in staging, probes the result and writes subtitles for nonempty cues before promotion. Inspect verifies streams and cue timing, regenerates subtitle files and updates `technical.json`. Audio-only projects have no subtitle links. When more than 16 sample frames are extracted, contact sheets paginate automatically as `contact-sheet-01.png`, `contact-sheet-02.png`, and so on (without duplicating page 1 as `contact-sheet.png`). Pass `--motion-stats` to `viz inspect` to include an informational near-still interval list — reading pauses are expected, so never optimize toward a percentage target. Run `uv run viz view` to open the single shared local viewer (`127.0.0.1`) across all rendered projects and profiles. Watch once at normal speed, then use the named loops, speed buttons (`0.25x`, `0.5x`, `1x`), subtitles, and keyboard shortcuts (`Space`, `ArrowLeft`/`ArrowRight`, `[`/`]`). Arrow keys pause and step by the nominal profile frame interval. Brackets pause at loop endpoints. Player seeking depends on browser decoding. Use the timestamped PNGs for exact frame comparisons. Select Play from start to clear the loop. For more samples, review the upstream helper and optionally run it on trusted local material.

```sh
uv run python ~/.agents/skills/manim/scripts/video_inspection.py outputs/projects/attention-dot-product/final/video.mp4 --around 12.5 --radius 0.6 --samples 7 --preview-width 360 --output outputs/overhaul/transfer
```

## Visual and motion checks

Look for accidental overlaps, silent text shrinking, early answers, disappearing identities, ambiguous transfers and false values during travel. Pause before the reveal and predict the next state. Check reading time and changes in velocity. At camera extremes verify labels, occlusion, aspect and dimension preservation. Use checkpoint with named independent groups. The camera check uses projected control-point bounds at explicit poses, so it can miss clipping between samples and overlaps within one group. Treat flags as review requests. A motion score cannot replace actual viewing.

## Numerical and source checks

Compare computed values with an independent implementation. Check axes, units, indices, normalization, conditions and source claims. Separate deductions from observed execution. Do not certify a private or unseen runtime path.

## Revision

Preserve the original first. Log the largest issue, timestamp, change, before and after poses and movie SHA-256. After three failed fixes on the same issue, document the blocker. Check the exact final again. Keep technical, visual, motion and content verdicts separate in project review.md. State unavailable checks as unverified. A decoded stream alone says nothing about pacing.

## Raster and motion review

Compare source pixels, numeric overlays and the legend at fixed bounds. Include a zero response from a nonuniform patch and inspect both arrival and departure at 360 pixels wide. Check that unvisited entries differ from measured zeros. For a moving camera verify every anchor at the camera extrema. Inspect both the movie and the browser player with subtitles visible. Automatic label warnings only cover registered labels that were resized by the theme helper. A passing checkpoint does not establish final text size or readability.

Inspect streams sampled frames into sheets in batches of 16 thumbnails. With `--motion-stats`, the same PyAV pass measures frame differences on a reduced grayscale image. This conversion differs from the previous Pillow resize. Compare intervals within a version. FFmpeg still performs an independent full decode.
