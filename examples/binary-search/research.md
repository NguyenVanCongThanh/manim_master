# Tìm kiếm nhị phân

Điều kiện đầu vào là dãy tăng không nghiêm ngặt. Với khoảng đóng [L, R], M là phần nguyên dưới của (L+R)/2. Nếu a[M] nhỏ hơn mục tiêu, mọi a[i] với i ≤ M đều nhỏ hơn mục tiêu. Suy luận đối xứng cho nửa còn lại. Mỗi lần thất bại loại ít nhất M và giữ tối đa ⌊n/2⌋ vị trí. Dãy rỗng dừng ngay. Khi trùng lặp chỉ cần tìm một vị trí.

Nguồn thực thi là trace trong logic.py. Đối chiếu nguyên tắc chia đôi với [Python bisect](https://docs.python.org/3/library/bisect.html). bisect_left trả vị trí chèn, còn ví dụ này dừng khi tìm thấy. Kiểm tra độc lập bằng phép kiểm tra thành viên trong tests/unit/test_domain.py.
