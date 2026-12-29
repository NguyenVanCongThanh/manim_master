from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def confined(base, path):
    path = path.resolve()
    if not path.is_relative_to(base.resolve()) or path == base.resolve():
        raise ValueError(f"Unsafe path {path}")
    return path
