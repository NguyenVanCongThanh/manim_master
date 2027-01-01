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

        return assemble_series(args.name, args.profile, allow_stale=args.allow_stale)
    if cmd == "pdf-draft":
        from .core.pdf_draft import draft_storyboard_from_pdf

        _, dest = draft_storyboard_from_pdf(args.name, title=args.title, output_path=args.out)
        return {"source": args.name, "output": str(dest)}
    p = load(args.name)
    if cmd == "check":
        from .qa.latex import check_project_latex

        latex_issues = check_project_latex(p.path)
        result = {
            "project": p.path.name,
            "scene": p.scene,
            "valid": not latex_issues,
            "latex_valid": not latex_issues,
            "latex_issues": latex_issues,
        }
        if p.narration is not None:
            from .core.narration import load_narration
            from .core.timing import suggest_cue_durations
            from .media.audio import audio_duration

            spec = load_narration(p.narration, p.path, p.duration[1])
            measured = {
                cue.id: audio_duration(cue.audio) for cue in spec.cues if cue.audio is not None
            }
            result["narration_timing"] = suggest_cue_durations(spec, audio_durations=measured)
        return result
    if cmd == "bundle":
        from .core.bundle import export_bundle

        dest = export_bundle(p, args.out, include_outputs=args.include_outputs)
        return {"project": p.path.name, "bundle": str(dest)}
    if cmd == "notes":
        from .core.lesson_notes import generate_lesson_notes

        _, dest = generate_lesson_notes(p, args.out)
        return {"project": p.path.name, "notes": str(dest)}
    if cmd == "diff":
        from pathlib import Path

        from .qa.diff import (
            diff_profile_dirs,
            diff_renders,
            diff_with_previous,
            format_diff_markdown,
        )

        if args.from_dir or args.to_dir:
            if not (args.from_dir and args.to_dir):
                raise ValueError("Specify both --from-dir and --to-dir together")
            dir_a, dir_b = Path(args.from_dir), Path(args.to_dir)
            diff = diff_profile_dirs(dir_a, dir_b, label_a=str(dir_a), label_b=str(dir_b))
        elif args.prev is not None:
            diff = diff_with_previous(p, args.prev)
        else:
            diff = diff_renders(p, args.from_profile, args.to_profile)
        if args.markdown:
            return {"markdown": format_diff_markdown(diff), "diff": diff}
        return diff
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
        "bundle",
        "notes",
        "diff",
        "pdf-draft",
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
        if cmd == "bundle":
            sub.add_argument("--out", default=None)
            sub.add_argument("--include-outputs", action="store_true")
        if cmd == "notes":
            sub.add_argument("--out", default=None)
        if cmd == "assemble":
            sub.add_argument("--allow-stale", action="store_true")
        if cmd == "diff":
            sub.add_argument("--from", dest="from_profile", choices=PROFILES, default="preview")
            sub.add_argument("--to", dest="to_profile", choices=PROFILES, default="final")
            sub.add_argument("--prev", nargs="?", const="preview", choices=PROFILES, default=None)
            sub.add_argument("--from-dir", default=None)
            sub.add_argument("--to-dir", default=None)
            sub.add_argument("--markdown", action="store_true")
        if cmd == "pdf-draft":
            sub.add_argument("--title", default=None)
            sub.add_argument("--out", default=None)
        sub.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = run(args)
        print(json.dumps(result, ensure_ascii=False, indent=None if args.json else 2))
        if args.command == "doctor" and not all(result.values()):
            return 1
        if args.command == "check" and not result.get("valid", True):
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
