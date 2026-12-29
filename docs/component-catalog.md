# Component catalog

Import dưới namespace vizworkspace. Các component đồ họa dùng VGroup và các phép biến đổi chuẩn của Manim.

| Module | Ví dụ | Quy ước |
|---|---|---|
| design.theme | `label("Tìm kiếm", 28, T.cyan, bold=True)` | Theme bất biến, tham số theme cho nhãn, mono cho code, limit giới hạn chiều rộng |
| design.layout | `SafeFrame(margin=0.05).contains(obj)` | Camera 2D mặc định |
| components.common | `TitleBlock("Tìm kiếm")`, `Caption("Đã tìm thấy")` | Vùng tiêu đề và chú thích riêng |
| components.common | `self.page(1, "Bước đầu", body, "Quan sát", seconds=8, focus=[body[0]])` | Kế thừa Lesson, gọi header trước page. Focus theo thứ tự, seconds là mục tiêu tối thiểu |
| components.algorithms | `ArrayView([2, 5, 9])` | Mảng khác rỗng, chỉ số từ 0 |
| components.algorithms | `IndexPointer(array, 0, "L")` | Gọi self.play(pointer.move_to_index(2)) |
| components.algorithms | `RangeHighlight(array, 0, 2, T.green)` | Khoảng đóng, dựng sau khi đặt vị trí mảng |
| components.math | `MatrixView("X", [[1, 2]], focus=0, precision=0)` | Đánh dấu hàng, rows[i] truy cập hàng |
| components.ml | `TokenRow(["Mèo", "ngủ"], focus=1)` | details tùy chọn cùng số phần tử |
| components.diagrams | `flow(FlowNode("A"), FlowNode("B"))` | flow tự xếp ngang và nối bằng FlowEdge(a, b) |
| components.diagrams | `CodePanel(["x = 1", "print(x)"], active=1)` | Đánh dấu một dòng từ chỉ số 0 |

Xem [Binary Search](../examples/binary-search/scene.py), [Self-Attention](../examples/self-attention/scene.py) và [luồng xử lý](../examples/workspace-explainer/scene.py). Nếu mở rộng API, thêm test ở tests/unit/test_library.py và kiểm tra với nhiều độ dài nhãn.
