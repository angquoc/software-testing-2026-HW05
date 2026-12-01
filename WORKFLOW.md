# Quy trình làm bài HW05: Performance Testing trên EShop

Tài liệu này là quy tắc của dự án cho skill `performance-testing`. Chỗ skill và tài liệu này khác nhau thì tài liệu này ưu tiên. Phiên làm bài đọc file này trước tiên.

Sinh viên: Nguyễn Thị Ánh Ngọc, MSSV `23120061`. Workflow: W3 Khách mới đăng ký rồi mua (bảng phân công ở mục 7.1 README repo nhóm `angquoc/software-testing-2026-HW02-group`).

## 1. Nguyên tắc chung

### 1.1 Oracle và phạm vi được đọc mã nguồn

- Được đọc mã nguồn backend EShop (`D:\Dang\Test\Homeworks\eshop-sut\backend`) để biết đặc điểm ảnh hưởng tải (khóa tài khoản, reset dữ liệu, dữ liệu trong RAM) và để phân loại đề xuất tối ưu ở Task 2.
- Assertion lấy từ đặc tả: `eshop-sut/api_specification.md` và `eshop-sut/README.md` (SRS). Mã nguồn không phải oracle: Hệ thống làm khác đặc tả là bug, không sửa assertion cho khớp.

### 1.2 AI-First, có người kiểm soát (đề §6)

- AI thiết kế và sinh test plan **từng bước** qua skill; sinh viên review, sửa và chịu trách nhiệm về plan cuối.
- Mọi bản AI giữ nguyên văn trong `ai_raw/`; bảng "Thay đổi so với bản AI" ghi AI sai gì và vì sao (đề yêu cầu: Prompt, giới hạn model, đặc thù endpoint).

### 1.3 Bằng chứng chạy thật (đề §11)

- Tên plan `23120061_{Load|Stress|Spike|Soak}_{YYYYMMDD}.jmx`; `.jtl` nộp nguyên; video có giọng sinh viên; hardware report có hostname `LAPTOP-HH13KAN9` (khớp các bài trước).
- Lần chạy chính thức do sinh viên chạy. AI không tạo, không sửa, không xóa file trong `results/`.
- Video Task 1 bắt buộc (đề §6, §11): Mỗi lần chạy chính thức Load, Stress, Spike phải quay từ trước khi gõ lệnh JMeter tới khi in "end of run", JMeter và Task Manager cùng khung hình, giọng sinh viên tiếng Việt. Tổng tối thiểu 6 phút, được chia mỗi kịch bản một clip. Quên quay thì phải chạy lại.

### 1.4 Phiên điều phối và phiên làm bài

- Phiên điều phối (`bcc9276a`, mở từ 28/11/2026): Kiểm kết quả của phiên làm bài, sửa skill, soạn commit message, xuất prompt log, Task 3.
- Phiên làm bài: Mở mới ở thư mục `HW05`, dùng skill `performance-testing` cho từng bước. Mở phiên mới thì báo session id cho phiên điều phối để thêm vào `tools/export_prompt_log.py`.

### 1.5 Phiên làm bài được đọc và không được đọc

| Được đọc | Không được đọc |
|---|---|
| Đề `2026.HW05.Performance Testing_En.pdf`, file này, `README.md`, file của skill | `CHECKLIST.md`, `_NOTES.md`, `prompt_log.*` |
| `eshop-sut/` (mã nguồn, đặc tả, hướng dẫn chạy) | Log phiên AI (`.jsonl`), bộ nhớ của phiên khác |
| README repo nhóm mục 7 (đọc bằng `gh` hoặc bản local `HW02/HW02_group/README.md`) | `HW05_chon_workflow/`, bài HW05 của thành viên khác |
| Mọi file trong `design/`, `test-plans/`, `data/`, `results/`, `analysis/`, `demo/` | |

## 2. Thư mục

| Vai trò trong skill | Task 1, workflow W3 | Demo skill (nhóm auth-heavy của W3) |
|---|---|---|
| `<work>` | `design/` | `demo/auth-heavy/` |
| `<plans>` | `test-plans/` | `demo/auth-heavy/test-plans/` |
| `<data>` | `data/` | `demo/auth-heavy/data/` |
| `<results>` | `results/` | `demo/auth-heavy/results/` |
| Thư mục phân tích (`analyze`, `verify`) | `analysis/` (`analysis/ai_raw/analysis.md`, `analysis/04_analysis.md`) | `demo/auth-heavy/` |

- Plan của demo đặt tên `23120061_DemoAuth_YYYYMMDD.jmx` để không lẫn với 3 plan chấm điểm; kiểm bằng `check_jmx.py check --no-name-check`.
- Chạy thử ghi vào `_try/` ở thư mục gốc (bị `.gitignore` chặn).
- Ảnh của mỗi lần chạy chính thức để cùng thư mục kết quả của kịch bản đó.

## 3. Môi trường

| Thành phần | Giá trị |
|---|---|
| Hệ thống | EShop backend, `D:\Dang\Test\Homeworks\eshop-sut\backend`, commit `85af3ba`, `http://localhost:3000` |
| Node | 24.11.0 |
| JMeter | 5.6.3, `C:\tools\apache-jmeter-5.6.3\bin` (đã có trong PATH user) |
| Java | 21.0.10 |
| Python | 3.12 (pandas, numpy, psutil có sẵn) |

Bật backend (lần chạy chính thức: Trong một cửa sổ PowerShell riêng, để thấy `node.exe` trong Task Manager):

```
cd D:\Dang\Test\Homeworks\eshop-sut\backend
node server.js
```

Reset giữa các lần chạy, chọn theo việc cần:

| Cách | Làm gì | Mất gì | Đã thử |
|---|---|---|---|
| Restart backend | Tắt (Ctrl+C) và bật lại `node server.js` | DB seed lại từ đầu (tài khoản tự đăng ký, đơn hàng), giỏ hàng trong RAM | Có (29/11: DB seed lại khi khởi động) |
| Chỉ mở khóa tài khoản | Ở thư mục `backend`: `python -c "import sqlite3; c=sqlite3.connect('database.sqlite'); c.execute('UPDATE users SET login_attempts=0, locked_until=NULL'); c.commit()"` | Không | Có (29/11, backend đang chạy: Tài khoản bị khóa trả 403, sau lệnh đăng nhập lại được 200) |
| Chờ hết thời gian khóa | Chờ quá thời gian khóa trong mã | Không | Chưa |

Trước mỗi lần chạy chính thức ghi lại cách reset đã dùng (đề yêu cầu).

## 4. Thứ tự làm

1. `workload` (Task 1, cả ba kịch bản), `data`.
2. Load: `plan`, `review`, `run`. Skill được sửa trong lúc làm Load (mục 7).
3. Stress: `plan` (từ plan Load đã review), `review`, `run`.
4. Spike: `plan`, `review`, `run`.
5. Soak: Chạy plan Load đã review bằng `-J` (D1).
6. `analyze`, `verify` (Task 2).
7. `bugs` (gom từ mọi bước).
8. Task 3, hardware report, video, báo cáo: Phiên điều phối cùng sinh viên.

## 5. Commit

Định dạng và phạm vi theo mục 3 và mục 7.3 README repo nhóm: `[<phạm vi>][<bước>] <Verb> <nội dung>`, tiếng Anh, động từ mệnh lệnh, không dấu chấm cuối. Bản AI thêm đuôi `(AI draft)`.

| Bước của skill | Commit |
|---|---|
| `workload` | `[T1][design] Add AI workload model (AI draft)`, rồi `[T1][design] Review workload model and scenario parameters` |
| `data` | `[T1][data] Add CSV test data (AI draft)`, rồi `[T1][data] Review CSV test data` |
| `plan` | `[Load][plan] Add AI-generated load test plan (AI draft)` (tương tự `Stress`, `Spike`, `Soak`) |
| `review` | `[Load][review] <Verb> <nội dung sửa chính>` |
| `run` | `[Load][run] Add load run logs, HTML report and screenshots`, rồi `[Load][result] Record load results` |
| `analyze` | `[T2][analysis] Add AI analysis of JTL logs (AI draft)` |
| `verify` | `[T2][review] Correct misread metrics with raw JTL values`, `[T2][optimize] Classify AI optimization proposals` |
| `bugs` | `[T1][bugs] Report bugs found under load` |
| Skill | `[skill] <Verb> ...`; demo skill `[skill][demo] <Verb> ...` |

Mỗi commit một việc. AI không tự commit; đưa message và lệnh, sinh viên duyệt.

## 6. Bug report và GitHub Issues

Theo mục 7.4 README repo nhóm: Tiêu đề `[MSSV][FR-xx][API][Load|Stress|Spike|Soak] ...`, label `hw: HW05`, `platform: api`, `scenario: *`, `kind: performance` cho vấn đề hiệu năng, thang severity của HW05. Bug đã có issue thì bình luận vào issue cũ.

## 7. Agent Skill

- Nguồn chính: `skills/performance-testing/`. Bản để phiên mới nạp: `HW05/.claude/skills/performance-testing/` (Claude Code chỉ nạp skill trong `.claude/skills/` của thư mục mở phiên, không tìm ở thư mục cha; `.claude/` bị chặn bằng `.git/info/exclude` nên không lên repo). Sau mỗi lần sửa: Chép sang và kiểm bằng `diff -r`.
- Thứ tự: Dùng skill làm Task 1 Load của W3 và sửa skill theo những gì gặp; dùng tiếp cho Stress, Spike; rồi quay video dùng skill trọn nhóm auth-heavy của W3 (`POST /api/register`, `POST /api/login`, `GET /api/users/me`) ở `demo/auth-heavy/`.
- Sửa skill trong lúc làm bài: Sinh viên chuyển ý kiến cho phiên điều phối; phiên điều phối sửa skill, ghi vào `references/lessons.md` mục "Rút từ lần làm thật" nếu là bài học, đồng bộ. Phiên làm bài đọc lại file skill vừa sửa trước khi làm tiếp (nội dung đã nạp không tự cập nhật).

## 8. Định dạng văn bản

- Tiếng Việt; tên request, tên biến, commit tiếng Anh.
- Không dùng dấu `—`, `–` và `·`; chữ đầu sau dấu `:` viết hoa.
- Mọi file Markdown nộp bài có bản PDF (`python tools/md_to_pdf.py`).

## 9. Quyết định còn mở

| Mã | Quyết định | Chốt ở |
|---|---|---|
| D1 | Soak có thành plan thứ tư `23120061_Soak_YYYYMMDD.jmx` không, hay chạy plan Load lâu hơn | Đã chốt ở `workload` (30/11/2026): Chạy plan Load lâu hơn bằng `-J`, không có plan thứ tư (`design/01_workload.md` mục 5) |
| D2 | Lần chạy chính thức chạy GUI hay non-GUI; video quay cửa sổ nào cùng Task Manager | Đã chốt trước `run` của Load (30/11/2026): Cả ba kịch bản chạy non-GUI. Video quay terminal JMeter (dòng `summary` mỗi 30 giây) cùng Task Manager; sau mỗi lần chạy quay thêm HTML report và plan mở trong GUI có `.jtl` nạp vào listener của plan đó (cũng là ảnh listener) |
| D3 | Bước `analyze` có cho AI đọc mã backend không | Đã chốt ở `analyze` (01/12/2026): Cho đọc mã backend (`eshop-sut/backend`) để đối chiếu nguyên nhân và đề xuất tối ưu với mã thật |
