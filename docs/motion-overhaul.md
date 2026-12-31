# Motion design implementation

The archived audit and roadmap (`docs/visual-quality-audit.md` at Git revision `ea8d445`) identified a jump from operands to answers in the legacy `examples/self-attention/scene.py` (revision `2acc0f7`). Four English short films now demonstrate different ways to show what changes. The legacy Vietnamese examples were later removed from the working tree (preserved in Git history through `ea8d445`). The [baseline checksums](../outputs/overhaul/baseline.sha256) and [original source archive](../outputs/overhaul/original.tar) correspond to the workspace before this change at `2acc0f7`. Use that revision when reproducing the legacy renders. The CLI fingerprints shared source code as well as scenes.

## Follow one score

Watch the [original excerpt](../outputs/overhaul/original-segment.mp4) and [revised film](../outputs/projects/attention-dot-product/final/video.mp4). The [comparison sheet](../outputs/overhaul/comparison.png) pairs frames by operation. Times on the left refer to the complete original.

| Moment | Original, seconds | Pilot, seconds | What to look for in the pilot |
|---|---:|---:|---|
| Select | 54 | 2.65 | The row and column point to one empty destination |
| Multiply | 57 | 7.35 | Copies pair by feature while the originals remain visible |
| Sum | 65 | 10.85 | The two contributions meet before the answer moves |
| Scale | 75 | 22.33 | The raw row remains available for comparison |

A fixed camera keeps the L-shaped arrangement stable. Row 2 and column 3 give 0 × 1 + 1 × 2 = 2. The sum reaches the third slot at about 13 seconds. Dividing by √2 gives a scaled score of roughly 1.41. Softmax comes later. The [review](../projects/attention-dot-product/review.md) records the change to the copy paths and the checks against all nine entries.

## Other studies

- [Tensor slice](../projects/tensor-slice/review.md) uses a tilt and an orbit to reveal two planes of a 2 × 3 × 4 tensor. The fixed labels preserve orientation. Zero-based T[1,1,2] yields 18.
- [Search window](../projects/search-window/review.md) moves two boundaries along a stationary number line for the successful search for 23.
- [Render journey](../projects/render-journey/review.md) zooms into a failed media check and returns to the file path for a retry.

The [component catalog](component-catalog.md) covers IndexedGrid and TensorStack. The [QA guide](quality-assurance.md) explains named poses, motion intervals and local playback. The [agent guide](agent-integration.md) describes skill discovery.

## Renderer trial

Run `bash diagnostics/compare.sh` for the crossing planes, transparency, sphere, saddle, fixed text and orbit test. Compare [Cairo](../outputs/overhaul/cairo-eval.png) and [OpenGL](../outputs/overhaul/opengl-eval.png). The same scene placed the objects horizontally in Cairo and diagonally in OpenGL. Text, lighting and occlusion also differed. The local OpenGL context reported D3D12 Intel Iris Xe Graphics. Three fresh-cache runs took 7.21, 10.46 and 8.00 seconds for Cairo and 12.82, 7.39 and 5.53 seconds for OpenGL. Concurrent workloads varied, so these [timings](../outputs/overhaul/renderer-times.txt) cannot establish a speed ranking.

All four films use Manim Community 0.22.1 with Cairo. The tensor scene orders separated sheets from back to front. Intersecting translucent faces still require visual inspection on the target renderer.

## Verification and remaining review

WSL2 Ubuntu passed 23 tests including a smoke render in a clean source copy using the local native dependencies, fonts and uv cache. Codex listed the four workspace skills and the personal Manim skill. Claude Code and Antigravity runtime activation and hosted Linux CI remain unverified.

Each project review identifies both MP4s by SHA-256. Final videos were decoded at playback cadence and checked for changes across named intervals. Visual inspection covered sampled frames and transition sequences. Projected bounds cover specified poses only. Continuous human playback and comprehension checks remain open. Use the local review links in the [README](../README.md) to replay each interval at normal and half speed.
