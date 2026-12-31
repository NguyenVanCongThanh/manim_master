# Computer Vision animation reference

Use the shared three-layer building blocks rather than duplicating pixel grids per scene:

- **Pixel rasters (≥ 10×10):** use `ImageRaster` (`components.spatial`) with nearest-neighbor resampling so pixel edges stay crisp when zooming. Use `ZoomLocator` to preserve global context during close-ups.
- **Numeric patches and kernels (≤ 7×7):** use `IndexedGrid` (`components.math.grid`) with `renderer="text"` for fast integer patches, `fills` for color-coded weights/intensities, and `padding_mask` for dashed ghost border cells. Remember `ImageRaster` inherits from `Group`, not `VGroup`.
- **Multi-channel tensors:** use `RasterStack` (`components.spatial`) for visual `(C, H, W)` feature maps and `TensorStack` (`components.math.tensor`) for small numeric volumes. Call `depth_order(camera_position)` before translucent or overlapping Cairo draws.
- **Sliding windows:** drive input highlight, kernel overlay, and output destination from one `SlidingWindowSpec` (`components.operators`). Use `correlate2d` vs `convolve2d` (`components.cv`) explicitly and test against an independent loop.
- **Color scales:** use `gray`/`sequential` for non-negative intensities and `diverging` centered at zero for signed kernels and derivatives (`design.colormaps`), paired with `ColorbarScale`. Never rely on color alone — reinforce sign and role with text and geometry.
- **Camera rule:** keep the camera fixed while pairing pixel × weight contributions in a compute lane; zoom or orbit only to switch between global image and numeric patch or to expose depth along axis `C`.
