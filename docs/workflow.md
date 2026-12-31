# From request to delivery

1. Define a prediction, audience and prior knowledge. Use English unless asked otherwise. Run `uv run viz doctor` and `uv run viz list`.
2. Run `uv run viz new merge-sort` with a fresh kebab-case ID (creates `project.toml`, `scene.py` and a compact `storyboard.md`; `README.md`, `research.md` and `review.md` are optional). Replace the sample logic. Add `research.md` only when external sources need tracking. For PDFs check figures, equations and page numbers directly. For repositories use [source analysis](source-analysis.md).
3. Write storyboard.md before code. Each beat must have a cause, an intermediate pose and a visible consequence. Choose [an engine](engine-selection.md) and reuse [components](component-catalog.md). Keep pure logic testable outside Manim.
4. project.toml uses schema_version 1. Keep project.id equal to the directory name, engine manim and aspect_ratio 16:9. Set manim.entrypoint to a local Python file and scene to a class defined there. Set qa.duration to minimum and maximum seconds. Choose qa.keyframes at meaningful resting poses. Add optional [motion] entries as shown in the template.
5. With `p=projects/merge-sort`, run `uv run viz check "$p"`, `uv run viz preview "$p"` and `uv run viz inspect "$p"`. Pass --json for compact output. Review motion, record defects, fix and repeat.
6. Run `uv run viz render "$p"` then `uv run viz inspect "$p" --profile final`. Apply [the same criteria](quality-assurance.md). Deliver both MP4s, source, storyboard, review, reproduction commands and outstanding limitations.

Profiles are smoke (426×240 at 10 fps), preview (854×480 at 15), review (1280×720 at 30) and final (1920×1080 at 60). A profile changes sampling and resolution, never the conceptual clock. Pass the same profile to render and inspect. A successful render replaces its profile folder. Save earlier evidence before rerendering. `uv run viz clean "$p"` only removes cache.

## Narration

Create an optional `narration.toml` alongside `project.toml`. All paths are relative to that project. Start with [the Sobel cues](../projects/conv2d-edge-detection/narration.toml). Use seconds and keep cue IDs unique. Adjacent intervals can touch. A rate above 22 characters per second creates a review warning.

```toml
[[cues]]
id = "first"
start = 0.3
end = 2.6
text = "Which pixel changes first?"
# audio = "assets/first.wav"
```

For a single existing voice track, add `[audio]` with `source = "assets/voice.wav"` and optional `volume = 1.0`. Omit all per-cue audio entries in this mode. The source can stand alone with no cues. Use authorized local assets. Audio that exceeds its cue or the video by more than one millisecond fails staging. Short recordings leave silence. Listen for gaps and clipping. A matching duration cannot prove intelligibility.

Run `uv run viz inspect "$p" --profile final --motion-stats` for a motion report. Review the intervals, clips and final subtitle against the actual profile. Keep the newest evidence in project review.md with the exact video digest. Preserve older deliverables separately.
