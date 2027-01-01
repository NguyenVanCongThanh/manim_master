import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from vizworkspace.core.locking import writer
from vizworkspace.core.manifest import manifest, write
from vizworkspace.core.narration import load_narration, validate_duration
from vizworkspace.core.paths import ROOT
from vizworkspace.media.audio import mux_audio
from vizworkspace.media.subtitles import write_subtitles
from vizworkspace.qa.probe import probe

from .profiles import PROFILES


@writer
def render(p, profile):
    w, h, fps = PROFILES[profile]
    logs = p.output / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    cache = p.output / "cache" / profile
    cache.mkdir(parents=True, exist_ok=True)
    out = p.output / profile
    narration_spec = load_narration(p.narration, p.path, p.duration[1]) if p.narration else None
    with tempfile.TemporaryDirectory(dir=p.output) as temp:
        stage = Path(temp)
        has_audio = bool(narration_spec and narration_spec.has_audio)
        raw_video = stage / ("video-silent.mp4" if has_audio else "video.mp4")
        video = stage / "video.mp4"
        cmd = [
            sys.executable,
            "-m",
            "manim",
            "render",
            "--media_dir",
            str(cache),
            "-r",
            f"{w},{h}",
            "--fps",
            str(fps),
            "-o",
            str(raw_video),
            str(p.entry),
            p.scene,
        ]
        log = logs / f"{profile}.log"
        with log.open("w") as f:
            result = subprocess.run(
                cmd,
                check=False,
                cwd=ROOT,
                env={**os.environ, "VIZ_LAYOUT": str(stage / "layout.json")},
                stdout=f,
                stderr=subprocess.STDOUT,
            )
        if result.returncode:
            raise ValueError(f"Render failed, see {log}\n{log.read_text()[-1000:]}")
        if has_audio:
            silent_info = probe(raw_video, profile, p.duration, full=False)
            validate_duration(narration_spec, silent_info["duration"])
            mux_audio(raw_video, video, narration_spec, silent_info["duration"])
            raw_video.unlink()
        info = probe(video, profile, p.duration, full=profile == "final", require_audio=has_audio)
        validate_duration(narration_spec, info["duration"])
        if narration_spec and narration_spec.cues:
            write_subtitles(narration_spec, stage)
        write(stage / "manifest.json", manifest(p, profile, video))
        if out.exists():
            prev_dir = stage / ".prev"
            for name in ("manifest.json", "technical.json"):
                prior = out / name
                if prior.is_file():
                    prev_dir.mkdir(exist_ok=True)
                    shutil.copy2(prior, prev_dir / name)
        backup = stage.parent / f".{stage.name}-old"
        if out.exists():
            out.rename(backup)
        try:
            stage.rename(out)
        except OSError:
            if backup.exists():
                backup.rename(out)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    return out / "video.mp4"
