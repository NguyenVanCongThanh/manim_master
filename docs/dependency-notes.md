# Thành phần bên ngoài

Phiên bản Python cụ thể được giữ trong uv.lock. Xem metadata và các tệp license đi kèm bản cài nếu cần đóng gói lại. Những ghi chú này phản ánh môi trường đã kiểm tra trên WSL2.

| Thành phần | Thông tin từ bản cài | Phạm vi |
|---|---|---|
| Manim Community, ManimPango | MIT | Dựng hình và chữ |
| pycairo | LGPL-2.1-only hoặc MPL-1.1 | Cairo bindings |
| NumPy | BSD-3-Clause kèm thành phần khác | Tính toán |
| PyAV | BSD-3-Clause | Giải mã |
| Pillow | MIT-CMU | Ảnh QA |
| FFmpeg bản conda-forge tại máy kiểm thử | GPL phiên bản 3 trở lên theo ffmpeg -L | Công cụ bên ngoài |
| pytest, Ruff | MIT | Kiểm tra |

Các video sử dụng font do hệ thống cung cấp, nét vector và dữ liệu minh họa tự tạo. Không đưa bộ cài dependency, tệp font hay asset của các dự án tham khảo vào source. Xem điều khoản cụ thể của từng bản build nếu phân phối binary, font hoặc đóng gói thư viện. Không gán giấy phép cho toàn bộ repository trong MVP.

## Nguồn thiết kế

- [Manim](https://docs.manim.community/en/stable/) cho Scene, Cairo, MathTex, cấu hình và CLI.
- [Agent Skills](https://agentskills.io/specification) cho cấu trúc skill và nạp tài liệu theo nhu cầu.
- [manim-ai-agent](https://github.com/MrTsepa/manim-ai-agent) và [ManimFlow](https://github.com/theabbie/ManimFlow) cho ý tưởng vòng kiểm tra, sửa và render.
- [manim-skill](https://github.com/awesome-skills/manim-skill), [animation-skills](https://github.com/Hmzbo/animation-skills) và [manim-mcp](https://github.com/paulnegz/manim-mcp) cho cách tách kỹ năng, hướng dẫn và công cụ.
