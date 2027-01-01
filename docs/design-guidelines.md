# Directing an explanation

Begin with what a viewer should predict. Draw the first pose, the most crowded intermediate and the arrival. Write how each object changes and why. A stable reference such as an axis, row, word or file path should survive every important cut. Preserve a reading pause after a consequence.

## Geometry and type

Use direct geometry and negative space. Default to flat type, aligned values, sharp square slots and a single intentional focus. Use rounded containers only for a literal subject or deliberate framing. Reserve 5% safe margins for essential content. Use shape and labels alongside color. The default `CLASSIC_3B1B` theme (`design.theme.T`) uses a pure `#000000` canvas, semantic hues (`blue`/`cyan` encoder & input, `purple` bottleneck & context, `amber` decoder & transfer, `green` skip & verified overlap, `yellow` spotlight, `red` error/warning), and the global `Strokes` (`S`) scale (`hairline=0.8`, `thin=1.2`, `normal=1.8`, `connector=2.6`, `emphasis=3.2`, `halo=8.0`). Switch to `MIDNIGHT_THEME` via `VIZ_THEME=midnight` when comparing legacy scenes.

Start with `TS` (`TypeScale`) defaults: 38 for a brief title, 28 for a section question, 36 for math labels, 22 for body copy, 20 for captions, 19 for labels and 16 for micro tags. `design.theme` registers installed `Latin Modern Roman` and `Latin Modern Mono` OpenType faces automatically via ManimPango so `Text` matches `MathTex` Computer Modern (with fallback to `STIXGeneral` / `Noto Serif` / `DejaVu Sans Mono`). Reserve `mono=True` strictly for literal code, array indices, or config identifiers — never general titles, badges, or prose notes. Verify fonts with `viz doctor`. Use `tex()` / `MathTex` for formulas. Check at 360 pixels wide as well as the target resolution. Split dense expressions before shrinking text.

## Timing and camera

A first transfer can take 0.6–1.2 seconds. Stagger related arrivals by roughly 0.1–0.2 seconds. Accelerate repetition after the relationship is clear. Preserve physical time with a linear clock and derive dependent geometry from the same parameter. Ease intentional changes of attention. Avoid overshoot in measured quantities. Never manufacture intermediate numbers to smooth an integer operation.

Keep inputs while moving copies. Use a transform when the same item changes form. Match terms by meaning rather than glyph identity. Route through reserved space. Fades suit cleanup after a handoff. Preserve reading order during the movement.

Choose a fixed view for pairwise arithmetic. Pan or zoom for a named local question, then restore the overview. Use depth to expose a hidden dimension. In `ThreeDScene`, drive camera moves with `choreography.camera.CameraRig`, register upcoming HUD overlays with `rig.prepare_fixed(...)` (so they never flash at `t=0`), and pair quiet procedural cues (`media.sfx.cue` / `ambient_bed`) with major transitions (`whoosh`, `tick`, `chime`, `pulse`, `resolve`). Review [matrix choreography](../.agents/skills/manim-animation/references/matrices.md) and [spatial direction](../.agents/skills/manim-animation/references/spatial.md) only as needed.

## Heatmaps and image operators

Keep one numeric range across linked rasters, patches and legends. Name any deliberate per-channel rescaling. For signed values, center the palette at zero and include symbols or labels. Distinguish uncomputed cells, measured zeros, padding and hidden values by geometry. Advance the window and the revealed cell on one discrete clock. Use a footprint outline plus tap markers for dilation. Check captions against the entire layout at playback size.
