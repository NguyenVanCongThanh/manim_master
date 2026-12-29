# Self-Attention từ embedding đến ngữ cảnh

Người biết nhân ma trận, tích vô hướng và hàm mũ. Tự tính một hàng attention và giải thích vector đầu ra chứa thông tin từ các token khác.

Manim CE, camera cố định, 16:9, 1080p60. Caption tiếng Việt thay cho lời thoại. Các mốc thời gian tính theo giây và được làm tròn.

| Giây | Ý chính | Hình ảnh và bước cần xác minh |
|---|---|---|
| 0–10 | Mèo, đuổi, chuột | Hiện ba embedding 2 chiều và đánh dấu token thứ hai |
| 10–20 | Ba vai trò | Di chuyển khung giữa Query, Key, Value |
| 20–50 | Chiếu tuyến tính | Mỗi 10 giây theo dõi hàng 2 của X qua một ma trận W |
| 50–60 | Tích QKᵀ | Theo dõi hàng 2 và ba cột |
| 60–70 | Ô (2,3) | Nhân [0,1] với [1,2], kết quả 2 |
| 70–80 | Chia cho √2 | Chuyển trọng tâm giữa hai hàng điểm |
| 80–100 | Softmax | Từ công thức đến tổng trọng số 1 |
| 100–120 | Cộng có trọng số | Lần lượt đánh dấu từng V rồi hiện vector mới của “đuổi” |
| 120–130 | Z = AV | So sánh shape và hàng đầu ra thứ hai |
| 130–140 | Tổng kết | Hiện công thức đầy đủ và liên hệ multi-head |
