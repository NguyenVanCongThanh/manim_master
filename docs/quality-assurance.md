# Đánh giá chất lượng

## Kỹ thuật

Chạy viz inspect sau mỗi render. So khớp hash, ffprobe, giải mã FFmpeg, timestamp PyAV, thời lượng, fps, kích thước và keyframe. Đọc technical.json và layout.json. Mỗi checkpoint của Lesson kiểm tra bounding box giữa các nhóm ngang cấp. Đặt overlay chủ đích trong cùng một nhóm. Phép kiểm tra này bỏ qua va chạm bên trong nhóm, chuyển động giữa checkpoint và camera tùy chỉnh.

## Hình ảnh

Xem contact-sheet.png rồi mở PNG gốc để kiểm tra clipping, chữ Việt, độ tương phản, biểu thức và thứ tự nét. Xem chuyển động, đặc biệt trước và sau mỗi biến đổi. Nếu chỉ đọc được ảnh, lấy thêm chuỗi frame liên tiếp và ghi rõ giới hạn. Thiếu khả năng xem ảnh thì ghi Unverified.

## Nội dung

Đối chiếu từng claim với nguồn, tính lại ví dụ số, kích thước tensor hoặc thứ tự gọi. Kiểm tra điều kiện dừng và trường hợp biên. Ghi rõ giản lược và các đường đi chưa kiểm chứng.

## Vòng sửa

Ghi mốc thời gian, vấn đề, nguyên nhân, sửa đổi và bằng chứng kiểm tra lại. Với cảnh báo có chủ đích ghi lý do. Sau ba lần không giải quyết được cùng một vấn đề, dừng và ghi blocker. Sau khi preview đạt, chạy render rồi inspect --profile final. Chỉ ghi Passed cho phần đã kiểm tra. Ghi hash video trong review.md của dự án và trong thư mục profile. Việc thay đổi source hoặc video yêu cầu render và review lại.
