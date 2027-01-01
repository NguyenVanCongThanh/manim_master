---
name: visual-qa
description: Inspect rendered Manim videos for movement, spatial clarity, projected overlap and factual correctness. Record evidence and refine.
---

# Review the movie

Follow [QA](../../../docs/quality-assurance.md). Run `viz inspect` on the rendered profile (default `mid`, `1280×720 @ 60 fps`, or the explicitly requested `--profile`). Match the source and video hashes. Open the shared viewer with `uv run viz view`, watch at normal speed and replay the most difficult transitions. Inspect frames separately at delivery width.

Check object identity before and after transitions, copy semantics, actual arrival times, camera extrema, 3D depth order, type and factual claims. For additional transition samples use the upstream manim video inspection helper after reviewing its code. Never equate a successful render or still image with verified motion.

For Computer Vision films also check [CV QA](references/computer-vision.md). For example, in tensor-slice check that 0–11 are in front at the opening and that 18 comes from the second plane. Save the original and matched revised moments. Prioritize the largest communication problem. Fix and rerender the same profile (do not generate extra profiles unless explicitly requested). After three failed fixes of the same issue document the blocker. Mark unavailable checks unverified.
