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

Each profile under outputs/{projects,examples}/ID contains an MP4, manifest and optional layout checkpoints. inspect adds technical.json, frames, thumbnail, contact sheet and review files. Cache and logs are per project. Run one writer per project/profile. The runner backs up the prior profile before promoting a staged result. On a failed rename it attempts restoration.

A manifest identifies the video, source digest, lockfile, engine, time and Git HEAD when present. The source hash covers src, assets, project files other than Markdown and bytecode, uv.lock and manim.cfg. It intentionally invalidates old inspections on shared library changes. Compare archived media with the original source revision rather than editing its manifest. Keep published evidence separately before rendering again.
