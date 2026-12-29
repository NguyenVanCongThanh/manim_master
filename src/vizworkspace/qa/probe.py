import json
import shutil
import subprocess
from fractions import Fraction

from vizworkspace.core.paths import ROOT
from vizworkspace.engines.manim.profiles import PROFILES


def tool(name):
    local = ROOT / ".native" / "env" / "bin" / name
    return shutil.which(name) or (str(local) if local.exists() else None)


def probe(video, profile, duration, full=True):
    if not video.is_file() or not video.stat().st_size:
        raise ValueError("Empty or missing video")
    command = [
        tool("ffprobe"),
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_streams",
        "-of",
        "json",
        str(video),
    ]
    streams = json.loads(subprocess.check_output(command))["streams"]
    if not streams:
        raise ValueError("Missing video stream")
    s = streams[0]
    w, h, fps = PROFILES[profile]
    seconds = float(s["duration"])
    if (s["width"], s["height"]) != (w, h) or abs(float(Fraction(s["avg_frame_rate"])) - fps) > 0.1:
        raise ValueError("Wrong resolution or fps")
    if not duration[0] <= seconds <= duration[1]:
        raise ValueError(f"Duration outside storyboard range: {seconds}")
    if full:
        subprocess.run(
            [tool("ffmpeg"), "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"],
            check=True,
        )
    return {"width": w, "height": h, "fps": fps, "duration": seconds, "codec": s["codec_name"]}
