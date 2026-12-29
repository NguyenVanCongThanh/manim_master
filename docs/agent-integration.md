# Tích hợp IDE

Mở toàn bộ repository. [Codex](https://developers.openai.com/codex/skills/) và [Antigravity](https://antigravity.google/docs/skills) đọc .agents/skills. [Claude Code](https://code.claude.com/docs/en/skills) đọc CLAUDE.md và các symlink tương đối trong .claude/skills. Nếu công cụ không nhận symlink, yêu cầu agent đọc trực tiếp AGENTS.md và skill phù hợp.

Thử trong phiên mới với yêu cầu “Lập storyboard cho tìm kiếm tuyến tính, nêu project path và lệnh preview, chưa viết code”. Kết quả cần có điều kiện dừng, trạng thái con trỏ, mục tiêu học và lệnh kiểm tra. Sau đó yêu cầu agent mô tả một frame cụ thể để xác minh khả năng xem ảnh.

Kiểm tra tự động xác minh bốn manifest skill và liên kết. Đây là workspace được xây dựng trong Codex. Việc tự khám phá trong phiên mới của từng IDE cần được kiểm tra riêng trên runtime tương ứng. Không yêu cầu MCP, dịch vụ AI riêng hoặc indexing server.

Trong phiên kiểm tra WSL2, API skills/list của Codex app-server đã liệt kê codebase-explainer, manim-animation, visual-qa và visualization-planner từ chính workspace. Các liên kết Claude Code đã qua kiểm tra filesystem. Chưa kiểm chứng tự kích hoạt trong Claude Code và Antigravity.
