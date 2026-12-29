# Từ yêu cầu đến video

Phân tích tĩnh workspace cục bộ, đối chiếu với những lần chạy CLI. Tất cả đường dẫn trong bảng tính từ src/vizworkspace. Repo chưa có commit tại thời điểm khảo sát. Mã băm nguồn trong manifest nhận diện phiên bản render.

| Nhận định | Vị trí | Loại |
|---|---|---|
| Giao việc và storyboard do agent điều phối | AGENTS.md, Production loop | Quy ước, không phải lời gọi Python |
| run phân lệnh new, load, inspect và render | cli.py 31–53, SHA-256 bắt đầu cb9aea00 | Mã nguồn |
| create sao chép mẫu | core/project.py 16–24, 3bfd406c | Mã nguồn |
| load đọc TOML và kiểm tra lớp | core/project.py 37–59 | Mã nguồn |
| render chạy subprocess, probe, đổi thư mục | engines/manim/runner.py 14–66, 7d9be9e1 | Mã nguồn |
| inspect kiểm tra hash, probe rồi extract | qa/report.py 9–26, cae43701 | Mã nguồn |
| extract giải mã và ghép ảnh | qa/frames.py, extract | Mã nguồn |
| Agent tự sửa lỗi | Tùy công cụ và phiên làm việc | Không được CLI tự động bảo đảm |

Các dòng code trên video được rút gọn để làm nổi bật vị trí gọi. Không minh họa toàn bộ xử lý ngoại lệ. Tên demo là tên ví dụ khi gọi new.
