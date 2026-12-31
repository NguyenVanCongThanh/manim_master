# Choosing a renderer

Use Manim Community Edition 0.22.1 and Cairo for the supported MP4 workflow. Stay in 2D for quantitative comparisons and planar computation. Use MovingCameraScene to inspect a detail in context and ThreeDScene to expose an actual spatial relationship.

The archived local comparison (`docs/visual-quality-audit.md` at Git revision `ea8d445`) found inconsistent rear edges in an OpenGL test. Treat OpenGL as an isolated experiment with its own output directory. Inspect occlusion, curved surfaces, transparent intersections, fixed text, repeatability and playback on the intended hardware before considering a default change.

Evaluate Three.js only for interactive web delivery, Motion Canvas for TypeScript motion editing, Remotion for React interfaces with licensing review, and Blender for detailed materials or physical simulation. For specialized charts consider Matplotlib or Plotly. These require separate implementations. Preserve project metadata, evidence, review and output conventions.
