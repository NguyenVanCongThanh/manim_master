# Optical flow

Where did the corner move? Known synthetic translation between frames. Arrows illustrate sparse ground truth, without estimating a flow field.

Run from the repository root.

```sh
uv run viz check projects/optical-flow
uv run viz preview projects/optical-flow
uv run viz inspect projects/optical-flow
uv run viz render projects/optical-flow
uv run viz inspect projects/optical-flow --profile final --motion-stats
```
