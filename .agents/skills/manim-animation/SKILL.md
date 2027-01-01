---
name: manim-animation
description: Build and debug continuous educational Manim CE scenes in this repository. Use for project structure, numerical correspondence, reusable components and rendering.
---

# Direct the operation

Read the storyboard and [catalog](../../../docs/component-catalog.md). Run `uv run viz doctor` and `uv run viz check projects/ID`. Use English unless explicitly asked otherwise.

Use the upstream **manim** skill for general CE technique. Start with visual-direction.md. Read animation-recipes.md for transfers or continuous state, animations.md for transform ownership, mobjects.md for type, advanced.md for camera work and aesthetic-refinement.md for review. See [integration and fallback](../../../docs/agent-integration.md). Keep local conventions here.

- Write pure logic first. Compare results with an independent implementation. Bind every glyph to an index or identity, especially repeated digits. Keep full numerical precision through the final computation.
- Use Scene for fixed diagrams, MovingCameraScene for purposeful tracking and ThreeDScene for actual depth. Preserve shared objects between beats. Keep legacy Lesson.page and rounded views for historical examples.
- For matrix multiplication use [indexed choreography](references/matrices.md). For depth use [spatial direction](references/spatial.md). For Computer Vision scenes use [CV animation](references/computer-vision.md). For general motion see [design](../../../docs/design-guidelines.md).
- Register independent groups at named checkpoints, add movement windows, then run `viz render` (default `mid`, `1280×720 @ 60 fps`) and `viz inspect`. Watch transitions, fix the largest issue, and re-render the same profile — do not generate extra profiles unless explicitly requested.
- Include basic procedural SFX (`vizworkspace.media.sfx`: `ambient_bed` + event `cue`s) by default unless explicitly asked for silent output. Use audible gains (`ambient_bed=-18 dB`, cues `-3..-10 dB`). Delete `outputs/projects/<id>/cache` before re-rendering audio changes because Manim drops `add_sound()` on cached partial movies (`skip_animations=True`); confirm with `ffmpeg -af volumedetect`.

Study [the pilot](../../../projects/attention-dot-product/scene.py) for one row-to-cell operation. Never import an external codebase just to demonstrate it.
