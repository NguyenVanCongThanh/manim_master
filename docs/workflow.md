# Quy trình sản xuất

1. Xác định khán giả, kiến thức nền, điều họ sẽ dự đoán được và phạm vi đầu ra.
2. Tạo project bằng viz new. Với PDF, đọc văn bản bằng pdftotext và kiểm tra trực tiếp hình, công thức, số trang. Với repo xem [hướng dẫn phân tích](source-analysis.md).
3. Ghi nguồn, điểm chưa chắc chắn và ví dụ số trong research.md. Viết timeline, vật thể, hành động, lời giải thích và cách xác minh trong storyboard.md.
4. Chọn engine và tìm component trước khi viết code. Ưu tiên logic thuần có test.
5. Đặt schema_version = 1, id trùng tên thư mục, engine manim, đường dẫn entrypoint tương đối, tên lớp scene và tỉ lệ 16:9. qa.duration là cặp giây tối thiểu và tối đa. qa.keyframes là thời điểm tính từ đầu video.
6. Chạy check, preview, inspect. Đọc log nếu thất bại. Xem [QA](quality-assurance.md) và sửa trước khi render final.
7. Kiểm tra lại final. Giao MP4, source, storyboard, ảnh, review và lệnh tái tạo.

Mọi lệnh dùng tiền tố `uv run viz`. Các lệnh hỗ trợ --json. preview mặc định 854×480 15 fps, render mặc định 1920×1080 60 fps. Có thể thêm --profile smoke (426×240 10 fps) hoặc --profile review (1280×720 30 fps) và truyền cùng profile cho inspect. Smoke thay đổi độ phân giải và fps, giữ nguyên thời lượng cảnh.

`uv run viz clean projects/demo` chỉ dọn cache dự án. Render thành công thay thế thư mục profile trước đó. Giữ ghi chú lâu dài trong review.md cạnh source.
