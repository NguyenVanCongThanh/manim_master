import fcntl
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from vizworkspace.core.manifest import manifest, write
from vizworkspace.core.paths import ROOT
from vizworkspace.qa.narration import load_narration, mux_audio, write_subtitles
from vizworkspace.qa.probe import probe

from .profiles import PROFILES


def render(p, profile):
    w, h, fps = PROFILES[profile]
    logs = p.output / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    cache = p.output / "cache" / profile
    cache.mkdir(parents=True, exist_ok=True)
    out = p.output / profile
    lock_path = logs / f"{profile}.lock"
    narration_spec = load_narration(p.narration, p.path, p.duration[1]) if p.narration else None
    with lock_path.open("w") as lock_file:
        try:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError(
                f"Another render is already active for {p.path.name}/{profile}"
            ) from exc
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
                mux_audio(raw_video, video, narration_spec, silent_info["duration"])
                raw_video.unlink()
            probe(video, profile, p.duration, full=profile == "final", require_audio=has_audio)
            if narration_spec is not None:
                write_subtitles(narration_spec, stage)
            write(stage / "manifest.json", manifest(p, profile, video))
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
