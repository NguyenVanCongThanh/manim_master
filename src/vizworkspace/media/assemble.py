"""Assemble multiple rendered vizworkspace segment projects into one video."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import tomllib
from datetime import UTC, datetime
from pathlib import Path

from vizworkspace.core.locking import lock_output
from vizworkspace.core.manifest import digest, source_hash, write
from vizworkspace.core.narration import Cue, NarrationSpec, load_narration
from vizworkspace.core.paths import ROOT, confined
from vizworkspace.core.project import load
from vizworkspace.media.subtitles import write_subtitles
from vizworkspace.media.tools import tool


def _probe_stream_info(video_path: Path) -> dict:
    ffprobe = tool("ffprobe")
    if not ffprobe:
        raise ValueError("ffprobe is required for series assembly")
    raw = subprocess.check_output(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height,r_frame_rate",
            "-of",
            "json",
            str(video_path),
        ],
        text=True,
    )
    info = json.loads(raw)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None:
        raise ValueError(f"Missing video stream in {video_path}")
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    return {
        "duration": float(info["format"]["duration"]),
        "width": int(video["width"]),
        "height": int(video["height"]),
        "r_frame_rate": video["r_frame_rate"],
        "has_audio": has_audio,
    }


def _format_chapter_time(seconds: float) -> str:
    total = round(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def load_series(series_path: str | Path) -> dict:
    path = confined(
        ROOT, ROOT / series_path if not Path(series_path).is_absolute() else Path(series_path)
    )
    data = tomllib.loads(path.read_text())
    series = data.get("series", {})
    series_id = str(series.get("id", "")).strip()
    if not series_id:
        raise ValueError("Missing series.id in series manifest")
    segments = data.get("segments", [])
    if not isinstance(segments, list) or not segments:
        raise ValueError("Expected non-empty [[segments]] list in series manifest")
    return {"path": path, "series": series, "segments": segments}


def assemble_series(
    series_path: str | Path,
    profile: str = "preview",
    *,
    allow_stale: bool = False,
) -> dict:
    """Concatenate rendered segment MP4s, shift subtitles, and write chapters + manifest."""
    cfg = load_series(series_path)
    series_id = cfg["series"]["id"]
    title = cfg["series"].get("title", series_id)
    ffmpeg = tool("ffmpeg")
    if not ffmpeg:
        raise ValueError("ffmpeg is required for series assembly")

    entries = []
    offset = 0.0
    all_cues: list[Cue] = []
    chapters = []
    any_audio = False
    ref_spec = None

    for idx, seg in enumerate(cfg["segments"]):
        proj_ref = seg["project"]
        chap_title = seg.get("title", Path(proj_ref).name)
        proj = load(proj_ref)
        seg_dir = proj.output / profile
        video = seg_dir / "video.mp4"
        manifest_file = seg_dir / "manifest.json"
        if not video.is_file() or not manifest_file.is_file():
            raise ValueError(f"Segment {proj_ref} is not rendered for profile '{profile}'")
        seg_manifest = json.loads(manifest_file.read_text())
        actual_hash = digest(video)
        if seg_manifest.get("sha256") != actual_hash:
            raise ValueError(f"Hash mismatch for segment {proj_ref} ({profile})")
        if not allow_stale and seg_manifest.get("source") != source_hash(proj):
            raise ValueError(
                f"Stale segment {proj_ref} ({profile}): source changed since render. "
                "Re-render or pass allow_stale=True."
            )
        info = _probe_stream_info(video)
        if ref_spec is None:
            ref_spec = (info["width"], info["height"], info["r_frame_rate"])
        elif (info["width"], info["height"], info["r_frame_rate"]) != ref_spec:
            raise ValueError(
                f"Segment {proj_ref} stream spec {(info['width'], info['height'], info['r_frame_rate'])} "
                f"does not match {ref_spec}"
            )
        any_audio = any_audio or info["has_audio"]
        chapters.append(f"{_format_chapter_time(offset)} {chap_title}")
        if proj.narration:
            spec = load_narration(proj.narration, proj.path, proj.duration[1])
            for cue in spec.cues:
                all_cues.append(
                    Cue(
                        id=f"s{idx + 1:02d}-{cue.id}",
                        start=offset + cue.start,
                        end=offset + min(cue.end, info["duration"]),
                        text=cue.text,
                    )
                )
        entries.append(
            {
                "project": proj_ref,
                "title": chap_title,
                "video": str(video),
                "sha256": actual_hash,
                "source": seg_manifest.get("source"),
                "start": round(offset, 3),
                "duration": round(info["duration"], 3),
                "has_audio": info["has_audio"],
            }
        )
        offset += info["duration"]

    series_root = ROOT / "outputs" / "series" / series_id
    series_root.mkdir(parents=True, exist_ok=True)
    out_dir = series_root / profile
    out_video = out_dir / "video.mp4"
    chapters_file = out_dir / "chapters.txt"

    with (
        lock_output(series_root, series_id, profile),
        tempfile.TemporaryDirectory(dir=series_root) as tmp,
    ):
        stage = Path(tmp)
        staged = stage / "video.mp4"
        if not any_audio:
            list_file = stage / "concat.txt"
            lines = []
            for e in entries:
                escaped = e["video"].replace("'", "'\\''")
                lines.append(f"file '{escaped}'")
            list_file.write_text("\n".join(lines) + "\n")
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(list_file),
                    "-c",
                    "copy",
                    str(staged),
                ],
                check=True,
            )
            list_file.unlink()
        else:
            # Normalize mixed silent + narrated segments safely through concat filter.
            cmd = [ffmpeg, "-y", "-v", "error"]
            filters = []
            concat_inputs = []
            for i, e in enumerate(entries):
                cmd.extend(["-i", e["video"]])
                if e["has_audio"]:
                    filters.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
                else:
                    filters.append(f"anullsrc=r=48000:cl=stereo:d={e['duration']:.6f}[a{i}]")
                concat_inputs.append(f"[{i}:v:0][a{i}]")
            filters.append(f"{''.join(concat_inputs)}concat=n={len(entries)}:v=1:a=1[vout][aout]")
            cmd.extend(
                [
                    "-filter_complex",
                    ";".join(filters),
                    "-map",
                    "[vout]",
                    "-map",
                    "[aout]",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "128k",
                    str(staged),
                ]
            )
            subprocess.run(cmd, check=True)

        (stage / "chapters.txt").write_text("\n".join(chapters) + "\n")

        sub_files = {}
        if all_cues:
            write_subtitles(NarrationSpec(tuple(all_cues)), stage)
            sub_files = {
                "srt": str(out_dir / "subtitles.srt"),
                "vtt": str(out_dir / "subtitles.vtt"),
            }

        manifest_data = {
            "series": series_id,
            "title": title,
            "profile": profile,
            "created": datetime.now(UTC).isoformat(),
            "duration": round(offset, 3),
            "video": str(out_video),
            "sha256": digest(staged),
            "chapters": str(chapters_file),
            "subtitles": sub_files,
            "segments": entries,
        }
        write(stage / "manifest.json", manifest_data)

        backup = series_root / f".{stage.name}-old"
        if out_dir.exists():
            out_dir.rename(backup)
        try:
            stage.rename(out_dir)
        except OSError:
            if backup.exists():
                backup.rename(out_dir)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    return manifest_data
