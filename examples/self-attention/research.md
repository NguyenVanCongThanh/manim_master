# Self-Attention từ embedding đến ngữ cảnh

Theo [Vaswani và cộng sự, 2017, mục 3.2](https://arxiv.org/abs/1706.03762), tính softmax theo khóa sau khi chia tích vô hướng cho căn bậc hai của số chiều khóa. Đây là một đầu attention không mask. Không mô phỏng tokenizer, positional encoding, residual, dropout hoặc huấn luyện.

Ba token và các ma trận W trong logic.py là dữ liệu tự đặt để dễ tính, không biểu thị quan hệ ngôn ngữ học được. Hàng 2 của QKᵀ là [1, 1, 2]. Sau chia và softmax, trọng số cuối là exp(1/√2)/(2+exp(1/√2)). Nhân V cho kết quả xấp xỉ [1.50, 1.50]. Các ô được làm tròn riêng. tests/unit/test_domain.py so sánh với trung bình có trọng số.
