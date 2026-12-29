# manim_master

Tạo video giải thích thuật toán, toán học, học máy và mã nguồn bằng Manim Community. Agent trong IDE nghiên cứu, viết kịch bản và xem lại hình ảnh. CLI chạy cục bộ, quản lý bản render và kiểm tra tệp. Không cần máy chủ hay khóa API để render.

## Chạy thử

Xem [hướng dẫn cài đặt](docs/getting-started.md) cho Ubuntu hoặc WSL2. Từ thư mục gốc sau khi cài thư viện hệ thống và uv, chạy

```sh
uv sync --locked
uv run viz doctor
uv run viz list
uv run viz preview examples/binary-search
uv run viz inspect examples/binary-search
```

Mở `outputs/examples/binary-search/preview/contact-sheet.png` và `video.mp4`. Các tệp sinh ra được Git bỏ qua. Sau khi clone cần render lại.

| Bài mẫu | Nội dung | Thời lượng gần đúng |
|---|---|---|
| [Tìm kiếm nhị phân](examples/binary-search/README.md) | Con trỏ, khoảng tìm kiếm, trường hợp thất bại | 65 giây |
| [Self-Attention](examples/self-attention/README.md) | Từ embedding đến vector ngữ cảnh | 140 giây |
| [Từ yêu cầu đến video](examples/workspace-explainer/README.md) | Luồng thực thi của workspace này | 110 giây |

## Giao việc cho agent

Mở thư mục gốc trong IDE. Xem [tích hợp agent](docs/agent-integration.md) hoặc đưa trực tiếp [AGENTS.md](AGENTS.md) vào ngữ cảnh.

> Tạo video tiếng Việt giải thích Merge Sort cho sinh viên năm nhất. Dùng tám số, giữ màu theo từng nửa và minh họa bước trộn. Kiểm tra preview và bàn giao MP4 cùng storyboard.

> Đọc luồng gọi từ hàm chính trong thư mục tôi cung cấp. Lập bảng bằng chứng rồi tạo video giải thích luồng dữ liệu. Ghi rõ các nhánh chưa xác minh.

## Tạo dự án thủ công

```sh
uv run viz new merge-sort
uv run viz check projects/merge-sort
```

Mẫu mới có cảnh kiểm tra chữ và công thức. Hoàn thiện research.md, storyboard.md, scene.py và chỉnh thời lượng cùng mốc QA trong project.toml trước khi render nội dung thật.

```sh
uv run viz preview projects/merge-sort
uv run viz inspect projects/merge-sort
# Kiểm tra ảnh và nội dung, sửa lỗi rồi chạy lại nếu cần.
uv run viz render projects/merge-sort
uv run viz inspect projects/merge-sort --profile final
```

Ghi đánh giá vào review.md. Xem [quy trình](docs/workflow.md), [tiêu chí QA](docs/quality-assurance.md), [danh mục component](docs/component-catalog.md), [thiết kế](docs/design-guidelines.md), [phân tích mã](docs/source-analysis.md), [kiến trúc](docs/architecture.md), [lựa chọn engine](docs/engine-selection.md) và [xử lý lỗi](docs/troubleshooting.md).

## Kiểm thử

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Các bài mẫu dùng hình học, chữ và công thức sinh bằng code, không có nhạc hay lời thoại. Kiểm tra quyền sử dụng trước khi thêm tài nguyên bên ngoài. Repository chưa chọn giấy phép phát hành.

Xem [ghi chú về dependency và nguồn tham khảo](docs/dependency-notes.md).
