# Troubleshooting

| Symptom | Check |
|---|---|
| Cairo or Pango build error | Run pkg-config --cflags --libs pangocairo cairo. Check development headers for GLib and zlib and [setup](getting-started.md) |
| Wrong glyphs | Run fc-match "Noto Sans" and fc-match "DejaVu Sans Mono". Inspect the actual video |
| MathTex failure | Check latex, dvisvgm and kpsewhich standalone.cls. Inspect the TeX log in cache |
| Render failure | Read outputs/.../logs/PROFILE.log. Check local imports, class name and runtime bounds |
| Stale inspection | Restore the original revision for archival work or render and inspect the new source separately |
| Event beyond video | Compare actual timeline and duration with TOML. End the interval before the last sample |
| Slow render | Use smoke or preview. Reuse cache, debug the shortest relevant operation and limit simultaneous renders |
| Broken cache | Stop rendering and run viz clean on the affected project |
| Missing CLI | From the checkout root run uv sync --locked and uv run viz doctor |
| Missing skill links | Read AGENTS.md and the relevant .agents/skills directory directly |
