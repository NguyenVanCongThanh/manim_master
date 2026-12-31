#!/usr/bin/env bash
set -eu
root="$PWD/outputs/spatial-probe"
mkdir -p "$root"
for renderer in cairo opengl; do
  for trial in 1 2 3; do
    dir=$(mktemp -d "$root/$renderer-$trial-XXXX")
    start=$(date +%s%N)
    if uv run python -m manim render -ql --format mp4 --renderer="$renderer" --media_dir "$dir/cache" -o "$dir/video.mp4" diagnostics/spatial.py SpatialProbe >"$dir/renderer.log" 2>&1; then
      echo "$dir $(( ($(date +%s%N) - start) / 1000000 )) ms"
    else
      tail -10 "$dir/renderer.log"
      exit 1
    fi
  done
done
