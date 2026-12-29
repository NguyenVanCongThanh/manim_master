import os
import subprocess
import sys
import tempfile
from pathlib import Path

from vizworkspace.core.manifest import manifest, write
from vizworkspace.core.paths import ROOT
from vizworkspace.qa.probe import probe

from .profiles import PROFILES


def render(p, profile):
    w, h, fps = PROFILES[profile]
    logs = p.output / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    cache = p.output / "cache" / profile
    cache.mkdir(parents=True, exist_ok=True)
    out = p.output / profile
    with tempfile.TemporaryDirectory(dir=p.output) as temp:
        stage = Path(temp)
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
            str(video),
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
        probe(video, profile, p.duration, full=profile == "final")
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
            import shutil

            shutil.rmtree(backup)
    return out / "video.mp4"
