# Đánh giá · self-attention

Đã xem các mốc chiếu Q/K/V ở 25, 35 và 45 giây, hàng điểm quanh 54–55 giây, softmax ở 85–95 giây, chuỗi frame phép nhân AV ở 124–125 giây và công thức cuối.

Nội dung đạt. test_attention đối chiếu ma trận điểm, tổng mỗi hàng và trung bình có trọng số. Vector thứ hai làm tròn thành [1.50, 1.50]. Các ma trận W minh họa được ghi rõ trên màn hình.

Khung vàng đi qua chữ trong một số frame chuyển động. Các trạng thái dừng để đọc có đủ khoảng trống. Đã chạy lại bản final sau khi tiến trình bị ngắt và xác minh toàn bộ stream.

## preview

SHA-256 `ef710449d8e3aa8287a6ac9ea89e1fa38e2d04361caf81664bb6f364cd8bad1b`

- Kỹ thuật đạt. H.264, 854×480, 15 fps, 139.67 giây. Đã giải mã, kiểm tra timestamp và 14 checkpoint bố cục.
- Hình ảnh đạt trong phạm vi lấy mẫu. Đã xem bảng ảnh và kiểm tra chuyển động bằng chuỗi frame chọn lọc. Chưa xem liên tục toàn video ở tốc độ phát thực.
- Mốc ảnh (giây) — 0.00, 5.00, 15.00, 25.00, 35.00, 45.00, 55.00, 65.00, 69.83, 75.00, 85.00, 95.00, 105.00, 115.00, 125.00, 135.00, 139.60.

## final

SHA-256 `21fb9ce7747624e640c4743382bef5cd76214a0c24bc43fe0d89018207e26d95`

- Kỹ thuật đạt. H.264, 1920×1080, 60 fps, 139.97 giây. Đã giải mã, kiểm tra timestamp và 14 checkpoint bố cục.
- Hình ảnh đạt trong phạm vi lấy mẫu. Đã xem bảng ảnh và kiểm tra chuyển động bằng chuỗi frame chọn lọc. Chưa xem liên tục toàn video ở tốc độ phát thực.
- Mốc ảnh (giây) — 0.00, 5.00, 15.00, 25.00, 35.00, 45.00, 55.00, 65.00, 69.98, 75.00, 85.00, 95.00, 105.00, 115.00, 125.00, 135.00, 139.95.
