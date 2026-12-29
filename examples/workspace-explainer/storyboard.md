# Từ yêu cầu đến video

Người biết terminal và hàm Python, mới mở repository. Phân biệt công việc agent với luồng thực thi CLI và xác định nơi cần kiểm tra khi có lỗi.

Manim CE, camera cố định, 16:9, 1080p60. Caption tiếng Việt thay cho lời thoại. Các mốc thời gian tính theo giây và được làm tròn.

| Giây | Ý chính | Hình ảnh và bước cần xác minh |
|---|---|---|
| 0–10 | Giao việc | Theo prompt qua AGENTS.md và skill |
| 10–20 | Tạo project | Theo lệnh new đến thư mục đích |
| 20–30 | Lên kịch bản | Phân biệt nghiên cứu, storyboard và code |
| 30–40 | Preview | Đánh dấu lời gọi load trong CLI |
| 40–50 | Metadata | Theo project.toml đến Main |
| 50–60 | Tiến trình con | Highlight subprocess.run trong trích đoạn rút gọn |
| 60–70 | Bảo vệ video cũ | Theo tệp qua kiểm tra rồi chuyển thư mục |
| 70–80 | Inspect | Kiểm tra mã băm |
| 80–90 | Bằng chứng | Từ PyAV đến bảng ảnh |
| 90–100 | Sửa lỗi | Từ preview trở lại source |
| 100–110 | Bàn giao | Kiểm tra lại profile final |
