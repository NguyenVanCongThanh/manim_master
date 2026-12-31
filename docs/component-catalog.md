# Component catalog

Import from vizworkspace. The new examples compose native Manim objects and preserve their identity between operations.

| Module | Example | Meaning |
|---|---|---|
| components.math.grid | `g = IndexedGrid([[1,1],[3,4]], pitch=.9, size=36)` | Square slots, optional brackets. Supports `renderer="text"`, `fills`, `padding_mask`, and `value_format` |
| components.math.grid | `g.cell(0,1)`, `g.row(0)`, `g.column(1)`, `g.slot(0,1)` | Live values and location anchors. Copy before transferring an operand that remains in use |
| components.math.tensor | `stack = TensorStack(np.arange(24).reshape(2,3,4), ["#70E2CF","#FFBC76"])` | Plane index follows axis 0. Supports `depth_order(camera_pos)` for back-to-front Cairo ordering |
| components.math.tensor | `self.play(*stack.separate(2.3))` | Add 2.3 to the gap while holding the stack center fixed |
| components.spatial | `ImageCoords(h, w, pitch)` | Single source of truth converting top-left `(row, col)` indices to Manim `(x, y, z)` |
| components.spatial | `ImageRaster(arr, pitch=.3, colormap="gray")` | Nearest-neighbor raster (`Group`, not `VGroup`). Use `extract_numeric_patch()` to bridge pixels to `IndexedGrid` |
| components.spatial | `RasterStack(chw, pitch=.3, spacing=.45)` | Lightweight visual `(C, H, W)` feature-map stack with `separate()` and `depth_order()` |
| components.spatial | `ZoomLocator(raster, r, c, kh, kw)` · `ColorbarScale(lo, hi, mode="diverging")` | Overview minimap for camera zooms and perceptual/diverging range legends |
| components.operators | `SlidingWindowSpec(in_shape, k_shape, stride=1, padding=0, dilation=1)` | Computes exact `out_shape` and `taps(out_r, out_c)` driving synchronized input/output overlays |
| components.cv | `sobel_kernels()`, `correlate2d()`, `convolve2d()`, `sample_edge_image()` | Pure NumPy CV reference ops (explicit cross-correlation vs 180°-flipped convolution) |
| design.colormaps | `map_values(arr, mode="diverging")`, `contrast_ratio(fg, bg)` | Gray/sequential/diverging RGB mapping and WCAG luminance contrast check |
| qa.narration | `narration.toml` | Optional cue sheet exporting `subtitles.srt`/`subtitles.vtt` and muxing pre-recorded audio via ffmpeg |
| qa.diagnostics | `viz inspect --motion-stats` | Informational near-still interval locator (never a pass/fail score) |
| qa.checkpoints | `checkpoint(self,"arrival",fixed={"title":title},matrix=g)` | Check projected bounds of independent groups with optional screen-fixed overlays |
| qa.motion | `sample_times({"transfer":[1,3]},4)` | Returns start, middle and end seconds. inspect builds the offline player automatically |
| design.theme | `label("Find 23",28,T.cyan,bold=True)` | Use a subject-specific palette and the verified font roles |
| design.layout | `SafeFrame(margin=.05).contains(obj)` | Static 2D frame bounds |

Study [arithmetic](../projects/attention-dot-product/scene.py), [slicing](../projects/tensor-slice/scene.py), [search](../projects/search-window/scene.py) and [tracking](../projects/render-journey/scene.py).

Legacy APIs remain for archived work. Lesson.page groups titles and caption panels. ArrayView, IndexPointer and RangeHighlight display inclusive arrays. MatrixView formats values with precision and row focus. TokenRow, FlowNode, FlowEdge, flow and CodePanel serve explicitly boxed layouts. Avoid selecting them by default for new mathematical explanations.
