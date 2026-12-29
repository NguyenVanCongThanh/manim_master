from vizworkspace.components.common import Lesson
from vizworkspace.components.diagrams import CodePanel, FlowNode, flow
from vizworkspace.design.theme import T


class Main(Lesson):
    def construct(self):
        self.header("Từ yêu cầu đến video", "03    /    KIẾN TRÚC WORKSPACE")

        def path(i, title, items, caption):
            diagram = flow(
                *(
                    FlowNode(a, b, c)
                    for (a, b), c in zip(items, (T.cyan, T.purple, T.green), strict=True)
                )
            )
            self.page(i, title, diagram, caption, focus=list(diagram[0]))

        def code(i, title, lines, active, caption):
            panel = CodePanel(lines, active)
            self.page(i, title, panel, caption, focus=[panel[1][active]])

        path(
            1,
            "Ai điều phối quá trình?",
            [("Yêu cầu", "Binary Search"), ("Agent", "AGENTS.md"), ("Kỹ năng", "SKILL.md")],
            "Agent đọc hướng dẫn và chọn kỹ năng lập kế hoạch trong IDE.",
        )
        path(
            2,
            "Khởi tạo một dự án",
            [("viz new", "cli.run"), ("Sao chép", "project.create"), ("Thư mục", "projects/demo")],
            "Lệnh tạo dự án sao chép mẫu Manim rồi thay mã định danh.",
        )
        path(
            3,
            "Từ ý tưởng đến mã nguồn",
            [
                ("Nghiên cứu", "research.md"),
                ("Kịch bản", "storyboard.md"),
                ("Lập trình", "scene.py"),
            ],
            "Agent soạn kịch bản và viết cảnh. CLI chỉ chạy các bước được gọi.",
        )
        code(
            4,
            "CLI nhận lệnh tạo bản xem trước",
            [
                "$ uv run viz preview projects/demo",
                "p = load(args.name)",
                "return str(render(p, args.profile))",
            ],
            1,
            "Trong cli.run, load kiểm tra dự án trước khi gọi bộ render.",
        )
        path(
            5,
            "Chọn đúng cảnh để render",
            [("Cấu hình", "project.toml"), ("Điểm vào", "scene.py"), ("Lớp cảnh", "Main")],
            "project.load đọc TOML và kiểm tra định nghĩa lớp qua cây cú pháp Python.",
        )
        code(
            6,
            "Chạy Manim trong tiến trình riêng",
            [
                'sys.executable, "-m", "manim", "render"',
                "result = subprocess.run(",
                "    cmd, check=False, cwd=ROOT,",
                "    ...",
                ")",
            ],
            1,
            "runner.render chạy cảnh bằng Python của workspace và ghi log riêng.",
        )
        path(
            7,
            "Bảo vệ bản video trước",
            [("Tạm thời", "video.mp4"), ("Kiểm tra", "probe"), ("Xuất bản", "stage.rename")],
            "Video mới phải đạt kiểm tra kỹ thuật trước khi thay thư mục kết quả.",
        )
        code(
            8,
            "Kiểm tra đúng phiên bản",
            [
                "$ uv run viz inspect projects/demo",
                "sha = digest(video)",
                "data = probe(video, profile, p.duration)",
            ],
            1,
            "inspect đối chiếu mã băm của video và nguồn với manifest đã lưu.",
        )
        path(
            9,
            "Từ tệp MP4 đến bằng chứng",
            [("Giải mã", "PyAV"), ("Ảnh mẫu", "frames/*.png"), ("Ảnh tổng hợp", "contact-sheet")],
            "Agent xem các ảnh theo thời gian và đối chiếu với từng bước trong kịch bản.",
        )
        path(
            10,
            "Sửa lỗi trước khi bàn giao",
            [("Xem trước", "preview"), ("Đánh giá", "inspect"), ("Chỉnh sửa", "scene.py")],
            "Nếu chữ bị che, agent sửa bố cục rồi chạy lại preview và inspect.",
        )
        path(
            11,
            "Kiểm tra lại ở độ phân giải cuối",
            [
                ("Kết xuất", "viz render"),
                ("Xác minh", "inspect · final"),
                ("Bàn giao", "MP4 + source"),
            ],
            "Kiểm tra cả nội dung lẫn hình ảnh ở 1080p trước khi ghi kết quả review.",
        )
