import json
import shutil
import subprocess
from fractions import Fraction

from vizworkspace.core.paths import ROOT
from vizworkspace.engines.manim.profiles import PROFILES


def tool(name):
    local = ROOT / ".native" / "env" / "bin" / name
    return shutil.which(name) or (str(local) if local.exists() else None)


def probe(video, profile, duration, full=True, *, require_audio=False):
    if not video.is_file() or not video.stat().st_size:
        raise ValueError("Empty or missing video")
    command = [
        tool("ffprobe"),
        "-v",
        "error",
        "-show_streams",
        "-of",
        "json",
        str(video),
    ]
    all_streams = json.loads(subprocess.check_output(command))["streams"]
    video_streams = [s for s in all_streams if s.get("codec_type") == "video"]
    if not video_streams:
        raise ValueError("Missing video stream")
    s = video_streams[0]
    w, h, fps = PROFILES[profile]
    seconds = float(s["duration"])
    if (s["width"], s["height"]) != (w, h) or abs(float(Fraction(s["avg_frame_rate"])) - fps) > 0.1:
        raise ValueError("Wrong resolution or fps")
    if not duration[0] <= seconds <= duration[1]:
        raise ValueError(f"Duration outside storyboard range: {seconds}")
    info = {"width": w, "height": h, "fps": fps, "duration": seconds, "codec": s["codec_name"]}
    audio_streams = [a for a in all_streams if a.get("codec_type") == "audio"]
    if audio_streams:
        a = audio_streams[0]
        a_dur = float(a.get("duration", seconds))
        if require_audio and abs(a_dur - seconds) > 0.35:
            raise ValueError(f"Audio/video duration mismatch: {a_dur:.2f}s vs {seconds:.2f}s")
        info["audio"] = {
            "codec": a.get("codec_name"),
            "duration": a_dur,
            "sample_rate": int(a.get("sample_rate", 0)),
            "channels": int(a.get("channels", 0)),
        }
    elif require_audio:
        raise ValueError("Expected an audio stream but none was found")
    if full:
        subprocess.run(
            [tool("ffmpeg"), "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"],
            check=True,
        )
    return info
