# Từ yêu cầu đến video

Phân biệt công việc agent với luồng thực thi CLI và xác định nơi cần kiểm tra khi có lỗi.

Xem [nguồn](research.md), [kịch bản](storyboard.md), [scene](scene.py) và [đánh giá](review.md). Chạy từ gốc repository.

```sh
uv run viz check examples/workspace-explainer
uv run viz preview examples/workspace-explainer
uv run viz inspect examples/workspace-explainer
uv run viz render examples/workspace-explainer
uv run viz inspect examples/workspace-explainer --profile final
```

Video nằm trong `outputs/examples/workspace-explainer/final/video.mp4`.
