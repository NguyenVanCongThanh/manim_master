"""Check a pixel at the overlap of two raster planes in the Cairo camera."""

import numpy as np
import pytest
from manim import ThreeDScene, tempconfig

from vizworkspace.components.spatial import RasterStack


@pytest.mark.parametrize("phi,front", [(0.37, 0), (np.pi - 0.37, 1)])
def test_off_axis_planes(tmp_path, phi, front):
    with tempconfig(
        {"media_dir": str(tmp_path), "pixel_width": 426, "pixel_height": 240, "renderer": "cairo"}
    ):
        scene = ThreeDScene()
        scene.set_camera_orientation(phi=phi, theta=-np.pi / 2)
        stack = RasterStack(
            np.stack([np.ones((4, 4)), np.zeros((4, 4))]), colormap="gray", pitch=0.7
        )
        eye = 10 * np.array([0, -np.sin(phi), np.cos(phi)])
        order = stack.depth_order(eye, look_at=np.zeros(3))
        assert order[-1] == front
        camera = scene.camera
        camera.reset()
        camera.capture_mobjects([stack[i] for i in order])
        center = np.asarray(camera.get_image())[120, 213, :3]
        assert np.all(center > 240) if front == 0 else np.all(center < 15)
