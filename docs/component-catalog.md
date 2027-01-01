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
| design.colormaps | `map_labels(mask)` · `blend_overlay(rgb, mask, alpha=.45)` | Categorical label palette and alpha-blended segmentation masks |
| components.operators | `SlidingWindow3DSpec(in_dhw, k_dhw, stride=1, padding=0)` · `TransposeWindowSpec(in_shape, k_shape, stride=2)` | Exact 3D `(D, H, W)` tap mapping and transposed-conv scatter/overlap counts |
| domains.cv.medical | `window_hu(arr, "abdomen")` · `extract_multiplanar(vol, z, y, x)` · `load_ct_sample()` | CT Hounsfield Unit windowing, axial/coronal/sagittal slicing, deterministic phantom, real bundle loader |
| domains.cv.layers | `correlate3d` · `convolve3d` · `conv3d_multi` · `max_pool3d` · `conv_transpose3d` · `trilinear_upsample3d` · `center_crop_nd` · `concat_channels` · `conv1x1_3d` | Pure NumPy 3D CNN / U-Net reference ops (`correlate3d` matches PyTorch `Conv3d` with no flip) |
| domains.cv.metrics | `dice_score` · `iou_score` · `soft_dice_loss` · `confusion_regions` · `contour_mask` · `class_balance` | Segmentation overlap metrics, losses, TP/FP/FN region maps, and inner boundary extraction |
| components.spatial | `VolumeSliceStack(vol, slice_indices=...)` · `VoxelGrid3D((5,5,5))` | Cairo-safe 3D stacked CT slices with wireframe bounds and fast isometric 2D-vector voxel cubes |
| components.spatial | `SegmentationOverlay(img, mask, contour=True)` · `ErrorMapView(img, pred, gt)` · `SplitCompareRaster(left, right)` | Discrete overlay masks, TP/FP/FN error maps, and animated split-curtain comparisons |
| components.spatial | `TensorBlock(w, h, d, title="C=32")` · `UNetDiagram(stages, bottleneck)` | PlotNeuralNet-style isometric 2D-vector tensor cuboids and symmetric Encoder–Decoder layouts |
| choreography.network | `route_skip_arc(src, dst, glow=True)` · `copy_along_skip(src, dst)` · `expand_feature_map(src, dst)` | Skip-connection paths (with optional optical halo), copy-preserving transfers, and upsampling morphs |
| choreography.camera | `CameraRig(scene, FRONT)` · `HERO_ISO` · `ELEVATED_HERO` · `rig.prepare_fixed(...)` | Smooth `ThreeDScene` camera poses, ambient drift, depth-order refresh, and non-flashing HUD registration |
| choreography.effects | `hud_header(...)` · `MeterBar(...)` · `glow_stroke(...)` · `passing_pulse(...)` · `subtle_floor_grid(...)` | Unified 3B1B-style serif headers, smooth gauges, optical bloom halos, flow pulses, and 3D reference grids |
| components.spatial | `PrismBlock3D(...)` · `UNet3D(stages, bottleneck)` · `net.rebuild_paths()` | True 3D volumetric tensor slabs and symmetric U-Net architectures for `ThreeDScene` |
| design.theme | `T` (`CLASSIC_3B1B`), `S` (`Strokes`), `TS` (`TypeScale`), `apply_theme(scene)`, `label(...)`, `tex(...)` | Pure-Python global palette, border hierarchy, stroke scale, and automatic `Latin Modern Roman`/`Mono` registration |
| media.sfx | `cue(scene, "chime")` · `ambient_bed(scene, 30.0)` · `generate_cue("whoosh")` | Deterministic 48 kHz procedural sound-design cues (`tick`, `pop`, `whoosh`, `pulse`, `chime`, `resolve`, `ambient_pad`) |
| media.assemble | `viz assemble series.toml --profile preview` | Concatenate verified segment MP4s, shift SRT/VTT subtitles, emit `chapters.txt` and hash manifest |
| qa.latex | `sanitize_latex(expr)` · `validate_latex(expr)` · `check_project_latex(root)` | Pure-Python LaTeX normalizer and static safety/delimiter validator invoked by `viz check` |
| core.timing | `resolve_beats([Beat(...)], fps=60)` · `suggest_cue_durations(spec, audio_durations)` | Frame-quantized deterministic timeline, audio-duration expansion, lock checks, and timing hash |
| design.timing | `MICRO` · `FAST` · `HIGHLIGHT` · `REVEAL` · `STEP` · `SLOW` · `HOLD` · `HOLD_LONG` | Shared animation duration tokens across scenes and choreography presets |
| choreography.effects | `fade_slide_in` · `pop_in` · `elastic_scale` · `typewriter_reveal` · `focus_pulse` | Cairo-safe, mathematically clean motion presets (no string-template injection) |
| core.bundle | `viz bundle projects/<id> [--include-outputs]` | Export portable `.viz.zip` archive with `bundle.json` SHA-256 file manifest |
| core.lesson_notes | `viz notes projects/<id>` | Deterministic Markdown lesson-note export from `project.toml`, `storyboard.md`, `narration.toml`, and `research.md` |
| qa.diff | `viz diff projects/<id> [--prev [PROFILE] \| --from A --to B \| --from-dir D1 --to-dir D2] [--markdown]` | Compare manifests, durations, formats, motion intervals, and narration cues across profiles or `.prev` snapshots |
| core.pdf_draft | `viz pdf-draft slides.pdf [--title TITLE]` | Extract headings, bullets, and equation hints via `pdftotext` into a draft `storyboard.md` |

Study [arithmetic](../projects/attention-dot-product/scene.py), [slicing](../projects/tensor-slice/scene.py), [search](../projects/search-window/scene.py) and [tracking](../projects/render-journey/scene.py).

Legacy APIs remain for archived work. Lesson.page groups titles and caption panels. ArrayView, IndexPointer and RangeHighlight display inclusive arrays. MatrixView formats values with precision and row focus. TokenRow, FlowNode, FlowEdge, flow and CodePanel serve explicitly boxed layouts. Avoid selecting them by default for new mathematical explanations.

## Working with image data

```python
from vizworkspace.components.math.grid import numeric_grid
from vizworkspace.components.spatial import ImageRaster, RasterStack, ColorbarScale
from vizworkspace.components.operators import SlidingWindowSpec
from vizworkspace.choreography.transfers import carry, outline
from vizworkspace.design.scales import ColorScale

scale = ColorScale(-8, 8, "diverging")
image = ImageRaster(values, pitch=0.65, color_scale=scale)
legend = ColorbarScale(scale)
patch = image.extract_numeric_patch(0, 0, 2, 2, size=20)
spec = SlidingWindowSpec(values.shape, (2, 2), stride=2)
frame = image.patch_frame(*spec.origin(0, 0), *spec.effective_shape)
out = numeric_grid([[4]], pitch=1)
selection = outline(patch, [(0, 0), (0, 1)])
transfer = carry(patch.cell(0, 0), out.cell(0, 0))
stack = RasterStack(chw, color_scale=scale)
```

- `spec.slices(r,c)` addresses a padded array. `origin` and `taps` use original coordinates. A dilated window has gaps inside its footprint. Use `allow_padding=True` only for intentionally extended outlines.
- Scalar arrays use resolved bounds with clipping. Constant linear data maps to the lower endpoint. Signed zero maps to the neutral center. RGB accepts HWC floats in [0,1] or integers in [0,255]. A CHW stack uses global bounds unless `per_channel=True` is selected.
- `update_values` prepares an image target with unchanged state. `set_values` commits immediately. Play `image.reveal_values(values)` to commit on arrival. A locator is a snapshot. Rebuild it after replacing data. Keep scalar ranges fixed when comparing values.
- Pixel overlays support upright translation and uniform scaling. `depth_order(eye, look_at)` returns indices along a viewing direction for separated planes. Add planes in that order. Test actual camera angles and occlusion. This helper does not resolve intersecting surfaces.
