# Bug report: Demo nhóm auth-heavy của W3 (DemoAuth)

Trạng thái: AI soạn (bước `bugs` của skill), sinh viên duyệt nội dung và cho phép AI chạy lệnh đăng. Đã đăng 2026-12-01: Issue [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121). Nội dung trên GitHub giống `issue_drafts/01_password_in_response.md`. Ảnh `screenshots/password_in_response.png` do sinh viên chụp và tải lên GitHub; AI đối chiếu MD5 ảnh tải về từ link với ảnh trong `screenshots/` (khớp, `03f8f3e7128d49da59de36465d557167`) rồi gắn vào mục Ảnh chụp của issue.

Repo Issues: https://github.com/angquoc/software-testing-2026-HW02-group/issues

Nguồn:
- `demo/auth-heavy/02_review.md`, `03_results.md`, `04_analysis.md` (bản đã chốt).
- `WORKFLOW.md` mục 6; README repo nhóm mục 7.4 (tiêu đề, label, thang severity).
- `eshop-sut/api_specification.md` mục 1.2, 2.1; `eshop-sut/README.md` FR-19, mục 9 SEC-01.
- Tái hiện bằng `curl.exe` do sinh viên chạy lúc 16:50 ngày 01/12/2026.

Issue đã có trên repo nhóm, kiểm ngày 2026-12-01 bằng `gh issue list --state all`, tìm theo từ khóa (`password`, `mật khẩu`, `plaintext`, `SEC-01`, `users/me`, `login`, `lộ`, `trả về`, `hash`) và label `hw: HW05`. Chưa có issue nào về việc response trả mật khẩu. Gần nhất là #92 (ô Mật khẩu trên Web là `type="text"`), khác chỗ.

## Đề xuất

| # | Phát hiện | Loại | Severity | Issue | Kịch bản, số thread | Bằng chứng |
|---|---|---|---|---|---|---|
| 1 | `POST /api/login` và `GET /api/users/me` trả về trường `password` dạng rõ (trái SEC-01) | Chức năng (bảo mật) | High | Tạo mới: [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121) (`issue_drafts/01_password_in_response.md`) | Load DemoAuth 100 thread (3.842 login, 3.841 `me`, đều 200); tái hiện bằng request đơn lẻ | `server.js:35`, `:52`, `:113-114`; response của `curl.exe` (login `Content-Length` 376, `me` 194, cả hai có `"password":"Bug@Demo2026"`); ảnh `screenshots/password_in_response.png` |

Chọn severity theo thang HW05 (README repo nhóm mục 7.4), đi lần lượt từng câu:

- Câu 1 (backend dừng, mất hay hỏng dữ liệu, ghi sai khi nhiều người dùng cùng lúc): Không.
- Câu 2 (lỗi response hoặc sai chức năng ngay ở mức tải dự kiến, kịch bản Load): Có. Mọi response login và `me` đều đi qua cùng dòng mã trả nguyên bản ghi `users`. Chọn `severity: high`, cùng mức với #92.

Tiêu đề và label (sinh viên chốt phương án a):

- Tiêu đề: `[23120061][FR-02][API][Load] POST /api/login và GET /api/users/me trả về mật khẩu dạng rõ của người dùng`
- Label: `bug`, `severity: high`, `pool: A`, `platform: api`, `scenario: load`, `hw: HW05`. Không gắn `kind: performance`.
- Nội dung: `issue_drafts/01_password_in_response.md`, theo template Bug report của repo nhóm.

## Phát hiện không báo

| Phát hiện | Lý do không báo |
|---|---|
| Vấn đề hiệu năng | Không có: Pha giữ 0 lỗi, p95 cao nhất 6 ms so với ngưỡng 800 ms (`03_results.md`) |
| Cụm mẫu chậm giây 152 tới 157 (p95 register của khoảng 30 giây lên 18 ms) | Trùng lúc chụp ảnh Task Manager; vẫn rất xa ngưỡng (`04_analysis.md` mục 2.5) |
| #90, #91 (khóa tài khoản); #44 tới #49 (register không kiểm FR-01) | Workflow không đăng nhập sai và CSV luôn hợp lệ, nên không có số liệu mới để bình luận |
| #119 (chậm dần trên đường ghi SQLite, FR-03) | Endpoint của thành viên khác; DemoAuth ở 54 RPS không thấy chậm dần, không có gì bổ sung |
| Đọc dư 59 dòng CSV so với số lần register | Do JMeter khi hết `duration`, không phải lỗi hệ thống (`03_results.md` mục Lỗi) |

## Ảnh trang Issues

Trang Issues của repo nhóm lọc theo `is:issue state:open label:"hw: HW05"`, chụp sau khi đăng #121 (sinh viên chụp):

![Issues](issues_hw05.png)
