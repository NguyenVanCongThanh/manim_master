# Xử lý lỗi

| Dấu hiệu | Cách xử lý |
|---|---|
| Build pycairo hoặc manimpango lỗi | Kiểm tra pkg-config --cflags --libs pangocairo cairo, header GLib, zlib và các gói dev trong [hướng dẫn](getting-started.md) |
| Thiếu font | Dùng fc-match "Noto Sans" và fc-match "DejaVu Sans Mono", kiểm tra ký tự bằng preview |
| MathTex lỗi | Kiểm tra latex, dvisvgm, kpsewhich standalone.cls, đọc log TeX trong cache |
| Render thất bại | Đọc outputs/.../logs/<profile>.log và kiểm tra import, tên scene, thời lượng |
| Stale review | Render và inspect lại đúng profile sau thay đổi source hoặc video |
| Keyframe ngoài thời lượng | So sánh thời gian trong storyboard với video thực tế rồi cập nhật project.toml |
| Preview chậm | Dùng smoke, tái sử dụng cache, tách cảnh để debug rồi ráp lại trong Scene |
| Cache bị hỏng | Chạy viz clean với đường dẫn project sau khi dừng tiến trình render |
| CLI không tìm thấy | Chạy tại thư mục gốc với uv sync --locked rồi uv run viz doctor |
| Symlink không hoạt động | Đọc skill trực tiếp từ .agents/skills |
