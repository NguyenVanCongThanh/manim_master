# Kiến trúc

```mermaid
flowchart LR
  Request --> Agent --> Research --> Storyboard --> Scene
  Components --> Scene
  Scene --> CLI --> Runner --> Manim --> Video
  Video --> Probe --> Frames --> Agent
```

Trong src/vizworkspace, cli.py phân lệnh, core quản lý ID, metadata và manifest. engines/manim chạy Python subprocess trong thư mục gốc. components dùng design cho hình ảnh và chuyển động. qa kiểm tra stream, frame và bố cục. Agent trong IDE tự điều phối phần cần suy luận.

Dữ liệu thuật toán ở logic.py, mobject ở components hoặc visuals.py riêng, thứ tự chuyển động ở scene.py. Không đặt logic kiến thức vào CLI. Mỗi project khai báo một Scene. Phân đoạn dài bằng method và giữ lại object xuyên suốt nếu có thể.

Đầu ra ở outputs/{examples,projects}/<id>/<profile> gồm video, manifest và layout nếu dùng Lesson. inspect thêm technical.json, frames, thumbnail.png, contact-sheet.png và review.md. Thư mục logs và cache dùng chung giữa các lần chạy của project, tách theo profile. Giữ một tiến trình render cho mỗi cặp project và profile.

Manifest lưu SHA-256 video, nguồn, uv.lock, phiên bản Manim, thời điểm UTC và Git HEAD nếu có. Hash nguồn gồm src, assets, file dự án ngoài Markdown, uv.lock và manim.cfg. Nếu thay đổi kịch bản bằng văn bản, tự đối chiếu lại nội dung. Khi phát hành, lưu bản được duyệt riêng theo tag hoặc checksum trước khi render lại.
