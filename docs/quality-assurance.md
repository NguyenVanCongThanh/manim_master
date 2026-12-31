# Reviewing motion

## Technical evidence

Run check, render and inspect on the same profile. Inspect verifies the video and source hashes, probes dimensions, frame rate and duration, decodes with FFmpeg and samples by timestamps using PyAV. See technical.json. It records successful technical checks only. The contact sheet and full PNGs live beside video.mp4.

Choose moments of highest density and add operation windows in project.toml. Seconds start at zero. Endpoints must be strictly inside the rendered duration.

```toml
[motion]
"Carry the sum" = [11.9, 13.3]
"Change the key" = [13.55, 14.43]
```

Inspect adds departure, midpoint and arrival frames. When a project contains `narration.toml`, `viz check`, `viz render`, and `viz inspect` validate cues, export `subtitles.srt` and `subtitles.vtt`, and mux optional `[audio]` tracks or per-cue clips inside staging before probing A/V duration parity. When more than 16 sample frames are extracted, contact sheets paginate automatically as `contact-sheet-01.png`, `contact-sheet-02.png`, and so on (keeping `contact-sheet.png` as page 1). Pass `--motion-stats` to `viz inspect` to include an informational near-still interval list — reading pauses are expected, so never optimize toward a percentage target. Open review.html locally. Watch once at normal speed, then use the named loops, speed buttons (`0.25x`, `0.5x`, `1x`), subtitles, and keyboard shortcuts (`Space`, `ArrowLeft`/`ArrowRight`, `[`/`]`). Select Play from start to clear the loop. For more samples, review the upstream helper and optionally run it on trusted local material.

```sh
uv run python ~/.agents/skills/manim/scripts/video_inspection.py outputs/projects/attention-dot-product/final/video.mp4 --around 12.5 --radius 0.6 --samples 7 --preview-width 360 --output outputs/overhaul/transfer
```

## Visual and motion checks

Look for accidental overlaps, silent text shrinking, early answers, disappearing identities, ambiguous transfers and false values during travel. Pause before the reveal and predict the next state. Check reading time and changes in velocity. At camera extremes verify labels, occlusion, aspect and dimension preservation. Use checkpoint with named independent groups. The camera check uses projected control-point bounds at explicit poses, so it can miss clipping between samples and overlaps within one group. Treat flags as review requests. A motion score cannot replace actual viewing.

## Numerical and source checks

Compare computed values with an independent implementation. Check axes, units, indices, normalization, conditions and source claims. Separate deductions from observed execution. Do not certify a private or unseen runtime path.

## Revision

Preserve the original first. Log the largest issue, timestamp, change, before and after poses and movie SHA-256. After three failed fixes on the same issue, document the blocker. Check the exact final again. Keep technical, visual, motion and content verdicts separate in project review.md. State unavailable checks as unverified. A decoded stream alone says nothing about pacing.
