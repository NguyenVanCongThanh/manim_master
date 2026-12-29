# Khảo sát GitHub mẫu — Requests

Mục tiêu là lần theo đường đi của requests.get từ API công khai đến bước gửi. Chỉ đọc [README](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/README.md), [Apache License](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/LICENSE) và hai module tại commit c184a0aa7339f34552864ca8adcd1b9b5191e9ea.

| Bằng chứng tĩnh | Vị trí | Storyboard thử nghiệm |
|---|---|---|
| get chuyển phương thức GET cho request | [api.py 74–87](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/api.py#L74-L87) | 0–6s, URL đi vào get |
| request gọi session.request | [api.py 24–71](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/api.py#L24-L71) | 6–12s, chuyển sang Session |
| Session.request chuẩn bị rồi gọi send | [sessions.py 557–651](https://github.com/psf/requests/blob/c184a0aa7339f34552864ca8adcd1b9b5191e9ea/src/requests/sessions.py#L557-L651) | 12–24s, chuyển request thành prepared request rồi đưa tới send |

Chỉ mô tả nhánh đi đến send khi các bước trước thành công. Chưa quan sát kết nối mạng, redirect hoặc thời gian chạy của thư viện. Không chạy code đích.
