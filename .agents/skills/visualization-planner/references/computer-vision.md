# Computer Vision planning reference

Plan CV films as a continuous bridge from **perceived image** to **discrete arithmetic** and back to **global image effect**:

1. Start from one concrete visual phenomenon (an edge, a corner, a missed detection, a tilted view). Ask viewers to predict where the response will be strong, zero, or negative before showing output.
2. State explicitly in `research.md`:
   - **Cross-correlation vs. convolution:** deep-learning `Conv2d` does **not** flip the kernel; mathematical convolution rotates it 180°. Name the exact operation and test with an asymmetric kernel.
   - **Coordinate convention:** image indices use `(row, col)` with row 0 at the top; Manim world space uses `(x, y)` with y pointing up. Route conversions through `ImageCoords`.
   - **Normalization and precision:** separate raw arithmetic results (e.g. `[-32, +32]`) from display-scaled intensity `[0, 255]`.
3. Use a **3-speed cadence** for sliding-window operators: slow first output cell so viewers can mentally multiply and sum, medium second cell to establish stride, fast raster sweep to populate the remaining map.
4. Keep visual explanations self-sufficient even when muted. When adding `narration.toml`, keep cues under 22 chars/s, anchor each cue to its visual beat, and avoid overlapping speech across transitions.
5. Prefer deterministic NumPy fixtures (`sample_edge_image`) or license-documented small images under `assets/` with provenance recorded in `research.md`.
