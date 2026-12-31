import json

from vizworkspace.core.manifest import digest, source_hash, write

from .frames import extract
from .motion import player, sample_times
from .probe import probe


def inspect(p, profile):
    out = p.output / profile
    video = out / "video.mp4"
    manifest = json.loads((out / "manifest.json").read_text())
    sha = digest(video)
    if sha != manifest["sha256"] or source_hash(p) != manifest["source"]:
        raise ValueError("Stale review: video or source changed. Render again.")
    data = probe(video, profile, p.duration)
    marks = set(p.times) | sample_times(p.events, data["duration"])
    data["motion"] = p.events
    player(out, p.events, sha)
    data["frames"] = extract(video, marks, data["duration"], data["fps"])
    layout = out / "layout.json"
    data["layout"] = json.loads(layout.read_text()) if layout.exists() else None
    data.update(technical="Passed", sha256=sha)
    write(out / "technical.json", data)
    review = out / "review.md"
    if not review.exists() or sha not in review.read_text():
        review.write_text(
            f"# {p.path.name} · {profile}\n\nSHA-256 `{sha}`\n\nTechnical: Passed\n\nVisual: Unverified\n\nMotion: Unverified\n\nContent: Unverified\n"
        )
    return data
