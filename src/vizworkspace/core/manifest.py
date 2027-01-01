import hashlib
import json
import subprocess
from datetime import UTC, datetime
from importlib.metadata import version

from .paths import ROOT

_RENDER_SRC_DIRS = (
    "src/vizworkspace/design",
    "src/vizworkspace/components",
    "src/vizworkspace/choreography",
    "src/vizworkspace/domains",
    "src/vizworkspace/engines/manim",
)
_RENDER_SRC_FILES = (
    "src/vizworkspace/media/audio.py",
    "src/vizworkspace/media/sfx.py",
    "src/vizworkspace/media/tools.py",
    "src/vizworkspace/media/subtitles.py",
    "src/vizworkspace/core/paths.py",
    "src/vizworkspace/core/narration.py",
)
_SHARED_ASSET_MARKERS = ("load_ct_sample", "assets/", "domains.cv.medical")


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def _uses_shared_assets(project_root):
    for file in sorted(project_root.rglob("*.py")):
        if file.is_file() and "__pycache__" not in file.parts:
            text = file.read_text(encoding="utf-8", errors="ignore")
            if any(marker in text for marker in _SHARED_ASSET_MARKERS):
                return True
    return False


def _hash_file(hasher, file):
    hasher.update(str(file.relative_to(ROOT)).encode())
    hasher.update(digest(file).encode())


def source_hash(p):
    """Hash render-affecting inputs only (excludes CLI, QA, and unrelated tooling)."""
    h = hashlib.sha256()
    for rel_dir in _RENDER_SRC_DIRS:
        folder = ROOT / rel_dir
        if not folder.is_dir():
            continue
        for file in sorted(folder.rglob("*")):
            if file.is_file() and file.suffix not in (".pyc", ".md"):
                _hash_file(h, file)
    for rel_file in _RENDER_SRC_FILES:
        file = ROOT / rel_file
        if file.is_file():
            _hash_file(h, file)
    if _uses_shared_assets(p.path):
        assets_dir = ROOT / "assets"
        if assets_dir.is_dir():
            for file in sorted(assets_dir.rglob("*")):
                if file.is_file() and file.suffix not in (".pyc", ".md"):
                    _hash_file(h, file)
    for file in sorted(p.path.rglob("*")):
        if file.is_file() and file.suffix not in (".pyc", ".md"):
            _hash_file(h, file)
    for rel_file in ("uv.lock", "manim.cfg"):
        file = ROOT / rel_file
        if file.is_file():
            h.update(digest(file).encode())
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
