import ast
import re
import shutil
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .paths import ROOT, confined


def validate_id(name):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("Expected a kebab-case id")


def create(name):
    validate_id(name)
    dest = confined(ROOT, ROOT / "projects" / name)
    shutil.copytree(ROOT / "templates/manim", dest, ignore=shutil.ignore_patterns("__pycache__"))
    for file in dest.iterdir():
        if file.is_file():
            file.write_text(file.read_text().replace("PROJECT-ID", name))
    (dest / "assets").mkdir(exist_ok=True)
    return dest


@dataclass(frozen=True)
class Project:
    path: Path
    output: Path
    entry: Path
    scene: str
    times: list
    duration: list
    events: dict
    narration: Path | None = None
    language: str = "en"


def load(name):
    path = confined(ROOT, ROOT / name)
    parts = path.relative_to(ROOT).parts
    if len(parts) != 2 or parts[0] not in ("examples", "projects"):
        raise ValueError("Use examples/<id> or projects/<id>")
    validate_id(path.name)
    data = tomllib.loads((path / "project.toml").read_text())
    project = data["project"]
    if (data["schema_version"], project["id"], project["engine"]) != (1, path.name, "manim"):
        raise ValueError("Unsupported schema, id or engine")
    if data["output"]["aspect_ratio"] != "16:9":
        raise ValueError("Only 16:9 is supported")
    entry = confined(path, path / data["manim"]["entrypoint"])
    scene = data["manim"]["scene"]
    if entry.suffix != ".py" or not scene.isidentifier():
        raise ValueError("Invalid scene entry")
    for file in path.rglob("*.py"):
        ast.parse(confined(path, file).read_text(), filename=str(file))
    if not any(
        isinstance(node, ast.ClassDef) and node.name == scene
        for node in ast.parse(entry.read_text()).body
    ):
        raise ValueError(f"Missing scene {scene}")
    for doc in ("README", "research", "storyboard", "review"):
        if not (path / f"{doc}.md").read_text().strip():
            raise ValueError(f"Empty {doc}")
    qa = data["qa"]
    times = qa["keyframes"]
    low, high = qa["duration"]
    if not (0 < low <= high and times and all(0 <= t < high for t in times)):
        raise ValueError("Invalid QA timing")
    out = ROOT / "outputs" / parts[0] / path.name
    if out.resolve() != out:
        raise ValueError("Output path cannot be a symlink")
    from .timing import sample_times

    events = data.get("motion", {})
    if not isinstance(events, dict):
        raise TypeError("Expected a motion table")
    sample_times(events, high)
    narration_file = path / "narration.toml"
    narration = None
    if narration_file.exists():
        from .narration import load_narration

        narration = confined(path, narration_file)
        load_narration(narration, path, high)
    return Project(
        path,
        out,
        entry,
        scene,
        times,
        [low, high],
        events,
        narration,
        project.get("language", "en"),
    )
