# Architecture

```mermaid
flowchart LR
 Request --> Agent --> Evidence --> Storyboard --> Scene
 Components --> Scene
 Scene --> CLI --> Runner --> Manim --> Movie
 Movie --> Probe --> Frames --> Review --> Agent
```

The IDE agent owns evidence, storyboarding, implementation and review. cli.py dispatches commands. core loads project metadata and builds an output manifest. engines/manim stages subprocess output and checks it before promotion. components provides independent grids, algorithm views and tensor planes. design holds font and color roles. qa handles decoding, presentation timestamps, projection checks and a local player.

Use one entry scene with smaller methods, logic.py for computation and separate visual modules where needed. Group by conceptual identity. The template uses native Scene. The legacy Lesson API remains compatible.

Each profile under outputs/projects/ID contains an MP4, manifest and optional layout checkpoints. inspect adds technical.json, frames, thumbnail and contact sheet(s) (paginated `contact-sheet-01.png`, ... when >16 frames, without duplicating page 1). Run `uv run viz view` to open the single loopback-only shared viewer across all rendered projects and profiles. Cache and logs are per project. Run one writer per project/profile. The runner backs up the prior profile before promoting a staged result. On a failed rename it attempts restoration.

A manifest identifies the video, source digest, lockfile, engine, time and Git HEAD when present. The source hash covers render-affecting shared libraries (`design`, `components`, `choreography`, `domains`, `engines/manim`, media/narration helpers), shared `assets` only when referenced by the project, project files other than Markdown and bytecode, `uv.lock` and `manim.cfg`. Changes to unrelated CLI or QA tooling do not invalidate existing renders. When re-rendering an existing profile, prior `manifest.json` and `technical.json` are preserved in `.prev/` for `viz diff --prev`. Compare archived media with the original source revision rather than editing its manifest. Keep published evidence separately before rendering again.

## Shared geometry and media boundaries

- `core.timing` and `core.narration` validate metadata without importing the renderer. Project language supplies the player track language.
- `components.operators.SlidingWindowSpec` defines integer geometry. `domains.cv.filtering` uses those slices with NumPy. Existing `components.cv` imports remain valid. Keep independent reference calculations in tests.
- `design.scales.ColorScale` resolves the values shared by a raster, numeric patch and legend. Spatial components own graphics. `choreography.transfers` moves copies and outlines selections. Projects own the narrative, fixtures and sequence of reveals.
- `media.audio` checks clip lengths and invokes FFmpeg. `media.subtitles` exports SRT and VTT. Compatibility imports remain in `qa.narration`. The Manim runner validates actual delivery timing before replacing any previous profile.
- A render or inspection takes a shared maintenance lock and an exclusive profile lock. Cleaning the cache needs an exclusive maintenance lock. Contending writers fail immediately. The locks are advisory and cover cooperating CLI processes. Use a Linux filesystem.

The content digest includes uncommitted library and project source. Record the digest separately from Git HEAD. When shared source changes, rerender profiles that need current evidence.
