import argparse
import json
import shutil
import subprocess
import sys
from importlib.metadata import version

from .core.locking import writing
from .core.paths import ROOT, confined
from .core.project import create, load
from .engines.manim.profiles import PROFILES
from .engines.manim.runner import render
from .qa.probe import tool
from .qa.report import inspect


def doctor():
    checks = {x: tool(x) for x in ["ffmpeg", "ffprobe", "latex", "dvisvgm", "fc-match"]}
    checks["python"] = sys.version.split()[0]
    checks["manim"] = version("manim")
    if checks["fc-match"]:
        from .design.theme import T, available_fonts, register_bundled_fonts

        register_bundled_fonts()
        installed = available_fonts()
        for font in (T.font, T.mono):
            checks[font] = font in installed
    import cairo
    import manimpango

    checks["pango"] = manimpango.pango_version()
    checks["cairo"] = cairo.cairo_version_string()
    return checks


def run(args):
    cmd = args.command
    if cmd == "doctor":
        return doctor()
    if cmd == "list":
        return [
            str(f.parent.relative_to(ROOT))
            for folder in ("examples", "projects")
            for f in sorted((ROOT / folder).glob("*/project.toml"))
        ]
    if cmd == "new":
        return str(create(args.name))
    if cmd == "view":
        from .qa.viewer import serve

        return serve(args.port, open_browser=not args.no_open)
    if cmd == "assemble":
        from .media.assemble import assemble_series

        return assemble_series(args.name, args.profile)
    p = load(args.name)
    if cmd == "check":
        return {"project": p.path.name, "scene": p.scene, "valid": True}
    if cmd == "clean":
        cache = confined(p.output, p.output / "cache")
        if cache.exists() and cache == p.output / "cache":
            with writing(p):
                shutil.rmtree(cache)
        return str(cache)
    if cmd == "inspect":
        return inspect(p, args.profile, motion_stats=args.motion_stats)
    return str(render(p, args.profile))


def main():
    parser = argparse.ArgumentParser(prog="viz")
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in (
        "doctor",
        "list",
        "view",
        "new",
        "check",
        "preview",
        "inspect",
        "render",
        "clean",
        "assemble",
    ):
        sub = commands.add_parser(cmd)
        if cmd not in ("doctor", "list", "view"):
            sub.add_argument("name")
        if cmd == "view":
            sub.add_argument("--port", type=int, default=8765)
            sub.add_argument("--no-open", action="store_true")
        if cmd in ("preview", "inspect", "render", "assemble"):
            sub.add_argument(
                "--profile", choices=PROFILES, default="final" if cmd == "render" else "preview"
            )
        if cmd == "inspect":
            sub.add_argument("--motion-stats", action="store_true")
        sub.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = run(args)
        print(json.dumps(result, ensure_ascii=False, indent=None if args.json else 2))
        if args.command == "doctor" and not all(result.values()):
            return 1
    except (
        ValueError,
        KeyError,
        OSError,
        SyntaxError,
        TypeError,
        subprocess.CalledProcessError,
        ImportError,
        RuntimeError,
    ) as exc:
        print(json.dumps({"error": str(exc)}) if args.json else str(exc), file=sys.stderr)
        return 1
