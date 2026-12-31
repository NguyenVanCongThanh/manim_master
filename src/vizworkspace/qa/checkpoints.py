"""Compare projected bounds of explicitly independent groups at named poses."""

import json
import os
from pathlib import Path

import numpy as np
from manim import Rectangle, config

from .layout import audit


def _collect_shrink_warnings(objects):
    warnings = []
    seen = set()

    def walk(obj, group_name):
        ident = id(obj)
        if ident in seen:
            return
        seen.add(ident)
        if meta := getattr(obj, "_viz_shrunk", None):
            warnings.append({"group": group_name, **meta})
        for child in getattr(obj, "submobjects", ()):
            walk(child, group_name)

    for key, obj in objects.items():
        walk(obj, key)
    return warnings


def _camera_pose(camera):
    pose = {}
    for attr, fn in (("phi", "get_phi"), ("theta", "get_theta"), ("zoom", "get_zoom")):
        method = getattr(camera, fn, None)
        if callable(method):
            pose[attr] = round(float(method()), 4)
    return pose or None


def checkpoint(scene, name, *, fixed=None, **world):
    path = os.getenv("VIZ_LAYOUT")
    if not path:
        return
    camera = scene.camera
    projected = dict(fixed or {})
    for key, obj in world.items():
        points = obj.get_all_points()
        if not len(points):
            raise ValueError(f"Empty checkpoint group: {key}")
        if hasattr(camera, "project_points"):
            camera.reset_rotation_matrix()
            points = camera.project_points(points.copy())
        elif hasattr(camera, "frame"):
            frame = camera.frame
            points = (points - frame.get_center()) * config.frame_width / frame.width
        if not np.isfinite(points).all():
            raise ValueError(f"Invalid projection: {key}")
        lo, hi = points.min(axis=0), points.max(axis=0)
        projected[key] = Rectangle(
            width=max(0.001, hi[0] - lo[0]), height=max(0.001, hi[1] - lo[1])
        ).move_to((lo + hi) / 2)
    record = {"time": round(scene.time, 3), "pose": name, "issues": audit(projected)}
    if pose := _camera_pose(camera):
        record["camera"] = pose
    if shrunk := _collect_shrink_warnings({**(fixed or {}), **world}):
        record["text_warnings"] = shrunk
    data = getattr(scene, "pose_records", [])
    data.append(record)
    scene.pose_records = data
    Path(path).write_text(json.dumps(data, indent=2))
