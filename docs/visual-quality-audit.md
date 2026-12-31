# From finished diagrams to visible operations

Visual direction audit and approval proposal · 31 December 2026 · baseline `2acc0f7`

## 1. Executive summary

Start with **Self-Attention, 00:50–01:10**. The viewer needs to understand how one entry of a score matrix is computed. The existing film shows the answer, moves an outline across the operands, clears the board, and writes a separate equation. Reverse the order. Let a row and column supply two products, sum them, and place the result in the matrix. Keep the same cell visible into scaling.

I chose this as the main case because the request emphasizes rounded matrix cells and multiplication. I checked all three completed examples. The smoke clips are environment checks. The proposed pilot is a separate English scene. No existing scene, render, template, dependency lock or instruction file was replaced.

**Decision requested** — validate the 2D calculation first, with a separate spatial test for tensor slicing. Retain Cairo. Preserve the numerical model and existing videos as comparison baselines. Do not fund a new engine, agent service or additional general-purpose skill at this stage.

## 2. Current visual quality assessment

All three films use one Main class derived from Lesson. The timed units below are beats within those classes. Each link to generated media assumes the local workspace. Evidence files are in the [audit folder](../outputs/audit-motion/), which is ignored by Git.

| Film and source | Final | Frames decoded | Near-still time | Longest identified interval |
|---|---|---:|---:|---|
| [Self-Attention](../examples/self-attention/scene.py) | [139.97 s](../outputs/examples/self-attention/final/video.mp4) | 8,398 | 95.24 s, 68% | 64.52–68.65 s |
| [Binary Search](../examples/binary-search/scene.py) | [65 s](../outputs/examples/binary-search/final/video.mp4) | 3,900 | 52.20 s, 80% | 23.00–30.07 s |
| [Workspace Explainer](../examples/workspace-explainer/scene.py) | [109.97 s](../outputs/examples/workspace-explainer/final/video.mp4) | 6,598 | 74.43 s, 68% | 74.47–79.95 s |

**Method.** I checked SHA-256 against each technical report, decoded the actual 1080p60 streams locally, compared adjacent frames across all 18,896 frames, then examined representative images and time-ordered transition sequences. I did not watch every second in real-time playback. [Analysis script](../outputs/audit-motion/analyze.py) and interval lists for [attention](../outputs/audit-motion/self-attention.json), [search](../outputs/audit-motion/binary-search.json) and [architecture](../outputs/audit-motion/workspace-explainer.json) make the measurement reproducible on this machine.

A near-still interval lasts at least 0.75 seconds with fewer than 12 pixels per adjacent pair changing by at least 6 luma levels after downsampling to 320 × 180. Slow motion can fall below the threshold and compression can split a hold. A moving rectangle counts as movement even when the math is static. Use this to locate footage for review. Never optimize toward a target percentage. A deliberate reading pause can be the right choice.

[Open the local review player](../outputs/audit-motion/attention-review/review.html) · [19 sampled frames](../outputs/audit-motion/attention-review/contact.png) · [timestamps](../outputs/audit-motion/attention-review/report.json)

### Where correspondence breaks

![A moving outline passes from Q to the whole transposed matrix](../outputs/audit-motion/self-attention-54.2.png)

At 54.20–54.95 s the selected Q row stays in place. The outline expands to the whole key matrix. There is no reason to choose the third column yet. The output already contains the value 2.

![The matrices vanish before the isolated equation appears](../outputs/audit-motion/self-attention-59.7.png)

At 59.70–60.45 s the entire working area empties. A viewer has to reconstruct which row and column the new equation came from. This is the highest-value cut to remove.

### Before and proposed after, by beat

The proposed column describes unrendered design work. It is not evidence of an improved video. Times are rounded. Compare the [original storyboard](../examples/self-attention/storyboard.md) with the [calculation](../examples/self-attention/logic.py).

| Seconds | Composition, geometry and type today | Motion and handoff problem | Proposed action, camera and depth | Learning check |
|---|---|---|---|---|
| 0–10 | Three outlined word cards contain small vectors | A frame points to the verb, then all three vanish | Keep a fixed 2D baseline. Set “Cats chase mice” as direct type. Let each pair of coordinates settle into a row of X with its word alongside | Can viewers find the verb after the row forms? |
| 10–20 | Three equal role boxes compete with the title | Q, K, V appear disconnected from X | Hold X on the left. Branch copies along three short paths, label each projection at arrival. Keep the original verb highlighted | Show that all three use the same input |
| 20–30 | X, WQ and the completed Q share a crowded horizontal strip | Highlight moves, identity projection is invisible | Keep the camera still. Copy row 2 through the identity weights into Q. Leave its coordinates unchanged | Why does this Q equal X? |
| 30–40 | WK occupies the previous weight slot after a reset | The same selected row happens to stay [0,1], hiding the effect | Keep the grid aligned. Show row 3 changing from [1,1] to [1,2] and keep its word attached | Which key supplies the example column? |
| 40–50 | V uses the same boxed arrangement | V disappears before it is used | Show row 2 becoming [1,2], move V into a quiet side position. Transpose the indices of K into Kᵀ explicitly in plane | Distinguish values from keys |
| **50–60** | Wide cells, complete scores and a floating outline | A sweep crosses the multiplication sign without pairing inputs | Stage Q at left, Kᵀ above the output. Keep row 2, column 3 and their empty destination in view. Use a slight push only if it improves legibility | Predict the two pairs |
| **60–70** | Equation replaces both operand matrices | No visual connection to the destination | Bring copies into paired lanes, show products 0 and 2, sum and seat 2 at (2,3). Return to the wide view with the same cell visible | Explain why this entry is 2 |
| 70–80 | Two panels repeat the scores | The divisor sits between already-complete results | Introduce √2 once. Transform each score in its own slot. Give the selected cell a short exact-to-rounded derivation | Distinguish raw score 2 from scaled score 1.41 |
| 80–90 | A formula and long monospaced row sit apart | Normalization appears as a jump | Keep the selected row. Convert three logits to positive lengths, expose their shared sum, normalize against one length scale. Keep symbols outside the bars | Why do the weights sum to one? |
| 90–100 | A new A appears beside a duplicate score matrix | Row correspondence must be remembered | Reinsert the normalized row into A and process the other rows with a shorter rhythm. Fixed planar view | Locate the largest weight and its key |
| 100–110 | Token cards isolate weighted values | The three V vectors have to be recalled | Bring back the parked V. Carry each weight to its own row. Represent the scaled vectors on common 2D axes with source labels | Which vector contributes most weight? |
| 110–120 | A complete vector appears under a formula | Addition is invisible | Translate scaled vectors tip to tail without rotation or rescaling. Draw the resultant and move coordinates into Z row 2 | Reconstruct the contextual vector |
| 120–130 | Three complete matrices with repeated borders | [Outline crosses AV](../outputs/audit-motion/self-attention-124.25.png) while the result stays fixed | Pull back to aligned A, V and Z. Keep the derived row and populate the remaining rows in place | Infer Z has three rows and two columns |
| 130–140 | Centered formula and long footer introduce multi-head attention | Symbols lose contact with computed quantities | Collapse each object to its symbol in the typeset formula. End on single-head output. Use separated planes only in a subsequent head-comparison lesson | Identify what a single head returns |

### Transfer to the other films

| Beat | Current design and motion | Directed replacement and expected insight |
|---|---|---|
| Binary Search 0–6 s | Nine equal cards and a boxed question. The increasing order is implicit | Use a number row on one baseline and short index ticks. Establish sorted order and target. Keep the camera fixed for comparisons |
| 6–30 s | [The entire pointer group fades away](../outputs/audit-motion/binary-search-13.7.png). At 23–30 s the merged marker sits for seven seconds | Preserve L, M and R. Dim excluded values after comparison, move the changed bound, then recompute M. Stack coincident labels over one tick. A viewer should predict the next interval |
| 30–55 s | The second trial repeats the same cadence. A final inequality announces failure | Reopen bounds on the same row. At failure show the gap between indices 4 and 5, keeping both labels visible. Stop at an empty range |
| 55–65 s | A separate complexity statement replaces the array | Shrink a length measure under the array and leave the successive counts as evidence for logarithmic cost. Stay in 2D |
| Workspace 0–30 s | [A box moves across three cards](../outputs/audit-motion/workspace-explainer-4.png). Labels and arrows stay fixed | Use a stable dependency map. Let the request become a named project path and its files. Distinguish agent actions from Python calls through verbs and line styles |
| 30–60 s | Small code panels replace the architecture | Zoom from the active symbol into the relevant line while retaining a locator. Carry the project path into the command. Return through that same symbol |
| 60–90 s | Staging, validation and extraction are disconnected groups | Move one file along the path. Show the old final staying present until validation succeeds. Represent frames as a time strip, label the checksum at the handoff |
| 90–110 s | A straight chain describes a loop. Preview and final look alike | Route the correction back to the source, then branch to final verification. Keep a planar graph so direction and responsibility remain legible |

## 3. Reference skill analysis

Studied [awesome-skills/manim-skill at the installed revision](https://github.com/awesome-skills/manim-skill/tree/f8479fa475aace157f12a161519e4bb497a35fbf). Version 2.2.0 targets Manim CE 0.22.x. Treat the upstream material as a reference library. Keep the repository skills responsible for project conventions and quality gates.

| Area | Upstream strengths and evidence | Local extension worth building |
|---|---|---|
| Storytelling | visual-direction.md starts with the viewer's question and visible action | Put a prediction and its visual proof in each storyboard beat |
| Choreography | animation-recipes.md and merge_step.py give transfers, motion lanes and cause before response | Reserve operand and result lanes with tested bounds |
| Continuous transformations | circle_to_wave.py derives geometry from shared state and clears updaters | Keep a row or value live across changes of representation |
| Matrix math | mobjects.md and animations.md give semantic grouping and formula mapping | Index-aware row, column, transpose and arithmetic traces backed by NumPy |
| 3D | advanced.md and exploded_layers.py establish a stack, separate it, then reveal depth | Bind actual tensor indices to planes and test projection at multiple angles |
| Camera | local_linearity.py changes scale around a point and returns to context | Require a named anchor, readable end pose and reason to move |
| Identity | animations.md distinguishes the live owner after each transform | Map source index, display copy and destination explicitly even with equal numbers |
| Typography | mobjects.md covers glyphs, width scaling and numeric precision | English defaults, font preflight and minimum intended viewing size |
| Spacing | aesthetic-refinement.md checks extreme states and paths | Test longest values and the space occupied during transfer |
| Timing | motion_timing.py separates a measured clock from easing | Mark exact simulation time and explanatory animation time separately |
| Inspection | scripts/video_inspection.py uses presentation times, transition neighborhoods and a review player | Feed storyboard events to the helper, retain local checksums, decode and duration checks |
| Refinement | aesthetic-refinement.md and docs/evaluations pair versions for comparison | Save matched moments, rationale and unresolved problems per local artifact |

I inspected the [skill](https://github.com/awesome-skills/manim-skill/blob/f8479fa475aace157f12a161519e4bb497a35fbf/SKILL.md), all six requested reference documents, selected runnable examples, both scripts and validation tests. smoke.py discovers scene classes, renders selected examples and records technical evidence. Its tests cover stable identity, camera configuration, physical relationships, irregular timestamps and unavailable samples. I ran the reviewed exploded-layer example and video_inspection.py against the existing final. The latter produced a local player and 19 timestamped samples, with a PyAV deprecation warning. Its generated status correctly leaves aesthetic approval to the reviewer. I did not run the entire upstream smoke suite.

## 4. Skill installation status

- Codex CLI 0.180.0-alpha.5.1 is running inside an Antigravity IDE server extension on WSL2. The active assistant is Codex. Python 3.12.16, Manim CE 0.22.1, Cairo 1.18.6, Pango 1.58.3, TeX, dvisvgm, FFmpeg, ffprobe, Noto Sans and DejaVu Sans Mono were already available. No renderer or dependencies were installed.
- The upstream skill was absent. The official installer downloaded the complete repository to `~/.agents/skills/manim`, matching its declared skill name. All 199 tracked files matched the pinned checkout, excluding Git internals. Upstream license and originals are intact.
- [Codex](https://developers.openai.com/codex/skills/) app-server returned the enabled user skill and four enabled project skills after a forced skills/list refresh. I opened SKILL.md through the returned path. See the [discovery record](../outputs/audit-motion/discovery.json). Invoke `$manim` on the next turn.
- Added user skill links at `~/.claude/skills/manim` and `~/.gemini/config/skills/manim` to the shared copy. Both resolve to the same readable manifest. [Claude Code](https://code.claude.com/docs/en/skills) and [Antigravity](https://antigravity.google/docs/skills) have documented user discovery locations. Native activation in those clients remains unverified. No existing settings or skill files changed.
- This is a user-local installation. Fresh clones still need the reference installed. The current test explicitly expects four project skills. User scope keeps the project schema stable. All 17 workspace tests passed after installation, with one pydub deprecation warning.

## 5. Identified design problems

1. **The composition is rebuilt too often.** [Lesson.page](../src/vizworkspace/components/common/__init__.py#L68) removes the previous groups, assembles a new heading, body and caption, then moves a rectangle between targets. A ten-second budget governs both a simple label and a dense calculation. This explains the repeated resets across 14 attention beats and 11 architecture beats.
2. **Shape implies an interface.** [MatrixView](../src/vizworkspace/components/math/__init__.py#L7) wraps each value in a 1.18 × 0.60 panel with radius 0.07 and spacing 0.05. Each cell is nearly twice as wide as tall. TokenRow reuses FlowNode and the caption spans a full panel. Equal weight for background, controls and data weakens the focal point.
3. **Object identity lives in code but disappears on screen.** attention() is a sound numerical source. Scene labels, intermediate literals and final results are composed separately. Repeated 0s and 1s cannot safely be matched by glyph alone. Binary Search computes a trace but recreates pointer groups at each step.
4. **The title, rule and footer claim the frame throughout.** In the mathematical close-up they leave less room for aligned operands. The type helper silently shrinks long lines. Plan for full numeric width and split long lines before reducing type.
5. **Current checks miss the decisive moment.** Lesson records its checkpoint before the travelling outline. [layout.audit](../src/vizworkspace/qa/layout.py) compares peer groups, not moving contents or camera projection. A clean report cannot identify lost correspondence at the cut.
6. **The workflow still teaches the old defaults.** AGENTS.md and the template specify Vietnamese. The starter scene, planner and catalog encourage pages. Change these together after pilot approval. Preserve the archived Vietnamese examples and their test coverage.

## 6. Proposed visual direction

Give the calculation the largest uninterrupted region of the screen. In the matrix pilot use a quiet dark field, light mathematical text, cool query terms, warm key terms and a bright neutral result. Reserve one accent for the current input pair. Labels and position must explain roles in grayscale. Other subjects may use a light field, different type and different accents.

Use equal square **slots** with aligned centers and an outer bracket. Draw no individual border by default. Use a sharp square fill or a light row wash when selection needs contrast. Set square pitch from the widest expected entry plus breathing room. Use decimal alignment and equal precision where comparisons require it. Keep matrix operators on the mathematical centerline. A cell is a value with a stable address, independent of any surrounding lines.

| Role | Starting Manim font size at a standard 16:9 frame | Placement |
|---|---:|---|
| Primary title | 40–46 | Opening only, yield space to the calculation |
| Section heading | 30–34 | Short question near the relevant region |
| Mathematical label | 28–36 | Aligned with its operand or axis |
| Object annotation | 24–28 | Anchored just outside the movement path |
| Secondary text | 20–24 | Optional explanation away from dense numbers |

These are starting sizes. Inspect at 1080p and 360-pixel width. Verify installed fonts and glyphs, including transposes, minus signs and subscripts. Use MathTex for expressions, Pango for English prose. If an essential number is too small, show fewer objects or change the shot.

The [3Blue1Brown lesson on matrix composition](https://www.3blue1brown.com/lessons/matrix-multiplication) illustrates how tracking an object through changes of representation can explain an operation. Here the tracked object is an indexed contribution to a dot product. Treat attention scores as pairwise similarities. Do not imply a geometric rotation or a composition of spatial maps. [Motion Canvas tweening](https://motioncanvas.io/docs/tweening/) informs interpolation choices, and the [Blender camera guide](https://docs.blender.org/manual/en/3.0/render/cameras.html) informs the choice between comparison and perspective. No external visual assets are needed.

## 7. Motion design guidelines

Require seven storyboard fields per beat — starting state, trigger, affected objects, path or change, visible intermediate, resulting state, viewer takeaway. In the same row mark the visual anchor, camera pose, timing, and review timestamps. Sketch the opening, highest-density state and arrival before writing animation code.

- Keep the original when an operand is reused. Animate its copy into the calculation. Move the original when its role transfers. Retain the live owner after Transform and register the new owner after ReplacementTransform. Use matching transforms only for unambiguous parts.
- Key repeated values by source, row and column. Derive paths from layout anchors. Use separated lanes for corresponding factors. Curve a path only to avoid a collision or preserve correspondence. Keep labels attached throughout.
- Start with 0.6–1.0 seconds for a short transfer and 0.1–0.2 seconds between related arrivals. Slow the first example enough to predict the sum. Compress the repetition after the relationship is established. Reading time follows content density.
- Use smooth starts and stops for attention shifts. Interpolate true trajectories with a linear simulation clock and a shared tracker. Recompute dependent geometry from the same value. Clear updaters at handoff. Never animate a discrete index through false numeric values. A travelling numeral is a copy, not an interpolated arithmetic answer.
- Use fades for unrelated context or cleanup after a successful handoff. Avoid moving the camera during pairing. A push-in is justified only if the location remains identifiable. Save the overview pose, frame a named anchor, return to it, and compare with a fixed-camera take.

## 8. 3D and spatial visualization strategy

I ran the unchanged [ExplodedLayers example](https://github.com/awesome-skills/manim-skill/blob/f8479fa475aace157f12a161519e4bb497a35fbf/examples/exploded_layers.py) with both backends in separate output folders. The test separates three opaque prisms along z, keeps text fixed, rotates the view and reassembles the stack. An initial unsupported CLI flag was removed. Both successful tests used `--format mp4`.

| Local smoke test | Cairo | OpenGL |
|---|---|---|
| Decoded output | [MP4](../outputs/audit-motion/cairo.mp4), 230 frames, 854×480, 15 fps | [MP4](../outputs/audit-motion/opengl.mp4), same dimensions and count |
| Approximate single-run wall time | 7 s | 11 s |
| Composition | [Frame sequence](../outputs/audit-motion/cairo-check.png) shows solid faces, stable legend, clear gaps | [Frame sequence](../outputs/audit-motion/opengl-check.png) shows rear edges through nominally opaque surfaces, different background and type weight |
| Camera and shading | Readable faces before and after orbit | Orbit and labels render, apparent depth ordering needs investigation |
| Adoption | Keep current release renderer | Opt-in experiment for a demonstrated need |

![Cairo comparison](../outputs/audit-motion/cairo-check.png)
![OpenGL comparison](../outputs/audit-motion/opengl-check.png)

One WSL2 run per backend cannot establish a general speed or stability advantage. Hardware acceleration, alpha blending, curved surfaces, lighting parity, headless Linux CI and other OS drivers remain unverified. Before expanding OpenGL support, repeat with a lit sphere and a parametric surface, crossing opaque planes, an alpha overlap and a fixed legend. Inspect silhouettes, tessellation, depth order and text. Record actual GL device and run three comparable timed trials. A renderer change must solve a specific problem without losing correctness or portability.

**Dimensional choices.** Keep dot products and search bounds planar. For a tensor with shape (2,3,4), establish a 3×4 sheet front-on, reveal a second indexed sheet from an oblique view, separate sheets along the first axis, select a slice and return it front-on. A rigid translation preserves dimensions. Keep plane and row labels distinct. Show a permutation by changing axis order with a verified index mapping. Show reshape by preserving flattened order, not by rotating the array. Use a volume only if all axes matter.

Use [ThreeDScene](https://docs.manim.community/en/stable/reference/manim.scene.three_d_scene.ThreeDScene.html), ThreeDAxes when axes matter, Prisms for regular blocks and Surface for continuous geometry. A small orbit should expose hidden depth, then settle. Fixed-in-frame legends name stable roles. Projected anchors identify moving objects. Inspect separation, nearest approach, occlusion and restored scale. Avoid ambient rotation during reading. Keep screen annotations outside the projected silhouette.

## 9. Proposed architecture changes

| Boundary | Minimal change after approval | Keep |
|---|---|---|
| Agent instructions | Specify English for all new deliverables and prompts unless explicitly overridden. Route general Manim craft to the installed manim skill, with pinned upstream links if unavailable | IDE orchestrates, four local skills, shared discovery |
| Planner and templates | Add the seven fields, shot continuity, camera intent, type budget and timed checks. Set new project language to en and replace the page-based starter with a continuous transfer | TOML metadata, Markdown, one project per video |
| manim-animation | Add short references for index correspondence, shot transitions and spatial decisions. Link to upstream examples instead of copying recipes | Existing scene runner and public CE APIs |
| Components | Prototype an addressable grid inside the pilot. Promote tested cell(i,j), row(i), column(j), anchors and selection overlays after validation. Retain legacy MatrixView for reproducibility | Theme roles, label helper, explicit color parameters, optional legacy panels |
| Motion and camera | Separate the numerical event trace from on-screen groups. Add paired transfer, accumulation and return-to-context helpers only after reuse is clear | Pure NumPy logic, project-specific choreography |
| Rendering | Keep Cairo default. A separate diagnostic invocation can compare renderers in distinct cache paths. No global config switch | uv lock, logs, failure-safe output replacement |
| visual-qa and CLI | Use semantic timestamp neighborhoods, source and movie hashes, player links and camera-aware checkpoint records. Delegate optional interactive sampling to upstream video_inspection.py when present | Existing ffprobe, full decode, PNG fallback and independent content review |
| Tests and docs | Verify repeated entries, split/merge identity, shape and transpose, collision checks, motion timing and clean clone fallback. Update English catalog, workflow, QA and onboarding | Archived projects, prior reviews, multilingual rendering support |

Keep installation optional for a clean clone. Never auto-run unreviewed helper code. A local skill path belongs in discovery, not in Python source. The existing render fingerprint includes all of src. Freeze comparison evidence before modifying shared modules so a later stale-check cannot be mistaken for a failed historical render.

## 10. Implementation roadmap

| Phase and priority | Work and dependencies | Evidence and exit |
|---|---|---|
| 0 · completed | Identify environment, inspect upstream, install pinned skill, refresh Codex | Enabled entry, accessible references, unchanged original skills |
| 1 · completed | Read original source, decode all three films, sample movement and map issues | Baseline hashes, timing lists, transition strips, beat analysis |
| 2 · completed for review | Study craft references, test the same spatial example on both backends | Design proposal and two diagnostic clips |
| 3 · proposed P0 | After review, freeze originals and prepare a pilot-only English motion storyboard, numerical trace and review targets | Each important state has a cause, path, predicted result and sample time |
| 4 · proposed P0 | Block the pilot with existing tooling. Validate geometry and identity before color or camera work | Static key poses at full and small size. Unit tests validate every term and destination |
| 5 · pilot P0/P1 | Animate one derivation, preview, inspect, revise, render final and inspect again | Side-by-side evidence and decision on camera. No shared API migration until pilot passes |
| 6 · adoption P0/P1 | Update English defaults and four existing skills. Extract proven grid and choreography helpers. Test a second use in AV or search. Add optional tensor plane study | New project starts in English. Components documented and tested in two contexts, original examples retained |
| 7 · validation P1 | Check fresh discovery and fallback, full decode, local tests, Linux CI where available and native IDE activation where installed | Separate technical, visual, motion and content verdicts with hashes, test logs and unresolved items |
| Later · P2 | Only for a concrete question, evaluate curved surfaces, advanced camera rigs, OpenGL optimizations or another engine | Comparative evidence of a learning or performance benefit before adoption |

The review boundary is here. No pilot implementation, shared refactor or replacement of the existing videos is part of this audit.

## 11. Pilot scene recommendation

**Which two products create this score?** Use the original [50–70 s segment](../outputs/examples/self-attention/final/video.mp4#t=50,70), [scene](../examples/self-attention/scene.py#L66) and [numerical model](../examples/self-attention/logic.py). Create a separate project named `projects/attention-dot-product` after review. Target 20–24 seconds, English text, no audio dependency. The audience knows vector multiplication. The goal is to predict both the value and its destination.

| Pilot time | Operation and affected geometry | Intermediate and end state | Intended insight |
|---|---|---|---|
| 0–3 s | Establish Q left, Kᵀ above, blank 3×3 score positions at their intersection | Row 2 and column 3 gain source labels. Mark the empty landing slot with guides | The two indices select one answer |
| 3–7 s | Copy [0,1] from the second query and [1,2] from the third key into two aligned lanes | Pair 0 with 1 and 1 with 2. The original operands remain readable | Match by feature index |
| 7–11 s | Write multiplication signs, then replace each pair with its computed contribution | 0×1 becomes 0. 1×2 becomes 2. Keep both contributions visible | Zero contributes nothing even when the other factor is nonzero |
| 11–15 s | Bring the terms together around a plus sign | Hold 0 + 2, then expose the sum 2. Transport it to row 2, column 3 | The answer belongs to that intersection |
| 15–19 s | Repeat on a neighboring column in less time | Column 2 uses [0,1] and yields 1. Preserve the first result | Changing the key changes the output column |
| 19–22 s | Complete the selected row and reveal the next operation | Show [1,1,2]. Carry the 2 into 2/√2 ≈ 1.41. Keep a clear label for the scaled representation | The raw score precedes normalization |

Use one-based mathematical labels and zero-based source indices. The third key is K[2,:], or Kᵀ[:,2]. The selected output is scores[1,2]. Use stable IDs even for repeated 1s. Keep full precision in the model. Never show scaled values as probabilities. Begin with a fixed view. Compare a small push-in only if the initial composition cannot keep both factors legible.

**Review package after implementation.** Preserve the original revision and MP4, revised scene, storyboard and trace, preview and final, matched before/after strips at selection, multiplication, arrival and scaling, a real-time motion review, issue log and SHA-256 manifest. Compare by operation rather than identical timestamps. Where the old shot omitted an intermediate, show the original jump beside the new explanation.

## 12. Acceptance criteria

- **Meaning.** A reviewer can identify the selected row, column, two products and landing cell before reading a summary. All nine scores match the reference calculation. An additional asymmetric fixture catches accidental transpose and indexing errors.
- **Continuity.** Source values remain visible while copied. No premature result, ambiguous copy, empty-board cut, value teleportation or crossing through a stationary label. Rating is based on named moments and reasons.
- **Geometry and type.** Equal row and column pitch. Sharp selection geometry without rounded cards. No silent shrinking below legibility. English labels remain clear at the intended display width. Color is redundant with location and text.
- **Camera and depth.** View changes reveal something otherwise hidden. Establish the frame and restore the anchor. For the separate 3D test, all slice identities, dimensions and projected annotations remain correct before, during and after movement.
- **Technical QA.** Run viz check, preview and inspect. Check the opening, departure, midpoint, arrival, maximum density, each camera extreme and closing frame. Watch the actual MP4 at normal speed, then replay contested transitions slowly. Fix the largest issue and repeat. A missing playback review stays unverified.
- **Final QA.** Render 1920×1080 at 60 fps and repeat inspection against that exact hash. Verify decode, duration, stream metadata and content independently. Record before/after frames and why the revision helped. Use no aggregate beauty score.
- **Adoption.** Run Ruff, formatting checks, pytest, a clean project smoke render and skill discovery. Check an English request from a fresh session in each available IDE. Record structural compatibility separately from runtime confirmation. Keep legacy outputs accessible throughout.
