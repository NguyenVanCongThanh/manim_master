import json
import subprocess
from math import isfinite
from pathlib import Path

from .tools import tool


def has_audio_stream(path) -> bool:
    """Return True if media container `path` contains at least one audio stream."""
    ffprobe = tool("ffprobe")
    if not ffprobe or not Path(path).is_file():
        return False
    result = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "json",
            str(path),
        ]
    )
    return bool(json.loads(result).get("streams"))


def audio_duration(path):
    result = subprocess.check_output(
        [
            tool("ffprobe"),
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=duration:format=duration",
            "-of",
            "json",
            str(path),
        ]
    )
    info = json.loads(result)
    if not info.get("streams"):
        raise ValueError(f"Missing audio stream in {path}")
    duration = float(info["streams"][0].get("duration", info.get("format", {}).get("duration", 0)))
    if not isfinite(duration) or duration <= 0:
        raise ValueError(f"Invalid audio duration for {path}")
    return duration


def validate_audio(spec, duration):
    """Reject overruns beyond one millisecond. Shorter clips leave silence."""
    if spec.audio_source and audio_duration(spec.audio_source) > duration + 0.001:
        raise ValueError("Audio source exceeds video duration")
    for cue in spec.cues:
        if cue.audio and audio_duration(cue.audio) > cue.end - cue.start + 0.001:
            raise ValueError(f"Audio exceeds cue {cue.id}")


def mux_audio(video_in, video_out, spec, duration):
    """Mux a single track or timestamped per-cue audio clips into `video_out`.

    If `video_in` already carries a baked audio stream (for example Manim `self.add_sound`
    SFX cues), both streams are cleanly mixed instead of silently dropping scene audio.
    """
    if not spec.has_audio:
        raise ValueError("Narration spec has no audio tracks to mux")
    validate_audio(spec, duration)
    ffmpeg = tool("ffmpeg")
    if not ffmpeg:
        raise ValueError("ffmpeg is required for audio muxing")
    baked = has_audio_stream(video_in)
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(video_in)]
    filters = []
    if spec.audio_source is not None:
        cmd.extend(["-i", str(spec.audio_source)])
        nar_lbl = "anar" if baked else "aout"
        filters.append(
            f"[1:a:0]asetpts=PTS-STARTPTS,volume={spec.volume},apad,atrim=0:{duration:.6f}[{nar_lbl}]"
        )
    else:
        clips = [cue for cue in spec.cues if cue.audio is not None]
        for cue in clips:
            cmd.extend(["-i", str(cue.audio)])
        labels = []
        for idx, cue in enumerate(clips, start=1):
            delay_ms = max(0, round(cue.start * 1000))
            lbl = f"a{idx}"
            filters.append(
                f"[{idx}:a:0]atrim=duration={cue.end - cue.start:.6f},asetpts=PTS-STARTPTS,adelay={delay_ms}:all=1,volume={spec.volume}[{lbl}]"
            )
            labels.append(f"[{lbl}]")
        nar_lbl = "anar" if baked else "aout"
        if len(labels) == 1:
            filters.append(f"{labels[0]}apad,atrim=0:{duration:.6f}[{nar_lbl}]")
        else:
            joined = "".join(labels)
            filters.append(
                f"{joined}amix=inputs={len(labels)}:duration=longest:"
                f"dropout_transition=0:normalize=0,apad,atrim=0:{duration:.6f}[{nar_lbl}]"
            )
    if baked:
        filters.append(f"[0:a:0]asetpts=PTS-STARTPTS,apad,atrim=0:{duration:.6f}[ascene]")
        filters.append(
            f"[ascene][{nar_lbl}]amix=inputs=2:duration=first:"
            f"dropout_transition=0:normalize=0,atrim=0:{duration:.6f}[aout]"
        )
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[aout]"])
    cmd.extend(
        [
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-t",
            f"{duration:.6f}",
            str(video_out),
        ]
    )
    subprocess.run(cmd, check=True)
    return {
        "mode": "muxed+scene-audio" if baked else "muxed",
        "codec": "aac",
        "clips": 1 if spec.audio_source else sum(1 for c in spec.cues if c.audio),
        "scene_audio_mixed": baked,
    }
