import hashlib
import json
import subprocess
from datetime import UTC, datetime
from importlib.metadata import version

from .paths import ROOT


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def source_hash(p):
    h = hashlib.sha256()
    for folder in (ROOT / "src", ROOT / "assets", p.path):
        for file in sorted(folder.rglob("*")):
            if file.is_file() and file.suffix not in (".pyc", ".md"):
                h.update(str(file.relative_to(ROOT)).encode())
                h.update(digest(file).encode())
    for file in ("uv.lock", "manim.cfg"):
        h.update(digest(ROOT / file).encode())
    return h.hexdigest()


def manifest(p, profile, video):
    revision = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return {
        "project": p.path.name,
        "profile": profile,
        "manim": version("manim"),
        "created": datetime.now(UTC).isoformat(),
        "revision": revision.stdout.strip() or None,
        "lock": digest(ROOT / "uv.lock"),
        "source": source_hash(p),
        "sha256": digest(video),
    }
