# Computer Vision QA reference

Check these domain-specific failure modes alongside the standard [QA checklist](../../../../docs/quality-assurance.md):

1. **Pixel crispness:** inspect zoomed raster frames at 1080p for accidental bilinear blurring or misaligned overlays between `ImageRaster` and `IndexedGrid`.
2. **Coordinate orientation:** verify row 0 is at the top of the visual image and column 0 is at the left. Check asymmetric input/kernel cases (`H != W` or horizontal vs. vertical Sobel) so transposed axes cannot slip through.
3. **Cross-correlation vs. convolution:** confirm displayed signs and output magnitudes match the stated definition (no hidden 180° flip or silent absolute value unless explicitly shown as `|G|`).
4. **Padding and boundary honesty:** zero-padding ghost cells must look visually distinct from real image pixels and must not alter displayed original intensities.
5. **Colorbar and sign legibility:** verify negative, zero, and positive kernel weights and output responses are clearly distinguishable both in color and grayscale, with matching range ticks.
6. **Subtitles and audio sync:** when `narration.toml` is present, inspect `technical.json` (`narration.warnings`, `audio.duration` vs video duration), check subtitle line readability in the shared viewer (`uv run viz view`), and verify cues never linger past the visual transition or end of video.
7. **Text shrinking:** inspect `text_warnings` in `layout.json` for silently downscaled labels at the smallest intended viewing width.
