# Suppressing duplicate boxes

Should both detections survive? Two continuous, axis-aligned boxes of the same class, with distinct scores.

Run from the repository root.

```sh
uv run viz check projects/iou-and-nms
uv run viz render projects/iou-and-nms
uv run viz inspect projects/iou-and-nms --motion-stats
```
