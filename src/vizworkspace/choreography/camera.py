"""Reusable 3D camera choreography rig for Manim CE `ThreeDScene`."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from manim import DEGREES, ORIGIN, smooth


@dataclass(frozen=True)
class CameraPose:
    """Explicit spherical camera pose (angles in degrees for readability)."""

    phi_deg: float = 90.0
    theta_deg: float = -90.0
    gamma_deg: float = 0.0
    zoom: float = 1.0
    frame_center: tuple[float, float, float] = (0.0, 0.0, 0.0)

    def eye_vector(self, radius: float = 12.0) -> np.ndarray:
        phi = self.phi_deg * DEGREES
        theta = self.theta_deg * DEGREES
        target = np.asarray(self.frame_center, dtype=float)
        offset = np.array(
            [
                radius * np.sin(phi) * np.cos(theta),
                radius * np.sin(phi) * np.sin(theta),
                radius * np.cos(phi),
            ],
            dtype=float,
        )
        return target + offset


FRONT = CameraPose(phi_deg=0.0, theta_deg=-90.0, zoom=1.0)
HERO_ISO = CameraPose(phi_deg=38.0, theta_deg=-72.0, zoom=0.90)
ELEVATED_HERO = CameraPose(phi_deg=44.0, theta_deg=-66.0, zoom=0.86)
SIDE_DEPTH = CameraPose(phi_deg=56.0, theta_deg=-42.0, zoom=0.92)
TOP_DOWN = CameraPose(phi_deg=18.0, theta_deg=-90.0, zoom=0.92)


class CameraRig:
    """Orchestrates smooth, named 3D camera moves, ambient drift, and HUD layers."""

    def __init__(self, scene, initial: CameraPose = FRONT):
        self.scene = scene
        self.current = initial
        self.set_pose(initial)

    def set_pose(self, pose: CameraPose) -> CameraPose:
        self.scene.set_camera_orientation(
            phi=pose.phi_deg * DEGREES,
            theta=pose.theta_deg * DEGREES,
            gamma=pose.gamma_deg * DEGREES,
            zoom=pose.zoom,
            frame_center=np.asarray(pose.frame_center, dtype=float),
        )
        self.current = pose
        return pose

    def move_to(
        self,
        pose: CameraPose,
        *,
        run_time: float = 1.8,
        rate_func=smooth,
        added_anims=None,
        sfx_whoosh: bool = False,
        whoosh_gain: float = -22.0,
    ) -> CameraPose:
        if sfx_whoosh:
            from vizworkspace.media.sfx import cue

            cue(self.scene, "whoosh", gain=whoosh_gain, duration=min(1.6, max(0.5, run_time)))
        self.scene.move_camera(
            phi=pose.phi_deg * DEGREES,
            theta=pose.theta_deg * DEGREES,
            gamma=pose.gamma_deg * DEGREES,
            zoom=pose.zoom,
            frame_center=np.asarray(pose.frame_center, dtype=float),
            added_anims=added_anims or [],
            run_time=run_time,
            rate_func=rate_func,
        )
        self.current = pose
        return pose

    def orbit(
        self,
        *,
        delta_theta: float = 0.0,
        delta_phi: float = 0.0,
        zoom: float | None = None,
        frame_center: tuple[float, float, float] | None = None,
        run_time: float = 2.0,
        added_anims=None,
    ) -> CameraPose:
        target = CameraPose(
            phi_deg=self.current.phi_deg + delta_phi,
            theta_deg=self.current.theta_deg + delta_theta,
            gamma_deg=self.current.gamma_deg,
            zoom=self.current.zoom if zoom is None else zoom,
            frame_center=self.current.frame_center if frame_center is None else frame_center,
        )
        return self.move_to(target, run_time=run_time, added_anims=added_anims)

    def begin_drift(self, rate: float = 0.08, *, about: str = "theta") -> None:
        self.scene.begin_ambient_camera_rotation(rate=rate, about=about)

    def stop_drift(self, *, about: str = "theta") -> None:
        self.scene.stop_ambient_camera_rotation(about=about)

    def fixed(self, *mobjects):
        """Pin 2D HUD overlays to screen space so they stay crisp during 3D orbits."""
        self.scene.add_fixed_in_frame_mobjects(*mobjects)
        return mobjects

    def prepare_fixed(self, *mobjects):
        """Register HUD overlays for fixed-in-frame rendering without adding them yet.

        Avoids Manim's pitfall where `ThreeDScene.add_fixed_in_frame_mobjects` calls
        `self.add(*mobjects)`, causing overlays to flash before their scheduled `FadeIn`.
        """
        camera = self.scene.camera
        if hasattr(camera, "add_fixed_in_frame_mobjects"):
            camera.add_fixed_in_frame_mobjects(*mobjects)
        else:
            for mob in mobjects:
                if hasattr(mob, "fix_in_frame"):
                    mob.fix_in_frame()
        return mobjects

    def eye_vector(self, radius: float = 12.0) -> np.ndarray:
        return self.current.eye_vector(radius=radius)

    def refresh_depth_order(self, *stacks, look_at=None) -> None:
        eye = self.eye_vector()
        target = ORIGIN if look_at is None else np.asarray(look_at, dtype=float)
        for stack in stacks:
            if hasattr(stack, "apply_depth_order"):
                stack.apply_depth_order(eye, target)
