# Spatial direction

Use depth when removing it would hide a dimension, orientation or occlusion. Sketch a front view, a reveal and a return pose. Keep annotation size stable with fixed-in-frame labels. Separate plane centers while preserving pitch. If a plane obscures another, inspect draw order under Cairo before adding transparency.

Plan the camera around a named anchor. Show a familiar reference before zooming. Move unrelated text out of view before it clips. Save and restore the original frame for MovingCameraScene. With ThreeDScene, record the original angles, center and zoom explicitly. Keep rotation still while numbers must be read.

Use checkpoint(scene, name, fixed=..., **world) at off-axis extrema. Group intentional overlays together. Review projected gaps and hidden edges in actual video. See [the slice](../../../../projects/tensor-slice/scene.py) and [the probe close-up](../../../../projects/render-journey/scene.py).
