# Lựa chọn engine

Manim CE 0.22.1 với Cairo là engine đã tích hợp cho video toán, thuật toán, ML và sơ đồ. Dùng API Community, tránh trộn ManimGL. Các lựa chọn bên dưới chỉ dùng khi mở rộng.

| Nhu cầu | Lựa chọn cần đánh giá |
|---|---|
| 3D tương tác | Three.js |
| Hoạt họa đồ họa TypeScript | Motion Canvas |
| Giao diện React | Remotion, kiểm tra giấy phép trước |
| Mô hình 3D có vật liệu | Blender |
| Biểu đồ chuyên sâu | Matplotlib hoặc Plotly |
| Bài giảng tương tác hoặc thoại | Manim Slides hoặc Voiceover |

Khi có nhu cầu, thêm runner riêng trong engines, khai báo metadata đặc thù và dùng lại quy ước output, probe và manifest cho MP4. Kiểm tra license của dependency và asset cho mục đích phân phối.
