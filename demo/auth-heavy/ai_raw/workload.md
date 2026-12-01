# Demo nhóm auth-heavy của W3 workload: Phạm vi, workflow, tham số, ngưỡng (bản AI)

- Bước: `workload`
- Thời gian tạo: 2026-12-01 15:07 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: `WORKFLOW.md` (mục 2, 3, 5, 9); `design/01_workload.md` (bản chốt của W3, mục 1 bước 1 đến 3, mục 2, 3, 6, 8, 9, 10); `design/03_results.md` (Load và Stress của W3); `eshop-sut/api_specification.md` mục 1.1, 1.2, 2.1; `eshop-sut/README.md` FR-01, FR-02, FR-04; `eshop-sut/backend/server.js`, `database.js` (commit `85af3ba`); plan đã review `test-plans/23120061_Load_20261130.jmx` (chỉ xem cấu trúc); cấu hình máy đọc bằng `Get-CimInstance` lúc 15:00
- Đã sửa trước khi giao: Không
- WARN còn lại: `check_jmx.py format` báo 2 WARN "chữ thường sau dấu hai chấm" (dòng có `p95` và dòng có `` `POST /api/login` ``), đều là tên có cách viết cố định nên để nguyên

## Quyết định của sinh viên trước khi viết

| Câu | Chọn | Nội dung |
|---|---|---|
| 1 | A | Mỗi vòng là một khách mới: Register, login, `me` (bước 1 đến 3 của W3) |
| 2 | Đúng cả 10 điểm | Danh sách đặc điểm hệ thống ở mục 2, không thêm |
| 3 | A | `duration` của plan tối đa 240 giây (ramp-up 60 giây, giữ 180 giây) để đoạn quay dưới 5 phút |
| 4 | Đúng | Máy `LAPTOP-HH13KAN9`, JMeter và backend chạy chung máy như Task 1 |
| 5 | A | Dùng lại ngưỡng Load của W3: p95 mỗi label ≤ 800 ms, error ≤ 1%, so trên pha giữ ổn định |
| 6 | A | Dùng lại quyết định đã chốt ở W3, ghi nguồn |

## Giả định

- GĐ-01: Think-time giống W3 (`design/01_workload.md` mục 3): 1 đến 3 giây sau register, không nghỉ sau login, 2 đến 5 giây sau `me`. Think-time ngắn hơn người thật để đạt mức tải mong muốn với số thread JMeter (W3 GĐ-01).
- GĐ-02: Thời gian phản hồi của 3 request tổng khoảng 5 ms mỗi vòng, theo Avg pha giữ của Load W3 (3,3 + 1,1 + 0,7 ms, `design/03_results.md` mục Load). Chỉ dùng để ước tính RPS.
- GĐ-03: Trước lần chạy chính thức restart backend (DB seed lại), nên email chỉ cần duy nhất trong một lần chạy (W3 GĐ-04).
- GĐ-04: Thư mục kết quả của lần chạy chính thức là `demo/auth-heavy/results/DemoAuth/`, theo mẫu `<results>/<kịch bản>/` của skill.
- GĐ-05: Cỡ `.jtl` ước tính theo 250 byte mỗi dòng (mặc định của skill); Load W3 thực tế khoảng 133 byte mỗi dòng (`design/03_results.md`), nên số thật có thể chỉ khoảng một nửa.
- GĐ-06: Vòng bị cắt khi hết `duration` không sinh dòng TX và không tính là lỗi (đã thấy ở Load W3: Chênh đúng bằng số thread).

## Câu hỏi cho sinh viên

- CH-workload-01: Số thread của DemoAuth. Phương án: a. 100 thread, bằng tải dự kiến của W3 (W3 CH-workload-02), nhưng mỗi người chỉ làm phần auth nên số request auth mỗi giây cao hơn Load W3 khoảng 3,3 lần (register 18,2 lần mỗi giây so với 5,53); b. 30 thread, cho số register mỗi giây (khoảng 5,45) gần bằng Load W3, số đo so thẳng được với Load W3; c. 300 thread (register khoảng 54,5 lần mỗi giây), gần mức bậc 1200 thread của Stress W3 (khoảng 66 lần mỗi giây, p95 Tổng 125 ms) nên có thể thấy thời gian phản hồi tăng. Đề xuất: a, vì giữ đúng số người dùng đồng thời đã chốt cho Load ở W3, và vẫn là mức Load chứ không phải stress.
- CH-workload-02: Listener của plan DemoAuth. Phương án: a. Aggregate Graph (`StatGraphVisualizer`): Loại chưa dùng ở 3 plan Task 1, bảng có p90, p95, p99 và biểu đồ cột theo label, dễ nhìn trong video; b. Aggregate Report như plan Load W3; c. Summary Report: Chưa dùng, nhưng không có p95 để so với ngưỡng. Đề xuất: a. Aggregate Graph chưa chạy thử với `.jtl` trên máy này, bước `review` kiểm.
- CH-workload-03: Có gom 3 request vào Transaction Controller không. Phương án: a. Có, tên `TX DemoAuth journey`, `parent` = `false`, `includeTimers` = `false`, như plan Load W3: Đo thời gian cả hành trình auth và đếm vòng hoàn tất; thêm khoảng 3.700 dòng vào `.jtl`; b. Không. Đề xuất: a, vì giữ cấu trúc của plan Load W3 đã review và có số vòng hoàn tất để kiểm vòng dở dang.

## 1. Phạm vi

Chỉ nhóm auth-heavy của W3. Workflow này **không** phủ read-heavy và transactional; đây là demo skill, không phải plan chấm điểm của Task 1.

| # | Label | Method, đường dẫn | Nhóm endpoint | Header | Dữ liệu vào | Lấy ra | Oracle |
|---|---|---|---|---|---|---|---|
| 1 | `POST /api/register` | `POST /api/register` | Auth-heavy | `Content-Type: application/json` | CSV: `name`, `email` (duy nhất), `password` | `user_id` = `$.id` | API spec 1.1: 200, `{"message": "User registered successfully", "id": n}`; FR-01 |
| 2 | `POST /api/login` | `POST /api/login` | Auth-heavy | `Content-Type: application/json` | `email`, `password` của bước 1 | `token` = `$.token` | API spec 1.2: 200, có `token` và `user`; FR-02 |
| 3 | `GET /api/users/me` | `GET /api/users/me` | Auth-heavy | `Authorization: Bearer ${token}` | | | API spec 2.1 (mục 2 yêu cầu token); FR-04 (chỉ hồ sơ của chính mình) |

Nguồn: `design/01_workload.md` mục 1, bước 1 đến 3. Không có `Content-Type` thì backend không đọc body (đặc điểm 9).

Assertion (bước `plan` chi tiết hóa):

| # | Assertion | Căn cứ |
|---|---|---|
| 1 | Mã 200; `$.message` = `User registered successfully`; có `$.id` | API spec 1.1 |
| 2 | Mã 200; có `$.token`; `$.user.email` = `${email}`; `$.user.id` = `${user_id}` | API spec 1.2. So `user.id` để bắt trường hợp login vào tài khoản trùng email cũ (đặc điểm 2) |
| 3 | Mã 200; `$.id` = `${user_id}`; `$.email` = `${email}`; `$.name` = `${name}` | FR-04. Body rỗng cũng là lỗi (đặc điểm 7) |

- Mỗi request có từ 2 kiểm tra body trở lên, nên bước `plan` dùng một Response Assertion mã trạng thái và một JSR223 Assertion gom các trường, như plan Load W3 sau review (`design/02_review.md` mục Load; `jmeter-patterns.md` mục 6).
- Không dùng Duration Assertion; ngưỡng thời gian so ở bước phân tích.

## 2. Đặc điểm hệ thống ảnh hưởng tải

Sinh viên đã xác nhận cả 10 điểm (câu 2).

| # | Hiện tượng | Nguồn | Hệ quả cho thiết kế |
|---|---|---|---|
| 1 | Mỗi lần bật backend, DB bị xóa và seed lại (2 tài khoản seed) | `database.js:13-21`, `:84-111` | Restart trước lần chạy chính thức; email chỉ cần duy nhất trong một lần chạy |
| 2 | Cột `email` không UNIQUE, không có index; login chạy `SELECT * FROM users WHERE email = ?` (quét cả bảng) | `database.js:50-61`, `server.js:35` | Mỗi vòng thêm 1 dòng `users`, login chậm dần theo số vòng. Email lặp thì login lấy dòng đầu: Assertion bước 2 so `user.id` |
| 3 | Register không kiểm FR-01: Email trùng, sai định dạng, mật khẩu yếu vẫn trả 200 | `server.js:20-30` | Dữ liệu CSV phải tự đạt FR-01; hệ thống không bắt hộ. Không đo đường lỗi đăng ký dưới tải |
| 4 | Khóa tài khoản trong mã khác FR-02: Sai tăng 2, khóa khi từ 3, khóa 180 giây, trả 403 (FR-02: Tăng 1, từ lần sai thứ 3, 30 giây). Đã có issue #90, #91 | `server.js:40-44`, `:54-63` | Không có bước sai mật khẩu; chi tiết ở mục 8 |
| 5 | Login thành công vẫn chạy `UPDATE users` | `server.js:47-50` | Login là request ghi. Mỗi vòng có 2 thao tác ghi DB (INSERT, UPDATE) và 1 đọc |
| 6 | JWT không có hạn dùng, secret cố định | `server.js:9`, `:51` | Token của lần chạy trước vẫn hợp lệ sau restart và id có thể trỏ sang người khác: Chỉ dùng token lấy trong cùng vòng |
| 7 | `GET /api/users/me` bỏ qua lỗi DB, không tìm thấy user vẫn trả 200 | `server.js:112-116` | Assertion bước 3 kiểm `id`, `email`, `name` trong body |
| 8 | Thiếu token trả 401, token sai trả 403 | `server.js:100-110` | 403 có hai nghĩa: Ở `POST /api/login` là bị khóa, ở `GET /api/users/me` là token sai. Khi đọc `.jtl` tách theo label |
| 9 | `bodyParser.json()` chỉ đọc body có `Content-Type: application/json` | `server.js:12` | Bước 1, 2 gửi header này (mục 1) |
| 10 | Một tiến trình Node, một kết nối SQLite; không có rate limit | `server.js:570`, `database.js:5`; `server.js` chỉ có middleware `cors`, `bodyParser` | INSERT và UPDATE đi tuần tự; quá tải thấy ở thời gian phản hồi, không thấy ở mã 429 |

## 3. Workflow của một người dùng ảo

Mỗi vòng là một khách mới, đi trọn 3 request (câu 1). Lỗi ở một bước thì bỏ phần còn lại của vòng (`on_sample_error` = `startnextloop`), vì bước 2 cần `email`, `user_id` của bước 1 và bước 3 cần `token` của bước 2.

| # | Request | Think-time sau bước này | Vì sao |
|---|---|---|---|
| 1 | `POST /api/register` | 1 đến 3 giây | Chuyển từ form đăng ký sang form đăng nhập (FR-01: Đăng ký xong chuyển tới trang Đăng nhập) |
| 2 | `POST /api/login` | Không | Ứng dụng tự gọi hồ sơ ngay sau khi đăng nhập |
| 3 | `GET /api/users/me` | 2 đến 5 giây | Xem trang hồ sơ; hết vòng, vòng sau là một khách mới |

- Think-time đặt bằng Flow Control Action có Uniform Random Timer con, ngay sau bước 1 và bước 3, như plan Load W3 (`Think 1-3 s after register`, `Think 2-5 s after profile`). Không đặt timer ở cấp thread group.
- Trung bình mỗi vòng nghỉ 2 + 3,5 = 5,5 giây.
- Cả 3 bước thuộc nhóm auth-heavy: Bước 1 ghi tài khoản mới (INSERT), bước 2 vừa quét bảng `users` vừa ghi (UPDATE), bước 3 kiểm JWT và đọc theo khóa chính. Bảng `users` lớn dần trong lúc chạy, nên login chịu tải tăng dần ngay trong một lần Load.

## 4. Tỉ lệ request

| Nhóm | Request | Số mỗi vòng | Tỉ lệ |
|---|---|---|---|
| Auth-heavy | Register, login, `me` | 3 | 100% |

- Mỗi label chiếm 1/3 số mẫu.
- Ghi / đọc DB: 2 / 1. Thực tế không phải ai đăng nhập cũng vừa đăng ký, nên tỉ lệ register cao hơn thực tế. Đây là đặc điểm của W3 (khách mới) và của phạm vi demo; ghi vào phần giới hạn khi báo kết quả.
- So với Load W3 cùng 100 thread: Mỗi vòng W3 dài khoảng 18 giây, vòng demo khoảng 5,5 giây, nên mỗi thread tạo số request auth mỗi giây gấp khoảng 3,3 lần.

## 5. Tham số kịch bản

Ước tính chung: Một vòng khoảng 5,5 giây nghỉ + 5 ms phản hồi (GĐ-02), tức khoảng 5,5 giây. Mỗi thread tạo 3 / 5,5 ≈ 0,545 request mỗi giây và 0,18 vòng mỗi giây. Chỉ đúng khi chưa quá tải (mô hình đóng).

`duration` của thread group tính từ lúc nhóm bắt đầu, gồm cả ramp-up (`lessons.md`, 30/11/2026).

| Kịch bản | Mục đích | Thread | Ramp-up | Giữ | Duration JMeter | Hình dạng | RPS pha giữ | Register mỗi giây | Số mẫu (không gồm TX) | Dòng TX | Cỡ `.jtl` | Tài khoản mới |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DemoAuth (Load) | Kiểm ngưỡng ở tải dự kiến cho nhóm auth-heavy | 100 (CH-workload-01) | 60 giây (giây 0 tới 60) | 180 giây (giây 60 tới 240) | 240 | 1 thread group theo thời gian | khoảng 54,5 | khoảng 18,2 | khoảng 11.450 | khoảng 3.700 | khoảng 3,8 MB (GĐ-05) | khoảng 3.800 |

Cách tính:

- Thread-giây: Ramp-up 100 × 60 / 2 = 3.000; giữ 100 × 180 = 18.000; tổng 21.000.
- Số mẫu: 21.000 × 0,545 ≈ 11.450. Số vòng bắt đầu (số tài khoản mới): 21.000 / 5,5 ≈ 3.820.
- Dòng TX (nếu CH-workload-03 chọn a): Số vòng trừ khoảng 100 vòng bị cắt lúc hết `duration` (GĐ-06), khoảng 3.720.
- Cỡ `.jtl`: (11.450 + 3.720) × 250 byte ≈ 3,8 MB; theo 133 byte mỗi dòng của Load W3 thì khoảng 2 MB. Xa giới hạn 100 MB mỗi file (W3 CH-workload-09).
- Phương án khác của CH-workload-01: 30 thread cho khoảng 16,4 RPS, 3.400 mẫu; 300 thread cho khoảng 164 RPS, 34.300 mẫu, 11.500 tài khoản.

Lý do từng con số:

- Ramp-up 60 giây, giữ 180 giây, `duration` 240: Câu 3. Với 100 thread, ramp-up 60 giây là khoảng 1,7 thread mỗi giây, đủ chậm để không thành spike.
- Thời lượng đoạn quay: Khoảng 10 giây JMeter khởi động trước mẫu đầu tiên (`lessons.md`, 29/11/2026) + 240 giây + vài giây tạo HTML report (`-e -o`, chưa đo), tức khoảng 4 phút 15 giây, dưới 5 phút.
- Dự kiến (giả thuyết, chưa đo): Ở Stress W3 bậc 400 thread, register khoảng 22 lần mỗi giây (400 / 18,1 giây mỗi vòng) mà p95 Tổng vẫn 4 ms, 0% lỗi (`design/03_results.md` mục Stress). Mức 18,2 lần mỗi giây của DemoAuth 100 thread thấp hơn, nên nhiều khả năng đạt ngưỡng với khoảng cách xa.
- Thread, ramp-up, `duration` đặt bằng `${__P(tên,mặc định)}` để chạy thử nhỏ ở bước `review` bằng `-J` mà không sửa plan.

Lệnh chạy chính thức (non-GUI theo D2), từ thư mục gốc `HW05`:

```
jmeter -n -t demo/auth-heavy/test-plans/23120061_DemoAuth_<YYYYMMDD>.jmx -l demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_<YYYYMMDD>.jtl -e -o demo/auth-heavy/results/DemoAuth/html -j demo/auth-heavy/results/DemoAuth/jmeter.log
```

Ngày trong tên plan lấy bằng lệnh shell lúc tạo plan ở bước `plan`.

## 6. Ngưỡng đạt

Đặc tả không có yêu cầu hiệu năng; dùng lại ngưỡng Load của W3 (câu 5, `design/01_workload.md` mục 6).

| Kịch bản | p95 mỗi label | Error % tối đa | Điều kiện khác | Căn cứ |
|---|---|---|---|---|
| DemoAuth (Load) | ≤ 800 ms | 1% | Tính trên pha giữ (giây 60 tới 240); backend không dừng; không có 403 ở `POST /api/login` | Slide AI-First trang 9 (p95 < 800 ms), trang 11 (error < 1%); W3 CH-workload-08 (bỏ ramp-up) |

- Báo thêm số của cả lần chạy (gồm ramp-up), như `design/03_results.md`.
- Lỗi do khóa tài khoản (403 ở bước 2) và lỗi token (401, 403 ở bước 3) đếm riêng, không gộp với lỗi do tải.
- Nếu CH-workload-03 chọn a: Dòng TX không tính vào Total và không so ngưỡng (ngưỡng là p95 mỗi label), chỉ báo để tham khảo.

## 7. Listener

| Plan | Listener | `guiclass` | Vì sao |
|---|---|---|---|
| `23120061_DemoAuth_<YYYYMMDD>.jmx` | Aggregate Graph (CH-workload-02) | `StatGraphVisualizer` | Chưa dùng ở 3 plan Task 1 (Load: Aggregate Report; Stress: View Results Tree chỉ hiện lỗi; Spike: Response Time Graph). Có p95 mỗi label để so ngưỡng và biểu đồ cột để quay video |

- Chạy non-GUI thì listener không hiện gì. Ảnh listener: Mở plan trong GUI, nạp `.jtl` của lần chạy chính thức vào listener (D2).
- Aggregate Graph, giống Aggregate Report, có thể cộng dòng TX vào TOTAL (đã gặp với Aggregate Report ở Load W3, `lessons.md` 30/11/2026). Số trong báo cáo lấy từ HTML report hoặc `summarize_jtl.py`.

## 8. Khóa tài khoản và reset

Hành vi khóa: Đặc điểm 4.

Tránh khóa dưới tải (theo `design/01_workload.md` mục 8):

- Mỗi vòng đăng ký một tài khoản mới và chỉ dùng tài khoản đó; không thread nào dùng chung tài khoản; không dùng 2 tài khoản seed.
- Chỉ gửi đúng mật khẩu đã đăng ký (cùng dòng CSV); không có bước sai mật khẩu.
- Register lỗi thì bỏ phần còn lại của vòng (`startnextloop`), không login bằng tài khoản chưa tạo.
- Email không lặp trong một lần chạy: CSV chứa email đặt `Recycle on EOF` = `False`, `Stop thread on EOF` = `True`.
- Hệ quả của `Stop thread on EOF`: Hết dòng thì thread dừng, tải tụt mà không có lỗi nào. Số dòng phải lớn hơn số vòng lớn nhất. Cận trên khi mọi thread chạy đủ 240 giây: 100 × 240 / 5,5 ≈ 4.360 vòng. Lần chạy hỏng của Stress W3 cho thấy lỗi kết nối hàng loạt có thể đốt hàng nghìn dòng mỗi giây (`lessons.md`, 01/12/2026), nên cần dư nhiều; số dòng cụ thể chốt ở bước `data`. Khi phân tích kiểm cột `allThreads` không tụt trước giây 240.

Phát hiện trong `.jtl`: `POST /api/login` có `responseCode` 403 là bị khóa, 401 là sai thông tin. `GET /api/users/me` có 401 là thiếu token, 403 là token sai (đặc điểm 8).

Reset trước lần chạy chính thức (`WORKFLOW.md` mục 3):

1. Tắt backend (Ctrl+C), bật lại `node server.js` trong cửa sổ PowerShell riêng. DB seed lại.
2. Kiểm backend sống: `curl.exe http://localhost:3000/api/products` trả 5 sản phẩm.
3. Ghi giờ restart và cách reset vào bản tóm tắt kết quả (`demo/auth-heavy/03_results.md`).

Mất khi reset: Tài khoản đã đăng ký của lần trước (kể cả lần chạy thử). Không ảnh hưởng vì mỗi vòng tự đăng ký tài khoản mới. Giữa chừng thấy 403 ở login mà không muốn restart: Lệnh SQL mở khóa ở `WORKFLOW.md` mục 3.

## 9. Đo tài nguyên

| Theo dõi | Bằng gì | Khi nào |
|---|---|---|
| CPU, RAM của `node.exe` theo thời gian | `python .claude/skills/performance-testing/scripts/monitor_process.py --port 3000 --interval 5 --out demo/auth-heavy/results/DemoAuth/monitor.csv`, bật trước JMeter, dừng bằng Ctrl+C sau "end of run" | Lần chạy chính thức |
| CPU toàn máy (JMeter tranh CPU với backend) | Cột `sys_cpu_pct` của `monitor.csv` | Như trên |
| JMeter cùng Task Manager | Video và ảnh; Task Manager tab Processes, lọc theo tên tiến trình (`step-run.md` mục 4, `lessons.md` 30/11/2026) | Ảnh giữa pha giữ, khoảng giây 150 (phút 2,5) |

Ảnh và `monitor.csv` để trong `demo/auth-heavy/results/DemoAuth/` (`WORKFLOW.md` mục 2).

## 10. Rủi ro làm lệch kết quả

- JMeter và backend chạy chung máy `LAPTOP-HH13KAN9` (i7-12700H 14 nhân 20 luồng, RAM 15,7 GB). Ở 100 thread, Load W3 cho thấy CPU toàn máy cao nhất 14,1% (`design/03_results.md`), nên ít khả năng tranh CPU; vẫn ghi vào phần giới hạn.
- RAM trống lúc 15:00 chỉ 3,2 GB, heap JMeter đặt sẵn 1 GB. Tắt trình duyệt và ứng dụng nặng trước lần chạy chính thức (ngoài công cụ quay màn hình).
- Dữ liệu tăng trong lúc chạy: Bảng `users` thêm khoảng 3.800 dòng (Load W3 khoảng 2.050), login quét bảng nên chậm dần (đặc điểm 2). Khi phân tích so p95 của login theo khoảng 30 giây và với `GET /api/users/me` (đọc theo khóa chính, không phụ thuộc cỡ bảng nhiều như login).
- Ghi tuần tự trên một kết nối SQLite: 2 trên 3 request ghi DB, nhiều hơn W3 (4 trên 8 request là ghi, trong đó `POST /api/cart` chỉ ghi RAM).
- Hết dòng CSV làm thread dừng sớm (mục 8).
- Máy ngủ, đổi chế độ nguồn, Windows Update, phần mềm diệt virus quét `database.sqlite`: Cắm sạc, chế độ hiệu năng cao, tắt sleep trong lúc chạy.
- Lần chạy chỉ 240 giây, pha giữ 180 giây: Ít mẫu hơn Load W3 (pha giữ 300 giây), p99 kém ổn định hơn; p95 mỗi label vẫn có khoảng 3.270 mẫu trong pha giữ (54,5 / 3 × 180).
- Vòng dở dang khi hết `duration` (GĐ-06).

## 11. Việc để bước sau

- `data`: Thư mục `demo/auth-heavy/data/` (`WORKFLOW.md` mục 2). Cột `name`, `email`, `password`. Email duy nhất, định dạng hợp lệ, không trùng 2 email seed; mật khẩu đạt FR-01 (8 ký tự trở lên, có chữ hoa, chữ thường, số, ký tự đặc biệt trong `@$!%*?&`). Số dòng theo mục 8. Cân nhắc dùng lại cách sinh của `data/gen_data.py` (W3) với tiền tố email khác.
- `plan`: Sinh từ plan Load W3 đã review (`test-plans/23120061_Load_20261130.jmx`), giữ bước 1 đến 3, hai think-time, JSR223 Assertion; bỏ các bước 4 đến 8 và `products.csv`. Đường dẫn CSV `../data/<tên>.csv` (tính từ `demo/auth-heavy/test-plans/`). HTTP Request Defaults có timeout kết nối và timeout response. `duration` 240, ramp-up 60, thread theo CH-workload-01, đặt bằng `__P`. Kiểm bằng `check_jmx.py check --no-name-check`.
- `review`: Chạy thử vài thread vào `_try/` (`WORKFLOW.md` mục 2); kiểm Aggregate Graph nạp được `.jtl`; kiểm `failureMessage` ghi đúng lý do khi login fail.
- `run`: Checklist `step-run.md`; quay từ trước khi gõ lệnh tới "end of run" (`WORKFLOW.md` mục 1.3, D2).
