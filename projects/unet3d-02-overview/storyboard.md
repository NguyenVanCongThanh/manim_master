# Storyboard: The 3D U-Net Blueprint

- **Audience & Goal:** Learners who know basic 2D CNNs. Question: *How does one network capture global 3D organ context AND pinpoint exact voxel boundaries?*
- **Visual System:** 3Blue1Brown-inspired `CLASSIC_3B1B` theme (`#000000` canvas, unified `Latin Modern Roman` + `MathTex`, global `Strokes` scale, semantic hues: Blue = encoder, Purple = bottleneck, Amber = decoder, Green = skip copy/concat).
- **Audio Design:** Minimal procedural harmonic bed (`ambient_pad` at `-26 dB`) plus crisp `pop`, `whoosh`, `tick`, `chime`, `pulse`, and `resolve` cues anchored to state transitions.
- **Camera Choreography (`ThreeDScene` + `CameraRig`):**
  1. `0.0–4.6 s` **Front silhouette (`FRONT`):** Symmetric U-shaped slabs enter in reading order; opening question appears.
  2. `4.6–8.2 s` **3D Depth reveal (`HERO_ISO`):** Smooth camera tilt with `whoosh` exposes true 3D thickness (`X = channels`, `Y = height`, `Z = depth`) against a subtle reference grid.
  3. `8.2–15.2 s` **Encoder sweep:** Camera tracks and zooms along the left wing; glowing pulses travel down `down_paths`; *Where* drops while *What* rises; `MathTex` stage tag updates cleanly.
  4. `15.2–18.8 s` **Bottleneck hold:** Close angled focus on `C = 256 (2×8×8)` with soft harmonic `chime`.
  5. `18.8–24.4 s` **Decoder sweep:** Camera sweeps up the right wing as amber pulses flow through `up_paths`, raising the lost-edge question.
  6. `24.4–32.0 s` **3D Skip reveal (`ELEVATED_HERO` + drift):** Meters clear *before* the skip caption enters (zero overlap). Camera pulls back, green haloed 3D skip arcs bridge across the U, copies travel from encoder to decoder concat slots while encoders stay intact, concluding with a gentle ambient orbit.
