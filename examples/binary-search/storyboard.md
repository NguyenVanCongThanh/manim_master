# Tìm kiếm nhị phân

Người mới học thuật toán, biết chỉ số mảng và phép so sánh. Dự đoán khoảng còn lại sau mỗi so sánh và giải thích vì sao thuật toán dừng.

Manim CE, camera cố định, 16:9, 1080p60. Caption tiếng Việt thay cho lời thoại. Các mốc thời gian tính theo giây và được làm tròn.

| Giây | Ý chính | Hình ảnh và bước cần xác minh |
|---|---|---|
| 0–6 | Tìm 23 trong dãy tăng | Hiện 9 ô và chỉ số từ 0 |
| 6–14 | So với 16 tại M = 4 | L tăng từ 0 lên 5 vì các ô trước đều nhỏ |
| 14–22 | So với 38 tại M = 6 | R giảm từ 8 xuống 5 |
| 22–30 | Tìm thấy 23 | Ghép ba nhãn tại chỉ số 5 |
| 30–49 | Lặp lại với 21 | M đi qua 4, 6, 5. Làm mờ các ô bị loại |
| 49–55 | Không tìm thấy | Hiện L = 5 lớn hơn R = 4 |
| 55–65 | Chi phí | Số ứng viên tối đa giảm 9 → 4 → 2 → 1 → 0 |
