# HW05-AI: Performance Testing trên EShop

| | |
|---|---|
| Sinh viên | Nguyễn Thị Ánh Ngọc |
| MSSV | 23120061 |
| Workflow | W3: Khách mới đăng ký rồi mua |
| Bloom-AI | G9.2 (Apply), G9.3 (Analyse), G9.4 (Collaborate), G9.6 (Disrupt) |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut), backend API `http://localhost:3000`, commit `85af3ba` |
| Công cụ kiểm thử | Apache JMeter 5.6.3 (non-GUI), Java 21.0.10; Task Manager và `monitor_process.py` (Python 3.12, `psutil`) đo CPU, RAM của `node.exe` |
| Công cụ AI | Claude Code (Anthropic, claude-opus-5-5), dùng Agent Skill `performance-testing` |
| Repo bài làm | https://github.com/angquoc/software-testing-2026-HW05 |
| Repo nhóm (GitHub Issues) | https://github.com/angquoc/software-testing-2026-HW02-group |
| Video Task 1 | https://youtu.be/7GAUesWjteo (34:38, Unlisted) |
| Video Agent Skill | https://youtu.be/5yI5K0j8Lkg (19:14, Unlisted) |
| Test Summary, Self-Assessment | [`README.md`](README.md) |

> Báo cáo này là bản tổng hợp. Số liệu chi tiết nằm ở `design/` (thiết kế, review, kết quả chạy), `analysis/` (Task 2), `ci-proposal/` (Task 3), `bugs/` và `demo/`. Các đường dẫn bên dưới tính từ thư mục gốc của repo.

## Mục lục

- [HW05-AI: Performance Testing trên EShop](#hw05-ai-performance-testing-trên-eshop)
  - [Mục lục](#mục-lục)
  - [1. Cách làm](#1-cách-làm)
    - [1.1 Phạm vi và workflow W3](#11-phạm-vi-và-workflow-w3)
    - [1.2 Quy trình 8 bước của skill, phiên điều phối và phiên làm bài](#12-quy-trình-8-bước-của-skill-phiên-điều-phối-và-phiên-làm-bài)
    - [1.3 Nguyên tắc](#13-nguyên-tắc)
    - [1.4 Môi trường và phần cứng](#14-môi-trường-và-phần-cứng)
  - [2. Task 1: Thiết kế và chạy kiểm thử](#2-task-1-thiết-kế-và-chạy-kiểm-thử)
    - [2.1 Workload model và dữ liệu](#21-workload-model-và-dữ-liệu)
    - [2.2 Load](#22-load)
    - [2.3 Stress](#23-stress)
    - [2.4 Spike](#24-spike)
    - [2.5 Soak và ngưỡng endurance](#25-soak-và-ngưỡng-endurance)
    - [2.6 AI sai gì khi thiết kế plan](#26-ai-sai-gì-khi-thiết-kế-plan)
    - [2.7 Video](#27-video)
  - [3. Bug và vấn đề hiệu năng](#3-bug-và-vấn-đề-hiệu-năng)
  - [4. Task 2: AI phân tích log, săn chỗ hiểu sai](#4-task-2-ai-phân-tích-log-săn-chỗ-hiểu-sai)
  - [5. Task 3: Đề xuất Continuous Performance Testing](#5-task-3-đề-xuất-continuous-performance-testing)
  - [6. Agent Skill](#6-agent-skill)
  - [7. Test Summary](#7-test-summary)
  - [AI Critique](#ai-critique)
  - [Mandatory Disclosure](#mandatory-disclosure)
  - [Self-Assessment](#self-assessment)
  - [Appendix A: Prompt log](#appendix-a-prompt-log)
  - [Appendix B: AI Audit Report](#appendix-b-ai-audit-report)

---

## 1. Cách làm

### 1.1 Phạm vi và workflow W3

Workflow W3 (khách mới đăng ký rồi mua) được phân cho tôi ở mục 7.1 README repo nhóm, không trùng thành viên khác. Mỗi người dùng ảo đi trọn 8 request, phủ đủ ba nhóm endpoint đề yêu cầu:

| Nhóm endpoint | Endpoint |
|---|---|
| Auth-heavy | `POST /api/register`, `POST /api/login`, `GET /api/users/me` |
| Read-heavy | `GET /api/products/:id` (2 lần mỗi vòng), `GET /api/orders/:id` |
| Transactional | `POST /api/cart`, `POST /api/checkout` |

Ba plan chấm điểm (Load, Stress, Spike) cùng một workflow. Soak không có plan thứ tư mà chạy plan Load lâu hơn bằng `-J` (quyết định D1, [`WORKFLOW.md`](WORKFLOW.md) mục 9).

### 1.2 Quy trình 8 bước của skill, phiên điều phối và phiên làm bài

Mọi bước đi qua Agent Skill [`performance-testing`](skills/performance-testing/SKILL.md), mỗi lượt một bước, AI dừng chờ tôi review trước khi sang bước sau:

| Bước | Việc | Ai làm | Đầu ra |
|---|---|---|---|
| `workload` | Phạm vi, đặc điểm hệ thống ảnh hưởng tải, workflow, tham số, ngưỡng, listener, khóa tài khoản | AI đề xuất, tôi chốt | `design/ai_raw/workload.md`, `design/01_workload.md` |
| `data` | Schema và file CSV | AI sinh, tôi review | `design/ai_raw/data.md`, `data/*.csv` |
| `plan` | Sinh `.jmx`, mỗi lượt một kịch bản | AI | `design/ai_raw/plan_<kịch bản>.md`, `test-plans/*.jmx` |
| `review` | Chạy thử vài thread, sửa plan, bảng "Thay đổi so với bản AI" | Tôi quyết; AI chạy thử khi tôi nhờ | `design/02_review.md` |
| `run` | Lần chạy chính thức, tóm tắt bằng script, so ngưỡng | Tôi chạy; AI tóm tắt, tôi chốt | `results/<Kịch bản>/`, `design/03_results.md` |
| `analyze` | AI phân tích `.jtl`, đề xuất ngưỡng và tối ưu | AI | `analysis/ai_raw/analysis.md` |
| `verify` | Tính lại từng số từ `.jtl` thô, chỗ AI đọc sai, đề xuất feasible hay hallucinated | Tôi chốt; AI tính lại | `analysis/04_analysis.md` |
| `bugs` | Tìm issue cũ, tạo issue hoặc bình luận có ảnh | Tôi duyệt và cho phép đăng | `bugs/bug_report.md`, GitHub Issues |

Có hai loại phiên Claude Code ([`WORKFLOW.md`](WORKFLOW.md) mục 1.4):

- Phiên điều phối (mở từ 28/11/2026): Kiểm kết quả của phiên làm bài, sửa skill khi tôi gặp vấn đề, soạn commit message, xuất prompt log, làm Task 3.
- Phiên làm bài: Mở mới ở thư mục `HW05`, dùng skill cho từng bước. Phiên này không được đọc `CHECKLIST.md`, prompt log hay log của phiên khác (`WORKFLOW.md` mục 1.5).

Thứ tự ([`WORKFLOW.md`](WORKFLOW.md) mục 4): `workload`, `data`; Load (`plan`, `review`, `run`); Stress; Spike; Soak; `analyze`, `verify`; `bugs`; rồi Task 3, hardware report, video, báo cáo.

### 1.3 Nguyên tắc

- Oracle của assertion là đặc tả (`eshop-sut/api_specification.md`, SRS). Mã nguồn backend được đọc để biết đặc điểm ảnh hưởng tải (khóa tài khoản, DB seed lại, giỏ hàng trong RAM) và để phân loại đề xuất tối ưu ở Task 2, không dùng làm oracle.
- Bản AI giữ nguyên văn trong `ai_raw/` và được commit riêng (đuôi `(AI draft)`) trước khi tôi sửa. Mọi thay đổi ghi vào bảng "Thay đổi so với bản AI" với Loại, Nhóm lỗi và lý do AI sai (Prompt, Giới hạn model, Đặc thù endpoint).
- Lần chạy chính thức do tôi chạy, non-GUI (D2). AI không tạo, không sửa, không xóa file trong `results/`; chạy thử ghi vào `_try/` (bị `.gitignore` chặn).
- Trước mỗi lần chạy chính thức tôi bật lại backend (DB seed lại) và ghi giờ reset vào `design/03_results.md`.
- Số liệu lấy từ `.jtl` bằng `summarize_jtl.py` của skill, đối chiếu với `statistics.json` của HTML report. Ngưỡng so trên pha giữ ổn định (bỏ ramp-up, CH-workload-08).
- Percentile trong HTML report của JMeter chỉ tính trên 20.000 mẫu cuối mỗi label (`jmeter.reportgenerator.statistic_window`). Stress, Spike, Soak có label vượt mức này, nên số trong báo cáo là số tính trên mọi mẫu, không phải số của HTML report (`design/03_results.md` mục Stress).

### 1.4 Môi trường và phần cứng

Chi tiết và ảnh `dxdiag`: [`hardware/hardware_report.md`](hardware/hardware_report.md), [`hardware/dxdiag_system.png`](hardware/dxdiag_system.png).

| Thành phần | Giá trị |
|---|---|
| Hostname | `LAPTOP-HH13KAN9` (trùng các bài trước) |
| Máy | Lenovo Legion 5 15IAH7H |
| CPU | Intel Core i7-12700H, 14 nhân, 20 luồng |
| RAM | 16 GB (Windows nhận 15,73 GB) |
| Ổ đĩa | SSD NVMe 512 GB (dự án, `.jtl` và DB SQLite cùng ổ) |
| Hệ điều hành | Windows 11 Home Single Language 64-bit, build 26300 |
| JMeter, Java | 5.6.3, heap mặc định 1 GB; Java 21.0.10 |
| Backend | Node.js 24.11.0, `node server.js`, một tiến trình; Express 5.2.1, sqlite3 6.0.1 |

JMeter và backend chạy chung máy, gọi nhau qua `localhost:3000`. Vì vậy số đo là ngưỡng của cả máy khi vừa sinh tải vừa phục vụ, không phải ngưỡng riêng của backend. Ở 2.000 thread, tiến trình Java của JMeter dùng khoảng 1,4 GB RAM, `jmeter.log` không có `OutOfMemoryError`.

---

## 2. Task 1: Thiết kế và chạy kiểm thử

### 2.1 Workload model và dữ liệu

Chi tiết: [`design/01_workload.md`](design/01_workload.md) (bản AI: [`design/ai_raw/workload.md`](design/ai_raw/workload.md)).

Một vòng là một khách mới. Lỗi ở một bước thì bỏ phần còn lại của vòng (`startnextloop`), vì bước sau cần `user_id`, `token`, `order_id` của bước trước.

| # | Request | Nhóm | Think-time sau bước | Kiểm tra chính |
|---|---|---|---|---|
| 1 | `POST /api/register` | Auth-heavy | 1 đến 3 giây | 200, `message`, có `id` |
| 2 | `POST /api/login` | Auth-heavy | Không | 200, có `token`, `user.email`, `user.id` khớp tài khoản vừa tạo |
| 3 | `GET /api/users/me` | Auth-heavy | 2 đến 5 giây | `id`, `email`, `name` (tiếng Việt) khớp |
| 4 | `GET /api/products/:id` (xem) | Read-heavy | 2 đến 5 giây | `id` khớp, có `name`, `price` |
| 5 | `GET /api/products/:id` (mua) | Read-heavy | 2 đến 5 giây | Như bước 4, lấy `price` |
| 6 | `POST /api/cart` | Transactional | 2 đến 5 giây | 200, có `message` |
| 7 | `POST /api/checkout` | Transactional | 1 đến 3 giây | 200, có `orderId` |
| 8 | `GET /api/orders/:id` | Read-heavy | Không | `id`, `user_id`, `total_amount` = giá × số lượng, `status` = `pending` |

- Mỗi request có Response Assertion mã 200 và một JSR223 Assertion kiểm các trường trong body (sửa ở `review` Load, mục 2.6), vì nhiều callback của backend bỏ qua lỗi DB mà vẫn trả 200.
- Tỉ lệ: Auth-heavy 37,5%, read-heavy 37,5%, transactional 25%. Đọc / ghi 4 / 4, cao hơn thực tế vì mọi khách W3 đều đăng ký và mua.
- Think-time đặt bằng Flow Control Action có Uniform Random Timer con; trung bình mỗi vòng nghỉ 18 giây, nên mỗi thread tạo khoảng 0,44 request mỗi giây. Think-time ngắn hơn người thật để đạt mức tải mong muốn với số thread một laptop chạy được (GĐ-01).
- Ramp-up Load 120 giây, giữ 300 giây theo slide AI-First ("gradual (2m)", "hold 5m"); Spike lên đỉnh trong 10 giây ("instant (10s)").

Khóa tài khoản: Theo mã, sai mật khẩu lần thứ 2 là bị khóa 180 giây, trả 403 (khác FR-02, đã có issue #90, #91). Thiết kế tránh khóa dưới tải: Mỗi vòng đăng ký một tài khoản mới, chỉ gửi đúng mật khẩu của dòng CSV đó, không dùng tài khoản seed, email không lặp trong một lần chạy. Ở cả bốn lần chạy chính thức, `responseCode` chỉ có 200 và `Non HTTP response code` (`analysis/04_analysis.md`, S-85), tức không có 403 nào. Reset trước mỗi lần chạy: Bật lại `node server.js` (DB seed lại, mở khóa luôn), kiểm `GET /api/products` trả 5 sản phẩm. Lệnh SQL mở khóa mà không mất dữ liệu ghi ở [`WORKFLOW.md`](WORKFLOW.md) mục 3, không phải dùng tới.

Dữ liệu CSV ([`design/02_review.md`](design/02_review.md) mục Dữ liệu), sinh bằng `data/gen_data.py` có seed cố định:

| File | Số dòng | Cột | Dùng ở |
|---|---|---|---|
| `data/users.csv` | 200.000 (ban đầu 50.000) | `name`, `email` (duy nhất), `password` (đạt FR-01), `shipping_address` (có dấu phẩy) | Mọi plan; `recycle` = `false`, `stopThread` = `true` |
| `data/products.csv` | 100 | `view_id`, `buy_id` (1 đến 5, khác nhau, phân bố lệch 35, 25, 15, 15, 10%), `quantity` (1 đến 3) | Mọi plan; dùng lại khi hết file |
| `data/users_recovery.csv` | 20.000 | Như `users.csv`, email `w3r...` | Nhóm Recovery của Stress |
| `data/users_spike.csv` | 150.000 | Như `users.csv`, email `w3s...` | Nhóm đỉnh của Spike |

Ngưỡng (`01_workload.md` mục 6; đặc tả không có yêu cầu hiệu năng nên lấy từ slide của môn):

| Kịch bản | Ngưỡng |
|---|---|
| Load | p95 mỗi label ≤ 800 ms, error ≤ 1%, backend không dừng, tính trên pha giữ |
| Stress | Không đặt đạt / không đạt; báo điểm gãy (bậc đầu tiên có p95 > 800 ms hoặc error > 1%), cách gãy; nhóm hồi phục phải đạt ngưỡng Load |
| Spike | p95 ≤ 800 ms trước đỉnh; error ≤ 1% ngoài đỉnh; không có lỗi kết nối trong đỉnh; 60 giây sau đỉnh p95 mỗi khoảng 30 giây ≤ 1,2 lần p95 trước đỉnh |
| Soak | Như Load; p95 5 phút cuối không cao hơn 5 phút đầu quá 20%; báo RAM lớn nhất và xu hướng MB/phút |

Listener khác loại nhau giữa ba plan: Load dùng Aggregate Report, Stress dùng View Results Tree chỉ hiện lỗi, Spike dùng Response Time Graph. Chạy non-GUI thì listener không hiện gì, nên ảnh listener chụp bằng cách mở plan trong GUI và nạp `.jtl` của lần chạy chính thức.

### 2.2 Load

Chi tiết: [`design/03_results.md` mục Load](design/03_results.md#load); HTML report: [`results/Load/html/`](results/Load/html/index.html).

- Test plan: [`test-plans/23120061_Load_20261130.jmx`](test-plans/23120061_Load_20261130.jmx) (commit `9c0ed1e`), listener Aggregate Report.
- Tham số: 100 thread, ramp-up 120 giây, `duration` 420 giây (giữ đủ tải 300 giây).
- Chạy: 30/11/2026, mẫu đầu 21:43:26, mẫu cuối kết thúc 21:50:26 (420,0 giây), non-GUI.
- Reset trước khi chạy: Bật lại backend lúc 21:42:26 (DB seed lại: 2 tài khoản, 5 sản phẩm, 0 đơn); `curl.exe http://localhost:3000/api/products` trả 5 sản phẩm.
- Bằng chứng: `results/Load/23120061_Load_20261130.jtl` (17.984 dòng, gồm 1.948 dòng TX), `html/`, `jmeter.log`, `monitor.csv`, `load_running_taskmanager.png`, `load_aggregate_report.png`.

| Label | Mẫu (cả lần chạy) | Lỗi | p95 cả lần chạy (ms) | p95 pha giữ (ms) | RPS pha giữ |
|---|---|---|---|---|---|
| `POST /api/register` | 2.048 | 0 | 6 | 5 | 5,53 |
| `POST /api/login` | 2.038 | 0 | 2 | 2 | 5,53 |
| `GET /api/users/me` | 2.038 | 0 | 1 | 1 | 5,53 |
| `GET /api/products/:id` | 4.021 | 0 | 2 | 2 | 11,09 |
| `POST /api/cart` | 1.983 | 0 | 2 | 2 | 5,54 |
| `POST /api/checkout` | 1.960 | 0 | 6 | 6 | 5,54 |
| `GET /api/orders/:id` | 1.948 | 0 | 2 | 2 | 5,53 |
| Tổng | 16.036 | 0 (0,00%) | 4 | 4 | 44,28 (cả lần chạy 38,20) |

So với ngưỡng (pha giữ, giây 120 tới 420): p95 cao nhất 6 ms (`POST /api/checkout`) so với 800 ms; 0 lỗi trên 13.281 mẫu; backend không dừng; không có 403. Đạt cả bốn tiêu chí. RPS pha giữ 44,28 khớp ước tính 44 của bước `workload`.

Tài nguyên của `node.exe` (`monitor.csv`, PID 12124):

- CPU cao nhất 5,6% của một lõi; CPU toàn máy cao nhất 14,1%.
- Private tăng theo bậc từ 59,0 MB (trước khi chạy) lên khoảng 206 đến 207 MB lúc 21:48:29, rồi giữ tới hết (cao nhất 207,2 MB). Working set cao nhất 168,5 MB. Mức "+19,68 MB/phút" do script in so 10% đầu (chưa có tải) với 10% cuối, không phải tốc độ tăng đều.

Nhận xét: Ở tải dự kiến hệ thống còn rất dư. Hai request ghi bằng `INSERT` (`POST /api/checkout`, `POST /api/register`) chậm nhất; giả thuyết là do ghi SQLite, chưa đo riêng.

Dòng TOTAL trong ảnh Aggregate Report là 17.984 mẫu, p95 12 ms, vì listener trong GUI cộng cả 1.948 dòng TX; HTML report và `summarize_jtl.py` không cộng. Số trong báo cáo lấy theo HTML report.

![Load: JMeter cùng Task Manager](results/Load/load_running_taskmanager.png)

### 2.3 Stress

Chi tiết: [`design/03_results.md` mục Stress](design/03_results.md#stress); HTML report: [`results/Stress/html/`](results/Stress/html/index.html).

- Test plan: [`test-plans/23120061_Stress_20261130.jmx`](test-plans/23120061_Stress_20261130.jmx) (commit `a43681d`), listener View Results Tree chỉ hiện lỗi. Workflow đặt trong Test Fragment, 6 thread group gọi bằng Module Controller.
- Tham số: Chạy với `-Jstep_threads=400`. 5 bậc 400, 800, 1.200, 1.600, 2.000 thread; mỗi bậc 120 giây gồm 30 giây ramp-up (đủ tải 90 giây). Nhóm Recovery 100 thread từ giây 615 trong 120 giây. Bản AI đặt mặc định 200 thread mỗi bậc (tới 1.000); tôi tăng lên 400 vì Load chỉ dùng 5,6% một lõi CPU (`design/02_review.md` mục Stress).
- Chạy: 01/12/2026, mẫu đầu 02:15:15, mẫu cuối kết thúc 02:27:30 (735,8 giây), non-GUI.
- Reset trước khi chạy: Bật lại backend lúc 02:14:45 (DB seed lại); `curl.exe` trả 5 sản phẩm.
- Lần chạy chính thức đầu (01:39) hỏng: Ở bậc 2.000 thread backend từ chối kết nối, thread lỗi quay vòng không nghỉ, đốt khoảng 1.500 dòng `users.csv` mỗi giây, hết file ở giây 582; nhóm Recovery dùng chung file nên có 0 mẫu. Kết quả giữ nguyên ở [`results/Stress_failed_run1/`](results/Stress_failed_run1/). Sau khi sửa CSV (mục 2.6) tôi chạy lại.

Theo bậc, chỉ khoảng đủ tải (90 giây cuối mỗi bậc):

| Bậc | Thread | Khoảng (giây) | Mẫu | RPS | p95 Tổng (ms) | p95 cao nhất (ms) | Error % | CPU `node.exe` một lõi TB / cao nhất (%) | Private cao nhất (MB) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 400 | 30 đến 120 | 15.955 | 177,28 | 4 | 6 (`POST /api/checkout`) | 0,00 | 12,2 / 16,5 | 212,1 |
| 2 | 800 | 150 đến 240 | 31.969 | 355,21 | 8 | 14 (`POST /api/checkout`) | 0,00 | 21,6 / 25,3 | 213,5 |
| 3 | 1.200 | 270 đến 360 | 47.237 | 524,86 | 125 | 135 (`POST /api/checkout`) | 0,00 | 28,2 / 31,9 | 153,5 |
| 4 | 1.600 | 390 đến 480 | 51.355 | 570,61 | 1.850 | 2.108,1 (`GET /api/orders/:id`) | 0,00 | 30,0 / 36,8 | 231,0 |
| 5 | 2.000 | 510 đến 600 | 56.645 | 629,39 | 3.304 | 3.624,9 (`GET /api/orders/:id`) | 0,26 | 42,0 / 70,6 | 240,6 |
| Recovery | 100 | 645 đến 735 | 4.042 | 44,52 | 5 | 7 (`POST /api/checkout`) | 0,00 | 4,7 / 10,3 | 237,9 |

Cả lần chạy (tính trên mọi mẫu):

| Label | Mẫu | Lỗi | Error % | p95 (ms) | RPS |
|---|---|---|---|---|---|
| `POST /api/register` | 34.510 | 0 | 0,00 | 2.683 | 46,91 |
| `POST /api/login` | 33.892 | 0 | 0,00 | 2.298 | 46,23 |
| `GET /api/users/me` | 33.587 | 0 | 0,00 | 2.018,6 | 45,82 |
| `GET /api/products/:id` | 66.328 | 61 | 0,09 | 1.880 | 90,75 |
| `POST /api/cart` | 32.851 | 36 | 0,11 | 743 | 45,31 |
| `POST /api/checkout` | 32.691 | 76 | 0,23 | 2.398,4 | 45,33 |
| `GET /api/orders/:id` | 32.453 | 0 | 0,00 | 2.756 | 45,10 |
| Tổng | 266.312 | 173 | 0,06 | 2.175 | 362,02 |

HTML report ghi p95 Tổng 3.644,95 ms vì chỉ tính trên 20.000 mẫu cuối mỗi label (phần bậc 2.000 thread); tính lại trên 20.000 mẫu cuối thì khớp từng số.

So với ngưỡng:

- Bậc cao nhất còn đạt: Bậc 3 (1.200 thread), p95 cao nhất 135 ms, 0% lỗi, 524,86 RPS.
- Điểm gãy: Bậc 4 (1.600 thread). p95 Tổng 1.850 ms, 6 trên 7 label có p95 > 800 ms (chỉ `POST /api/cart` 640 ms), lỗi vẫn 0%. Gãy do thời gian phản hồi, không do lỗi.
- Cách gãy: Suy giảm dần, không sập. p95 Tổng 125 → 1.850 → 3.304 ms trong khi RPS chỉ 525 → 571 → 629. Không có mã 5xx; error cao nhất 0,26% (bậc 5), không bậc nào vượt 1%; backend chạy cùng PID 20916 tới hết.
- Lỗi: 173 dòng `SocketException` ("Connection reset") ở `POST /api/checkout` (76), `GET /api/products/:id` (61), `POST /api/cart` (36), đều từ giây 480 trở đi. Không có lỗi assertion.
- Hồi phục: Đạt. Recovery 100 thread có p95 Tổng 5 ms, 0 lỗi, 44,52 RPS (Load: p95 4 ms, 44,28 RPS).

Tài nguyên: Ở bậc gãy CPU của `node.exe` chỉ khoảng 30% một lõi (CPU toàn máy trung bình 6,6%), cao nhất 70,6% ở bậc 2.000 thread. Ảnh bậc 5 (`stress_step5_2000.png`): `node` 1,7% CPU, 186,3 MB; Java 1.395,3 MB; Disk toàn máy 69%. Private lên xuống trong lúc chạy, cao nhất 240,6 MB ở bậc 5. Giả thuyết nghẽn không nằm ở CPU của Node mà ở đường ghi SQLite tuần tự trên một kết nối hoặc I/O đĩa; Task 2 xét thêm (mục 4).

Ảnh mỗi bậc (`stress_step1_400.png` tới `stress_step5_2000.png`, `stress_recovery_100.png`) cắt từ video ở mốc đủ tải; ảnh listener `stress_view_result_tree.png`.

![Stress bậc 1.600 thread: JMeter cùng Task Manager](results/Stress/stress_step4_1600.png)

### 2.4 Spike

Chi tiết: [`design/03_results.md` mục Spike](design/03_results.md#spike); HTML report: [`results/Spike/html/`](results/Spike/html/index.html).

- Test plan: [`test-plans/23120061_Spike_20261201.jmx`](test-plans/23120061_Spike_20261201.jmx) (commit `1f18cb9`, giữ nguyên bản AI sau `review`), listener Response Time Graph.
- Tham số: Nhóm nền 50 thread (ramp-up 60 giây, chạy 480 giây); nhóm đỉnh 1.950 thread (ramp-up 10 giây, chạy 70 giây từ giây 180), tổng 2.000 thread ở đỉnh, vượt điểm gãy 1.600 của Stress. Nhóm nền đọc `users.csv`, nhóm đỉnh đọc `users_spike.csv`.
- Chạy: 01/12/2026, mẫu đầu 03:11:40, mẫu cuối kết thúc 03:19:40 (480,0 giây), non-GUI.
- Reset trước khi chạy: Bật lại backend lúc 03:11:13 (DB seed lại).

Theo khoảng thời gian (giây từ mẫu đầu, không tính dòng TX):

| Khoảng | Nhóm | Mẫu | Lỗi | Error % | p95 (ms) | RPS |
|---|---|---|---|---|---|---|
| 60 đến 180 (trước đỉnh) | Nền | 2.672 | 0 | 0,00 | 5 | 22,3 |
| 180 đến 230 (đỉnh, 50 giây đầu) | Cả hai | 41.195 | 0 | 0,00 | 18 | 823,9 |
| 180 đến 230 | Nền | 1.106 | 0 | 0,00 | 16 | 22,1 |
| 230 đến 250 (đỉnh, 20 giây cuối) | Cả hai | 38.409 | 28.554 | 74,34 | 3.261 | 1.920,5 |
| 230 đến 250 | Nền | 449 | 172 | 38,31 | 3.464,5 | 22,4 |
| 250 đến 280 (30 giây đầu sau đỉnh) | Cả hai | 3.908 | 3.280 | 83,93 | 175 | 130,3 |
| 250 đến 280 | Nền | 1.070 | 453 | 42,34 | 99,8 | 35,7 |
| 280 đến 310 | Nền | 675 | 0 | 0,00 | 9 | 22,5 |
| 310 đến 450 | Nền | 3.113 | 0 | 0,00 | 8 | 22,2 |
| 450 đến 480 | Nền | 656 | 0 | 0,00 | 4 | 21,9 |

Cả lần chạy: 91.348 mẫu, 31.834 lỗi (34,85%), p95 Tổng 1.298,5 ms, 190,42 RPS. Số này bị cơn lỗi cuối đỉnh chi phối, nên phân tích theo khoảng như bảng trên.

So với ngưỡng:

| Tiêu chí | Thực tế | Kết luận |
|---|---|---|
| p95 ≤ 800 ms trước đỉnh | 5 ms | Đạt |
| Error ≤ 1% ngoài đỉnh | Trước đỉnh 0%. Cơn lỗi kéo dài 1,2 giây quá mốc kết thúc đỉnh: Nhóm nền 453 lỗi trong giây 250 đến 280; từ giây 251,2 về sau 0% | Không đạt |
| Không có lỗi kết nối trong đỉnh | 28.554 lỗi trong giây 230 đến 250, gần hết là "Connection refused" | Không đạt |
| Hồi phục: p95 mỗi khoảng 30 giây ≤ 1,2 × 5 = 6 ms trong 60 giây sau đỉnh | 175 ms (cả hai nhóm), 99,8 ms (nền) ở giây 250 đến 280; 9 ms ở 280 đến 310 | Không đạt; p95 về ≤ 6 ms từ khoảng giây 450 |

Lỗi: 31.771 `HttpHostConnectException` ("Connection refused"), trong đó 31.147 ở nhóm đỉnh và 624 ở nhóm nền; 63 `SocketException` ("Connection reset"). Mọi lỗi nằm trong giây 236 đến 251,2; không có lỗi assertion, không có mã 5xx. `POST /api/register` có 30.797 lỗi vì thread lỗi sang vòng mới ngay, không qua think-time, nên số request vọt lên 3.237,9 RPS ở giây 240 đến 250.

Tài nguyên của `node.exe` (PID 31608): CPU cao nhất 62,2% một lõi (giây 204, đang đỉnh). Lúc sụp, số handle giảm từ 2.211 (giây 239) xuống 952 (giây 249), CPU của `node.exe` chỉ 23 đến 30% một lõi, còn CPU toàn máy lên 63,5% (giây 249). Private cao nhất 228,7 MB, về 83,9 MB ở giây 319.

Nhận xét: 50 giây đầu của đỉnh hệ thống trả 670 đến 1.010 request mỗi giây với p95 không quá 27 ms. Từ giây 230 thời gian phản hồi lên khoảng 3 giây, rồi từ giây 242 lỗi từ chối kết nối dồn dập, kéo cả người dùng nền. Cùng 2.000 thread, Stress tăng dần chỉ có 173 lỗi "Connection reset", còn dồn trong 10 giây thì có hơn 31.000 lỗi. Task 2 tìm thêm một phần nguyên nhân phía JMeter (TTL kết nối 60 giây, mục 4).

![Spike: Dòng summary có 31.834 lỗi sau đỉnh, cùng Task Manager](results/Spike/spike_peak_errors.png)

Ảnh khác trong `results/Spike/`: `spike_before_50.png`, `spike_peak_2000.png`, `spike_after_50.png`, `spike_end_50.png`, ảnh listener `spike_response_time_graph.png`.

### 2.5 Soak và ngưỡng endurance

Chi tiết: [`design/03_results.md` mục Soak](design/03_results.md#soak) và [mục Ngưỡng endurance](design/03_results.md#ngưỡng-endurance); HTML report: [`results/Soak/html/`](results/Soak/html/index.html).

- Test plan: [`test-plans/23120061_Load_20261130.jmx`](test-plans/23120061_Load_20261130.jmx) (D1), listener Aggregate Report, chạy với `-Jthreads=960 -Jrampup=120 -Jduration=720`.
- Tham số: 960 thread = 80% bậc cao nhất còn đạt của Stress (1.200, CH-workload-07); ramp-up 120 giây, giữ 600 giây (10 phút). Thiết kế cho phép giữ 15 phút; lần chạy giữ 10 phút theo quy tắc "trên khoảng 900 thread thì giữ 10 phút" mà không tính lại với cỡ `.jtl` đo thật. 10 phút vẫn trong khoảng 10 đến 15 phút đề yêu cầu.
- Chạy: 01/12/2026, mẫu đầu 10:03:23, mẫu cuối kết thúc 10:15:24 (720,3 giây), non-GUI, không quay video (`WORKFLOW.md` mục 1.3 chỉ bắt buộc cho Load, Stress, Spike).
- Reset trước khi chạy: Bật lại backend lúc 10:03:08 (DB seed lại).

| Label | Mẫu (cả lần chạy) | p95 cả lần chạy (ms) | p95 5 phút đầu (ms) | p95 5 phút cuối (ms) | Thay đổi |
|---|---|---|---|---|---|
| `POST /api/register` | 35.557 | 34 | 34 | 37 | +8,8% |
| `POST /api/login` | 35.461 | 33 | 32 | 36 | +12,5% |
| `GET /api/users/me` | 35.461 | 30 | 29 | 33 | +13,8% |
| `GET /api/products/:id` | 70.327 | 31 | 30 | 35 | +16,7% |
| `POST /api/cart` | 34.898 | 12 | 12 | 13 | +8,3% |
| `POST /api/checkout` | 34.711 | 38 | 38 | 40 | +5,3% |
| `GET /api/orders/:id` | 34.597 | 31 | 30 | 34 | +13,3% |
| Tổng | 281.012 | 31 | 30 | 34 | +13,3% |

Cả lần chạy 0 lỗi, 390,25 RPS. Pha giữ (giây 120 đến 720): 254.951 mẫu, 0 lỗi, 424,92 RPS, p95 Tổng 32 ms, p95 cao nhất 39 ms (`POST /api/checkout`).

So với ngưỡng: p95 cao nhất 39 ms (≤ 800 ms), 0% lỗi, p95 Tổng tăng 13,3% giữa hai nửa pha giữ (≤ 20%). Đạt cả ba.

Tài nguyên của `node.exe` (PID 33368), 120 lần đo trong pha giữ:

- CPU một lõi trung bình 22,9% (5 phút đầu) và 29,9% (5 phút cuối), cao nhất 43,8%. CPU toàn máy trung bình 4,2% và 4,6%.
- Private dao động răng cưa từ 91,8 đến 219,6 MB, không tăng đều. Hồi quy tuyến tính trên pha giữ: Private +0,73 MB/phút, Working set +0,54 MB/phút. Trung bình 5 phút cuối thấp hơn 5 phút đầu (Private 141,8 so với 163,9 MB).

Nhận xét: Có dấu hiệu chậm dần nhẹ (p50 Tổng 2 lên 6 ms, CPU của `node.exe` 22,9 lên 29,9%) trong khi RPS không đổi. Giả thuyết: Bảng `users` không có index lớn thêm khoảng 35.000 dòng, nên đăng nhập quét lâu hơn. Task 2 kiểm thêm: Ở pha Recovery của Stress (34.007 tài khoản) login trung bình 3,5 ms so với 1,1 ms ở Load, các label khác không đổi (`analysis/04_analysis.md`, S-73).

![Soak phút thứ 7, 960 thread: JMeter cùng Task Manager](results/Soak/soak_min07_960.png)

Ngưỡng endurance của máy `LAPTOP-HH13KAN9` với workflow W3 (JMeter chạy chung máy):

| Chỉ số | Giá trị | Lấy từ |
|---|---|---|
| RPS ổn định tối đa (ngắn hạn) | 524,86 RPS, p95 Tổng 125 ms, 0% lỗi | Stress bậc 3 (1.200 thread), giây 270 đến 360 |
| RPS giữ được lâu | 424,92 RPS trong 10 phút, p95 Tổng 32 ms (5 phút cuối 34 ms), 0% lỗi | Soak 960 thread, giây 120 đến 720 |
| Điểm gãy | 1.600 thread, p95 Tổng 1.850 ms | Stress bậc 4 |
| Trần bộ nhớ (Private của `node.exe`) | 240,6 MB (Stress bậc 5); 219,6 MB (Soak) | `monitor.csv` của Stress, Soak |
| Xu hướng bộ nhớ khi soak | +0,73 MB/phút (Private, hồi quy trên pha giữ) | `results/Soak/monitor.csv` |

### 2.6 AI sai gì khi thiết kế plan

Tổng hợp các bảng "Thay đổi so với bản AI" ở [`design/01_workload.md`](design/01_workload.md) mục 12 và [`design/02_review.md`](design/02_review.md) (đếm bằng `check_jmx.py changes`: 0 ERROR, 0 WARN):

| Bước | Dòng thay đổi | Lỗi của AI (Sai / Thiếu / Mơ hồ) | Quyết định của SV | Lỗi lọt tới lần chạy chính thức |
|---|---|---|---|---|
| `workload` | 10 | 10 (3 / 5 / 2) | 0 | Không |
| `data` | 1 | 1 (0 / 1 / 0) | 0 | Không |
| Plan Load | 2 | 1 (1 / 0 / 0) | 1 | Không |
| Plan Stress | 2 | 2 (1 / 1 / 0) | 0 | Có, cả 2 (làm hỏng lần chạy 01:39) |
| Plan Spike | 0 | 0 | 0 | Không |
| Tổng | 15 | 14 (5 / 7 / 2) | 1 | 2 |

Theo nguyên nhân: 12 lỗi do giới hạn model, 2 do đặc thù endpoint, 0 do prompt. Theo nhóm lỗi: Dữ liệu / CSV 5, thread / thời lượng 4, tương quan (token, id) 2, cấu hình JMeter 2, assertion 1.

Các lỗi đáng kể (đánh dấu ★ trong file nguồn):

| Lỗi | Vì sao AI sai | Ai phát hiện, sửa thế nào |
|---|---|---|
| Thiết kế không ghi `Content-Type: application/json` cho các `POST` | Đặc thù endpoint: Backend chỉ đọc body qua `bodyParser.json()` (`server.js:12`); AI coi header là chi tiết của bước `plan` | Tôi phát hiện khi đọc bản AI; thêm cột Header cho mọi request |
| Không nói cách gửi và so `price`, `total_amount` khi id chẵn trả `price` dạng chuỗi | Đặc thù endpoint: AI thấy điểm này nhưng không ghi cách xử lý, bước `plan` dễ gửi chuỗi hoặc so `5.6E7` với `56000000` | Tôi phát hiện; body không đặt ngoặc kép, tổng tính bằng phép nhân số nguyên; chạy thử lần 1 cho đơn id 2 đúng 56.000.000 |
| Lẫn `duration` của thread group (gồm ramp-up) với thời gian giữ (Spike, Stress) | Giới hạn model: Mỗi bậc Stress thực ra chỉ giữ đủ tải 90 giây chứ không phải 120 giây | Tôi phát hiện ở bậc 1.000 thread; AI kiểm lại thì mọi bậc đều vậy; thêm cột "Duration JMeter" |
| 13 JSON Assertion làm `.jtl` có `success` = `false` mà `failureMessage` trống | Giới hạn model: AI không biết JMeter chỉ ghi message khác `null` đầu tiên, JSON Assertion qua để lại `""` che message của assertion fail | AI phát hiện khi chạy thử theo yêu cầu của tôi (cố ý không restart để login fail); xác nhận bằng `javap`; đổi sang một JSR223 Assertion mỗi request |
| Plan Stress để `users.csv` ở cấp Test Plan, dùng chung cho 5 bậc và Recovery | Giới hạn model: Giữ cách đặt của plan Load mà không xét Recovery chạy sau cùng; chạy thử quá ngắn để hết file | Tôi phát hiện sau lần chạy chính thức hỏng (Recovery 0 mẫu); CSV đặt trong từng thread group, Recovery đọc `users_recovery.csv` riêng |
| Số dòng `users.csv` (50.000) chỉ tính lúc không lỗi | Giới hạn model: Không tính rằng request lỗi bỏ cả think-time nên thread quay vòng rất nhanh, dù lần kiểm heap đã thấy "Connection refused" | Tôi phát hiện sau lần hỏng (giây 570 đến 580 đốt khoảng 1.500 dòng mỗi giây); tăng lên 200.000 dòng, giữ nguyên MD5 50.000 dòng đầu |

Chỗ AI làm đúng:

- Cách tránh khóa tài khoản dưới tải có ngay ở bản AI (mỗi vòng một tài khoản mới, không bước sai mật khẩu, tách 403 khỏi 401); bảng thay đổi không có dòng nào về khóa tài khoản, và cả bốn lần chạy không có 403.
- Ước tính khớp số đo: Load RPS pha giữ 44 so với 44,28; số mẫu khoảng 15.800 so với 16.036.
- Plan Spike chạy đúng ngay bản AI (mốc giờ của hai thread group, CSV riêng, Response Time Graph nạp được `.jtl`), nên tôi giữ nguyên.

Hai quyết định về tải là của tôi chứ không phải lỗi của AI: Tăng Stress lên 2.000 thread (`-Jstep_threads=400`) vì 1.000 thread nhiều khả năng chưa gãy, và đặt nhóm đỉnh Spike 1.950 thread để vượt điểm gãy 1.600 của Stress (bản `workload` đề xuất đỉnh thêm 500).

### 2.7 Video

Link: https://youtu.be/7GAUesWjteo (34 phút 38 giây, Unlisted, thuyết minh tiếng Việt).

| Yêu cầu của đề | Trong video |
|---|---|
| Chạy đủ ba kịch bản | Lần chạy chính thức Load, Stress, Spike (Soak không quay, không bắt buộc) |
| Công cụ và resource monitor cùng khung hình | Terminal JMeter non-GUI (dòng `summary` mỗi 30 giây) cùng Task Manager tab Processes có `node` và Java |
| Ít nhất 6 phút | 34 phút 38 giây |

Ảnh trong `results/<Kịch bản>/` cắt từ các đoạn quay này.

---

## 3. Bug và vấn đề hiệu năng

Chi tiết: [`bugs/bug_report.md`](bugs/bug_report.md). Báo ở repo nhóm theo quy ước mục 7.4 README nhóm (tiêu đề `[MSSV][FR-xx][API][Kịch bản]`, label `hw: HW05`, `kind: performance`). Trước khi báo, tôi tìm issue cũ theo label và từ khóa; chỉ có #119 (của thành viên khác) gần với phát hiện của tôi.

| # | Phát hiện | Severity | Issue | Bằng chứng |
|---|---|---|---|---|
| 1 | Backend từ chối 31.771 kết nối ("Connection refused") khi 1.950 người dùng vào trong 10 giây; cả người dùng nền cũng lỗi; không trả 429 hay 503 | Medium (lỗi chỉ khi vượt tải dự kiến) | Tạo mới [#120](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120); bình luận bổ sung phát hiện TTL kết nối 60 giây của JMeter ở Task 2 ([bình luận](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120#issuecomment-7300783250)) | `.jtl` Spike, Stress, Stress hỏng; ảnh `spike_peak_errors.png`, `spike_response_time_graph.png`, `spike_peak_2000.png` |
| 2 | Thời gian phản hồi gãy ở 1.600 thread (p95 Tổng 125 → 1.850 ms, RPS chỉ tăng 9%) trong khi CPU `node.exe` khoảng 30% một lõi, Disk 69%; Soak 960 thread chậm dần nhẹ | Low (giữ mức của #119) | Bình luận vào [#119](https://github.com/angquoc/software-testing-2026-HW02-group/issues/119#issuecomment-7300314551) (nghẽn đường ghi SQLite) | `.jtl` Stress bậc 4, 5 và Soak; ảnh `stress_step4_1600.png`, `stress_step5_2000.png` |

Ngoài ra, demo Agent Skill (mục 6) tìm thêm một bug chức năng: `POST /api/login` và `GET /api/users/me` trả mật khẩu dạng rõ, issue [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121), severity high ([`demo/auth-heavy/bugs/bug_report.md`](demo/auth-heavy/bugs/bug_report.md)).

Phát hiện không báo: Không có lỗi chức năng dưới tải (0 lỗi assertion ở cả bốn kịch bản, mọi lỗi đều ở mức kết nối); hồi phục Spike chậm theo tiêu chí 1,2 lần (p95 9 ms so với 5 ms) không phải vấn đề với người dùng; percentile 20.000 mẫu của HTML report là hành vi của JMeter; RAM Soak dao động, không tăng đều.

![Trang Issues lọc label hw: HW05](bugs/issues_hw05.png)

---

## 4. Task 2: AI phân tích log, săn chỗ hiểu sai

Bản AI: [`analysis/ai_raw/analysis.md`](analysis/ai_raw/analysis.md) (commit `73405f2`). Bản kiểm: [`analysis/04_analysis.md`](analysis/04_analysis.md) (commit `22914ef`, `a283734`).

Cách làm:

- AI đọc năm file `.jtl` (Load, Stress, Spike, Soak, Stress hỏng), `monitor.csv`, `jmeter.log`, và được đọc mã backend để đối chiếu nguyên nhân và đề xuất tối ưu (D3). AI viết phân tích, ngưỡng đề xuất (NT-01 đến NT-06), giả thuyết điểm nghẽn (GT-01 đến GT-05) và đề xuất tối ưu (O-01 đến O-08, P-01, P-02).
- Bước `verify` tính lại mọi con số từ `.jtl` thô bằng `summarize_jtl.py` và hai script viết mới ([`analysis/verify/verify_blocks.py`](analysis/verify/verify_blocks.py), [`verify_other.py`](analysis/verify/verify_other.py)), không dùng script của AI; cấu hình JMeter đọc bằng `javap` trên `ApacheJMeter_http.jar`.

Kết quả đối chiếu: 92 mã `S-nn`.

| Kết luận | Số mã | Ví dụ |
|---|---|---|
| Đúng | 75 | Số mẫu, số lỗi, mốc thời gian, RPS, điểm gãy bậc 4, hồi phục |
| Đúng, lệch cách tính | 9 | Percentile: AI dùng `numpy.percentile` nội suy tuyến tính, JMeter dùng cách "weibull". 112 trên 312 ô `p90`, `p95`, `p99` lệch, lớn nhất 48,5 ms; với 27 mẫu (khoảng đầu Spike) hai cách cho 7,7 so với 110,6 ms. Không kết luận nào đổi |
| Sai | 2 | S-80, S-71 (dưới đây) |
| Không kiểm được | 6 | Ước lượng hiệu quả tối ưu, độ trễ vòng sự kiện không có trong log |

Hai chỗ AI hiểu sai:

- S-80: AI nói JMeter mặc định đóng kết nối đầu mỗi vòng (`jmeter.properties:104`), nên `POST /api/register` luôn mở kết nối mới và bị từ chối khi server chậm. Thực tế cả 3 plan bật "Same user on each iteration"; khi đó `HTTPHC4Impl` bỏ qua thuộc tính đó, kết nối được giữ qua các vòng. Ở Soak, `POST /api/register` chỉ 2,0% dòng có `Connect` > 0. Kết nối mới trong Spike tăng lại ở giây 239 đến 249, cách đợt vào đỉnh đúng 60 giây, khớp `httpclient4.time_to_live` = 60.000 ms: Khoảng 1.950 kết nối mở trong 10 giây nên hết hạn cùng lúc, đúng lúc server đang chậm. AI sai vì đọc giá trị mặc định toàn cục mà không kiểm thiết lập của Thread Group ghi đè nó. Nếu tin AI thì đề xuất P-02 đưa thông tin sai vào report và ngưỡng NT-04 (1.200 kết nối) gán lỗi cho số kết nối, trong khi Stress giữ 2.000 kết nối mà không bị từ chối.
- S-71: AI kết luận hàng đợi bắt đầu khi vượt khoảng 200 lệnh ghi mỗi giây ("bậc 3 197 còn ổn, bậc 4 210 đến 220 thì gãy"). AI bỏ cửa sổ [450, 480) của bậc 4: Chỉ 203,2 ghi/giây nhưng p95 cao nhất bậc (2.212 ms). Plan là mô hình đóng nên tốc độ ghi là hệ quả của thời gian phản hồi, không dùng làm ngưỡng gây gãy được.

Ngưỡng AI đề xuất và chốt:

| Ngưỡng | AI đề xuất | Chốt |
|---|---|---|
| NT-01 | RPS ổn định tối đa 525 (1.200 thread), mức vận hành 425 (960 thread) | Giữ, chỉ cho W3 trên máy `LAPTOP-HH13KAN9`, JMeter chạy chung máy |
| NT-02 | p95 mỗi label ≤ 20 ms ở 100 thread, ≤ 100 ms ở 960 thread | Giữ; ở 960 thread tính trên cả pha giữ, không trên từng phút |
| NT-03 | 0% lỗi kết nối tới 1.200 thread; error tổng ≤ 0,1% | Giữ, kèm ghi chú lỗi kết nối có thể một phần do JMeter (S-80) |
| NT-04 | ≤ 1.200 kết nối đồng thời | Bỏ: Căn cứ sai (S-80) |
| NT-05 | RSS ≤ 250 MB; xu hướng Soak ≤ 5 MB/phút | Giữ, nói rõ đo cột `rss_mb` (working set) |
| NT-06 | CPU 5 phút cuối Soak ≤ 1,2 × 5 phút đầu | Chỉ làm cảnh báo (đo được 1,31), không dùng để đạt / không đạt |

Đề xuất tối ưu: 9 feasible, 1 hallucinated.

| Mã | Đề xuất | Kết luận | Lý do chính |
|---|---|---|---|
| O-01 | `UNIQUE INDEX` trên `users(email)` | Feasible | Nhắm đúng chỗ login chậm theo số tài khoản (3,5 so với 1,1 ms); làm đăng ký trùng email trả 500, cần đối chiếu FR-01 |
| O-02 | `PRAGMA journal_mode=WAL`, `synchronous=NORMAL` | Feasible | Một kết nối SQLite, lệnh đi tuần tự; `POST /api/cart` (không chạm DB) chậm ít hơn hẳn |
| O-03 | Chỉ `UPDATE` khi đăng nhập có gì để mở khóa | Feasible | Bớt 1 trong 3 lệnh ghi mỗi vòng; kỳ vọng "dưới mức 197" không có căn cứ (S-71) |
| O-04 | Cache sản phẩm theo id | Feasible | Chỉ 5 sản phẩm; phải xóa cache ở các route sửa sản phẩm |
| O-05 | Tăng `keepAliveTimeout`, `headersTimeout` | Feasible | Nhắm đúng "Connection reset" trên kết nối dùng lại sau think-time (Node mặc định 5.000 ms) |
| O-06 | Giới hạn request đang xử lý, trả 503; `backlog` lớn hơn | Feasible (một phần chưa kiểm) | Hiệu quả của `backlog` trên Windows 11 Home chưa kiểm |
| O-07 | Xóa giỏ sau checkout | Feasible | Đúng FR-08 (issue #14); mức tiết kiệm 10 đến 20 MB không kiểm được |
| O-08 | Nhiều tiến trình Node (`cluster`) | Feasible, không giúp W3 | CPU backend chưa tới một nhân; nhiều tiến trình cùng ghi một file SQLite sẽ tranh khóa |
| P-01 | Nghỉ một think-time sau request lỗi | Feasible | Nhắm đúng cơ chế tự khuếch đại (trung vị 15 lỗi mỗi thread) |
| P-02 | Ghi trong report rằng mỗi vòng mở kết nối mới | Hallucinated | Dựa trên hành vi JMeter không áp cho plan này (S-80) |

Rút ra: Các bảng AI in thẳng từ script đều đúng; hai lỗi đều nằm ở phần diễn giải, chỗ AI chọn số ủng hộ giả thuyết (S-71) hoặc tin giá trị mặc định mà không kiểm cấu hình thật (S-80).

---

## 5. Task 3: Đề xuất Continuous Performance Testing

Chi tiết: [`ci-proposal/ci_proposal.md`](ci-proposal/ci_proposal.md) (commit `915897e`). Mô hình dựng trên chính bài này: Workflow W3, plan Load đã review, ngưỡng NT-01 đến NT-06 ở Task 2 và máy `LAPTOP-HH13KAN9`. Hai phần cốt lõi đã viết thành script và chạy thử trên log thật: [`decide.py`](ci-proposal/decide.py) (quyết định có chạy) và [`p95_gate.py`](ci-proposal/p95_gate.py) (cắm cờ p95).

Kết luận: Theo dõi commit của eshop-sut, chỉ chạy tải khi thay đổi nằm trên đường đi của request W3, và cắm cờ hồi quy p95 bằng ngưỡng ba vế cộng một lần chạy lại. Trên log của bài, cách này đưa báo động giả về 0 mà vẫn bắt được login chậm thêm 8 ms ở 100 thread.

![Flow chart Continuous Performance Testing](ci-proposal/flowchart.png)

Mô hình:

1. Theo dõi commit: eshop-sut là repo của người khác nên không gắn webhook được. Workflow tự hỏi mỗi 15 phút, so SHA mới với `last_sha.txt`; chạy nightly lúc 02:00 và cho chạy tay trước khi phát hành. Runner self-hosted là chính máy đo, các lần chạy xếp hàng, vì baseline chỉ có nghĩa trên cùng phần cứng.
2. Quyết định có chạy (`decide.py`): Tầng 0 (bỏ qua) nếu thay đổi nằm ngoài backend hoặc ở route ngoài W3; tầng 1 (smoke 100 thread, khoảng 8 phút) nếu đổi route của W3 mà không có câu lệnh DB; tầng 2 (thêm 960 thread, khoảng 16 phút) nếu đổi câu lệnh DB, phần dùng chung của `server.js`, `database.js` hoặc `package.json`; tầng 3 (Stress, Spike, Soak) chỉ chạy tay. Chạy thử trên 7 commit mẫu và commit thật `85af3ba`, `decide.py` xếp tầng đúng như bảng.
3. Cắm cờ p95 (`p95_gate.py`): Đọc `.jtl`, không đọc HTML report (cửa sổ 20.000 mẫu). Cổng cứng chặn ngay khi có lỗi kết nối, error > 0,1% hoặc p95 vượt SLO (20 ms ở 100 thread, 100 ms ở 960 thread). Hồi quy khi p95 của một label vượt `max(1,2 × B, B + 5 ms, B + 3 × 1,4826 × MAD)`, với B là trung vị p95 của 5 lần PASS gần nhất. Label dưới 100 mẫu không cắm cờ. Hồi quy phải lặp lại ở lần chạy lại mới chặn; chỉ lần PASS vào baseline.

Đánh đổi, có số từ `demo_gate.py` chạy trên cửa sổ 60 giây của Load và Soak (mã không đổi, nên mọi lần cắm cờ là báo động giả):

| Quy tắc | Load: Báo động giả (trên 5) | Soak: Báo động giả (trên 10) | Soak: Sau chạy lại (trên 9) |
|---|---|---|---|
| Chỉ tương đối 1,2 × B | 2 | 5 | 2 |
| Hai vế (thêm B + 5 ms) | 0 | 4 | 1 |
| Ba vế (mặc định) | 0 | 0 | 0 |

- Báo động giả: Ở Soak, p95 mỗi phút của `POST /api/checkout` dao động 28 đến 53 ms trên cùng một bản build, nên ngưỡng tương đối đơn thuần báo sai 5 trên 10 lần.
- Độ nhạy: Cái giá của ba vế là ở 960 thread phải chậm thêm 40 ms ở `POST /api/login` mới bị cắm cờ (+20 ms vẫn PASS), trong khi ở 100 thread chỉ cần 8 ms. Vì vậy tầng 1 bắt hồi quy nhỏ, tầng 2 bắt hồi quy lớn và lỗi dưới tải.
- Cổng cứng: Lần Spike so với baseline Load bị FAIL với 9 lý do, đầu tiên là 31.834 lỗi kết nối.
- Chi phí máy: Một lần tầng 2 giữ máy khoảng 16 phút, có chạy lại thì khoảng 32 phút. 10 commit backend mỗi ngày, nếu chạy riêng từng commit, là khoảng 1,5 đến 3 giờ giữ máy. Gộp các commit giữa hai lần hỏi giảm số lần chạy nhưng làm việc tìm commit gây hồi quy khó hơn.
- Tầng 0 tiết kiệm nhiều nhất: Ở commit thật của eshop-sut, 60 trên 66 file đổi nằm ngoài backend.
- Bỏ sót: Quy tắc theo file có thể xếp thấp một thay đổi chỉ lộ khi chạy lâu (xóa giỏ sau checkout vào tầng 1); thay đổi chỉ làm chậm route ngoài W3 không bao giờ bị cắm cờ. Nightly và tầng 3 là lưới đỡ.
- Sai lệch không do mã: TTL kết nối của JMeter (S-80) có thể làm cổng "0 lỗi kết nối" chặn oan; dữ liệu tích lũy nếu quên bật lại backend; cập nhật Windows, đổi phiên bản JMeter, Java, Node làm baseline cũ không còn so được.

Giới hạn: `perf-ci.yml` mới là mẫu, hai bước chạy theo tầng và cập nhật baseline chưa viết; số báo động giả lấy từ các cửa sổ trong một lần chạy, chưa phải từ 5 lần chạy độc lập.

---

## 6. Agent Skill

Thư mục: [`skills/performance-testing/`](skills/performance-testing/SKILL.md). Bản trong repo là nguồn chính; bản cho Claude Code nạp ở `.claude/skills/` chép từ đây và kiểm bằng `diff -r` sau mỗi lần sửa.

| Thành phần | Nội dung |
|---|---|
| `SKILL.md` | Phạm vi 8 bước (`workload`, `data`, `plan`, `review`, `run`, `analyze`, `verify`, `bugs`), cách nhận biết bước tiếp theo từ trạng thái thư mục, quy tắc cứng (chỉ chạy vào `localhost`, kết quả chỉ từ lần chạy thật, `ai_raw/` không sửa, AI không tự commit), điểm dừng chờ sinh viên |
| `references/` | Một file cho mỗi bước (`step-*.md`), `rules.md`, `jmeter-patterns.md` (XML đã chạy được trên JMeter 5.6.3, cách dựng Load, Stress, Spike, Soak không cần plugin), `lessons.md` (checklist từng bước, lỗi JMeter hay gặp, "Rút từ lần làm thật") |
| `assets/templates/` | Mẫu bản AI, bảng thay đổi, kết quả, bản kiểm phân tích, bug report |
| `scripts/` | `check_jmx.py` (`check`, `same`, `changes`, `format`), `summarize_jtl.py` (tóm tắt `.jtl`, percentile và RPS như HTML report, đối chiếu `statistics.json`), `monitor_process.py` (CPU, RAM của tiến trình theo cổng) |

Skill viết trước khi làm bài (commit `f1dcb5d`), rồi được sửa 6 lần trong lúc dùng thật trên W3 (commit `[skill]`):

| Gặp ở | Vấn đề | Sửa trong skill | Commit |
|---|---|---|---|
| `workload` | Lẫn `duration` với thời gian giữ; thiếu `Content-Type`; header ghi không nhất quán | Thêm bài học và 2 mục checklist `workload` | `93d9d85` |
| `review` Load | JSON Assertion qua che `failureMessage` của assertion fail | Cảnh báo và mẫu JSR223 Assertion trong `jmeter-patterns.md` | `7285ce3` |
| `run` Load | Video bắt buộc nhưng bước `run` không nói rõ | `step-run.md` nêu khi nào phải quay | `3c52f4d` |
| `run` Load | Ảnh Task Manager không thấy tài nguyên của `node.exe` | Checklist dùng tab Processes, lọc theo tên tiến trình | `599f2d7` |
| `plan` Stress | `check_jmx.py` báo nhầm 6 WARN "không có timer" vì không lần theo Module Controller | Sửa script; báo ERROR khi Module Controller trỏ sai Test Fragment | `36edfb8` |
| `run` Stress | CSV hết giữa chừng làm hỏng lần chạy, Recovery 0 mẫu | Bài học: Pha hồi phục dùng file riêng, tính dư dòng cho lúc lỗi kết nối hàng loạt | `8b5b436` |

Demo trên nhóm auth-heavy của W3 ([`demo/auth-heavy/`](demo/auth-heavy/)), video https://youtu.be/5yI5K0j8Lkg: Dùng skill trọn 8 bước cho `POST /api/register`, `POST /api/login`, `GET /api/users/me`.

- `workload`, `data`, `plan`: Bản AI áp ngay các bài học từ W3 (`Content-Type`, cột `duration` riêng, JSR223 Assertion, CSV `stopThread`, dư dòng cho lỗi kết nối). Ba bảng "Thay đổi so với bản AI" đều 0 dòng; plan `23120061_DemoAuth_20261201.jmx` giữ nguyên bản AI.
- `run` ([`03_results.md`](demo/auth-heavy/03_results.md)): 100 thread, ramp-up 60 giây, `duration` 240 giây; 11.565 request, 0 lỗi; pha giữ 54,48 RPS, p95 cao nhất 6 ms (`POST /api/register`). Đạt ngưỡng Load. Listener Aggregate Graph, khác ba plan Task 1.
- `verify` ([`04_analysis.md`](demo/auth-heavy/04_analysis.md)): 52 mã, 45 đúng, 6 sai, 1 không kiểm được. Hai lỗi chính cùng gốc: AI tính mốc 0 và cột `allThreads` trên mọi dòng gồm dòng TX, nên mọi mốc thời gian lệch 89 ms. Bốn lỗi còn lại là số AI đếm tay trong câu văn; mọi bảng in từ script đều đúng.
- `bugs`: Response của `POST /api/login` và `GET /api/users/me` trả trường `password` dạng rõ (trái SEC-01). Issue [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121), severity high ([`demo/auth-heavy/bugs/bug_report.md`](demo/auth-heavy/bugs/bug_report.md)).

---

## 7. Test Summary

Bảng ở [`README.md`](README.md) mục "Test Summary Report". Số "cả lần chạy" không tính dòng TX; RPS pha giữ là số dùng để so ngưỡng.

| Kịch bản | Test plan | Listener | Thread | Thời gian chạy | Số request | Error % | p95 Tổng (ms) | RPS |
|---|---|---|---|---|---|---|---|---|
| Load | `23120061_Load_20261130.jmx` | Aggregate Report | 100 | 420,0 giây | 16.036 | 0,00 | 4 | 38,20 (pha giữ 44,28) |
| Stress | `23120061_Stress_20261130.jmx` | View Results Tree (chỉ lỗi) | 400 → 2.000 (5 bậc), rồi 100 | 735,8 giây | 266.312 | 0,06 | 2.175 | 362,02 (bậc 3: 524,86) |
| Spike | `23120061_Spike_20261201.jmx` | Response Time Graph | 50, đỉnh 2.000 | 480,0 giây | 91.348 | 34,85 | 1.298,5 | 190,42 |
| Soak | `23120061_Load_20261130.jmx` (`-J`) | Aggregate Report | 960 | 720,3 giây (giữ 10 phút) | 281.012 | 0,00 | 31 | 390,25 (pha giữ 424,92) |

- Nhóm endpoint đã phủ: Auth-heavy, read-heavy, transactional, ở cả bốn kịch bản.
- Ngưỡng endurance: Tối đa 524,86 RPS ổn định (1.200 thread, p95 Tổng 125 ms, 0% lỗi); giữ được 424,92 RPS trong 10 phút ở 960 thread (p95 Tổng 32 ms, 0% lỗi); gãy ở 1.600 thread; trần Private của `node.exe` 240,6 MB, xu hướng Soak +0,73 MB/phút.
- Kết luận theo ngưỡng: Load đạt; Stress gãy ở 1.600 thread và hồi phục đạt; Spike không đạt (từ chối kết nối ở đỉnh, hồi phục chậm theo tiêu chí 1,2 lần); Soak đạt.
- Bug / vấn đề hiệu năng: 2 vấn đề hiệu năng ở Task 1 (issue mới #120, bình luận vào #119); 1 bug chức năng (bảo mật) từ demo skill (#121).


---

## AI Critique

AI sai, thiếu ở đâu. Lỗi nặng nhất của AI không nằm ở cú pháp `.jmx` mà ở những chỗ chỉ lộ ra khi chạy thật. Bản dữ liệu và plan Stress đặt một `users.csv` dùng chung cho mọi bậc, kèm `Stop thread on EOF`. Khi backend bắt đầu từ chối kết nối, mỗi vòng lỗi vẫn đọc một dòng mới, nên lần chạy Stress đầu hết dữ liệu ở giây 582 và phải chạy lại. Ở Task 2, AI chọn ba trong bốn cửa sổ đo hợp với giả thuyết "khoảng 200 lệnh ghi mỗi giây" và bỏ cửa sổ trái với nó (S-71). AI cũng khẳng định JMeter đóng kết nối ở đầu mỗi vòng theo giá trị mặc định, trong khi plan bật "Same user on each iteration" (S-80), nên đề xuất P-02 thành hallucinated.

Vì sao AI không bắt được. AI suy luận từ mặc định của công cụ và kiến thức chung, rồi không quay lại kiểm trên chính file plan hay chính dữ liệu. Khi số liệu khớp giả thuyết, AI dừng tìm. Bước chạy thử vài thread cũng không chạm tới tình huống hết dữ liệu hay lỗi kết nối hàng loạt, nên cả bản AI lẫn lần review của tôi đều bỏ sót lỗi CSV.

Nguyên tắc rút ra. Thứ nhất, mọi con số AI đưa ra phải tính lại từ `.jtl` thô bằng script, nhất là số nằm trong câu văn. Thứ hai, giả định về cấu hình phải đối chiếu với chính file plan và log của công cụ, không theo giá trị mặc định. Thứ ba, chạy thử ở điều kiện gần lần chính thức, và để một phiên AI chưa thấy kết quả tóm tắt làm phần phân tích, để bước kiểm có cái mà bắt.

---

## Mandatory Disclosure

"Tôi dùng AI (Claude Code, Anthropic, claude-opus-5-5) cho các việc sau: Phân tích đề và lập kế hoạch; viết Agent Skill `performance-testing` và sửa skill 6 lần theo những gì gặp khi làm thật; dẫn AI qua từng bước của skill để sinh bản gốc workload model, dữ liệu CSV, 3 test plan JMeter, chạy thử vài thread khi tôi nhờ, tóm tắt kết quả từ `.jtl` và `monitor.csv`; cho AI phân tích log ở Task 2 rồi tính lại từng con số của AI; soạn đề xuất Continuous Performance Testing và các script của Task 3; soạn và đăng issue, bình luận sau khi tôi duyệt; ghép giọng thu âm của tôi vào video Task 1; soạn báo cáo, README, các form và script hỗ trợ. Mọi bản gốc của AI giữ nguyên trong các thư mục `ai_raw/`, mọi chỗ sửa ghi trong bảng "Thay đổi so với bản AI". Tôi tự chọn workflow, trả lời mọi câu hỏi mở, tự chạy mọi lần chạy chính thức, tự chụp ảnh, quay video, thu âm lời thuyết minh và tự chấm điểm. Tôi chịu trách nhiệm về toàn bộ nội dung nộp."

---

## Self-Assessment

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1: Load testing | 30 | 30 |
| 2 | Task 1: Stress testing | 20 | 20 |
| 3 | Task 1: Spike testing | 20 | 20 |
| 4 | Task 2: AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | 10 |
| 5 | Task 3: Continuous Performance Testing proposal (G9.6) | 10 | 10 |
| 6 | Agent Skills | 10 | 10 |
| | Total | 100 | 100 |

---

## Appendix A: Prompt log

Xem [`prompt_log.md`](prompt_log.md) (và `prompt_log.pdf`), chỉ có trong file nộp, không đưa lên repo. Log xuất tự động từ transcript Claude Code bằng [`tools/export_prompt_log.py`](tools/export_prompt_log.py), chỉ gồm các phiên của HW05 (danh sách trắng). Mỗi lượt có mã `Cnn`, giờ, tên công cụ và model, session id, prompt nguyên văn, các thao tác AI đã làm (đọc, ghi file, chạy lệnh) và câu trả lời của AI.

| Phiên | Vai trò | Thời gian |
|---|---|---|
| `bcc9276a` | Phiên điều phối: Phân tích đề, viết skill, kiểm từng bước, commit, Task 3, báo cáo | 28/11 đến 02/12/2026 |
| `d7d13177` | Phiên làm bài Task 1 W3: Workload, data, plan, review, run của Load, Stress, Spike, Soak; bugs | 30/11 đến 01/12/2026 |
| `97036731` | Mở Task 2 lần đầu, dừng sau 2 phút | 01/12/2026 |
| `e7329821` | Task 2: `analyze`, `verify` | 01/12/2026 |
| `100db8e8` | Mở Task 3 bằng skill, dừng sau 2 phút (Task 3 làm ở phiên điều phối) | 01/12/2026 |
| `1ec66453` | Ghép giọng thu âm vào video Task 1 | 01/12/2026 |
| `3a46db2a` | Demo skill trên nhóm auth-heavy: `workload` tới `run` | 01/12/2026 |
| `0ec4cb3f` | Demo skill: `analyze` tới `bugs`, ở phiên mới để bản phân tích độc lập với số đã tóm tắt | 01/12/2026 |

---

## Appendix B: AI Audit Report

> Theo mẫu [AI-02] (5 mục cho mỗi artifact). Nguyên văn prompt và output ở `prompt_log.md` (Appendix A, dẫn bằng mã `Cnn`); bản gốc của AI ở các thư mục `ai_raw/`. Cột (4) dựa trên bảng "Thay đổi so với bản AI" của từng bước và các file kiểm (`analysis/04_analysis.md`, `demo/auth-heavy/04_analysis.md`).

Công cụ khai báo theo đề §8: Claude Code (Anthropic, claude-opus-5-5) là công cụ AI duy nhất; Apache JMeter 5.6.3; Task Manager của Windows làm resource monitor.

"I use AI tools for the following tasks" (Tôi dùng công cụ AI cho các việc dưới đây):

| Artifact | (1) Prompt + công cụ + thời gian | (2) Output AI | (3) Verdict | (4) Lý do | (5) Bản SV sửa |
|---|---|---|---|---|---|
| B01: Phân tích đề, file phân công nhóm, khung repo, `WORKFLOW.md` | Claude Code, phiên điều phối `bcc9276a`, C01 đến C08, 28/11 đến 29/11/2026 | Tóm tắt yêu cầu và file nộp; file phân công và mục 7 README repo nhóm; khung repo, `.gitignore`, `tools/`; `WORKFLOW.md` | VALID | Sinh viên duyệt từng phần trước khi commit; các quyết định D1 đến D3 thêm sau theo tiến độ, không phải sửa lỗi | Không sửa nội dung AI; thêm D1, D2, D3 vào `WORKFLOW.md` mục 9 |
| B02: Agent Skill `performance-testing` bản đầu | Phiên `bcc9276a`, C09 đến C14, 29/11/2026 (commit `f1dcb5d`) | `SKILL.md`, 11 file `references/`, 5 mẫu, 3 script | INCOMPLETE | Viết trước khi làm thật; 6 lần sửa sau khi dùng (mục 6) | Sinh viên duyệt thiết kế (8 bước, bỏ `compare`) và duyệt 6 lần sửa: `93d9d85`, `7285ce3`, `3c52f4d`, `599f2d7`, `36edfb8`, `8b5b436` |
| B03: Workload model W3 | Phiên làm bài `d7d13177`, C18 đến C26, 30/11/2026 | `design/ai_raw/workload.md` | INCOMPLETE | Bảng thay đổi 10 dòng: 2 Sai (nền Spike lẫn `duration` với thời gian giữ; cỡ `.jtl` Soak tính ở 400 thread), còn lại Thiếu hoặc Mơ hồ (`Content-Type`, header token, kiểu số của `price`, `Stop thread on EOF`, thời lượng Stress) | Sinh viên chốt 9 câu hỏi mở và nêu các chỗ sửa (C24, C26); bản chốt `design/01_workload.md` |
| B04: Dữ liệu CSV và script sinh | Phiên `d7d13177`, C31 đến C33, 30/11/2026 | `data/gen_data.py`, `users.csv` 50.000 dòng, `products.csv` | INCOMPLETE | 1 dòng Thiếu ở bước `data`; 50.000 dòng không đủ cho Stress khi lỗi kết nối đốt dòng (lộ ở lần Stress đầu) | `design/02_review.md` mục Dữ liệu; `users.csv` 200.000 dòng, 50.000 dòng đầu giữ nguyên MD5 (`62f1abd`) |
| B05: Load: `plan`, `review`, tóm tắt `run` | Phiên `d7d13177`, C34 đến C61, 30/11/2026 | Plan Load, các lần chạy thử, `design/03_results.md` mục Load | INCOMPLETE | 13 JSON Assertion che mất lý do fail thật, đổi sang mỗi request một JSR223 Assertion; thêm kiểm `name` | Sinh viên duyệt (`9c0ed1e`); tự chạy lại lần chính thức để video và ảnh Task Manager đạt yêu cầu |
| B06: Stress: `plan`, `review`, tóm tắt `run` | Phiên `d7d13177`, C64 đến C85, 30/11 đến 01/12/2026 | Plan Stress, chạy thử heap, `design/03_results.md` mục Stress | INCOMPLETE | CSV dùng chung cấp Test Plan kèm `stopThread` làm lần chạy đầu hết dữ liệu ở giây 582; cả bản AI lẫn bước review bỏ sót | CSV đặt trong từng thread group, 200.000 dòng (`a43681d`, `ec9b75e`); lần hỏng giữ ở `results/Stress_failed_run1/` |
| B07: Spike: `plan`, `review`, tóm tắt `run` | Phiên `d7d13177`, C86 đến C96, 01/12/2026 | Plan Spike, chạy thử, `design/03_results.md` mục Spike | VALID | Bảng thay đổi 0 dòng; số liệu khớp `statistics.json` | Không sửa |
| B08: Soak và ngưỡng endurance | Phiên `d7d13177`, C98, C102, 01/12/2026 | Checklist, lệnh chạy plan Load bằng `-J`, `design/03_results.md` mục Soak và Ngưỡng endurance | VALID | Số liệu khớp `.jtl` và `monitor.csv` khi phiên điều phối tính lại | Không sửa |
| B09: Bug report W3 | Phiên `d7d13177`, C109 đến C115; phiên `bcc9276a`, C117, C118, 01/12/2026 | `bugs/bug_report.md`, issue #120, bình luận #119, bình luận về TTL kết nối trên #120 | VALID | Chỉ đăng sau khi sinh viên duyệt; nội dung kiểm lại trên GitHub | Sinh viên duyệt nội dung, tải ảnh lên GitHub |
| B10: Hardware report | Phiên `bcc9276a`, C107 đến C110, 01/12/2026 | `hardware/hardware_report.md` từ ảnh dxdiag sinh viên chụp | VALID | Hostname `LAPTOP-HH13KAN9` khớp các bài trước | Không sửa |
| B11: Task 2 `analyze` | Phiên `e7329821`, C100 đến C105, 01/12/2026 | `analysis/ai_raw/analysis.md` | INCOMPLETE | 92 dòng số liệu: 75 Đúng, 9 Đúng lệch cách tính, 2 Sai (S-71, S-80), 6 không kiểm được; đề xuất P-02 Hallucinated | `analysis/04_analysis.md` (`22914ef`), phân loại đề xuất (`a283734`) |
| B12: Task 2 `verify` và phân loại đề xuất | Phiên `e7329821`, C106 đến C116, 01/12/2026 | `analysis/04_analysis.md`, `analysis/verify/*.py` | VALID | Phiên điều phối tính lại độc lập; S-80 xác nhận bằng log và mã nguồn JMeter | Sinh viên chốt các câu hỏi CH-verify |
| B13: Task 3 Continuous Performance Testing | Phiên `bcc9276a`, C120 đến C123, 01/12/2026 | `ci-proposal/` (đề xuất, `decide.py`, `p95_gate.py`, `demo_gate.py`, `perf-ci.yml`, flow chart) | INCOMPLETE | Trước khi giao, phiên điều phối tự sửa: `perf-ci.yml` gọi script chưa có, đổi thành bước ghi rõ "Chưa viết"; tầng 2 từ 1.200 về 960 thread cho khớp NT-01; thêm vế MAD vì Soak vẫn 4/10 báo động giả | Sinh viên duyệt thiết kế, chọn bản chạy được với runner self-hosted (`915897e`) |
| B14: Ghép giọng vào video Task 1 | Phiên `1ec66453`, C124 đến C134, 01/12/2026 | `_drafts/dub/dub.py`, `align_words.py`, video ghép 34:38 | INCOMPLETE | Cách tách đoạn theo khoảng im không dùng được vì khoảng nghỉ chỉ 1 đến 2 giây; chuyển sang chép lời bằng faster-whisper rồi dò với kịch bản | Sinh viên tự thu âm, xem lại video ghép, tải lên YouTube |
| B15: Demo skill trên nhóm auth-heavy | Phiên `3a46db2a`, C137 đến C160; phiên `0ec4cb3f`, C163 đến C180, 01/12/2026 | `demo/auth-heavy/` đủ 8 bước, issue #121 | INCOMPLETE | Bản `analyze` của demo: 52 mã, 45 Đúng, 6 Sai (S-03, S-22, S-26, S-29, S-37, S-40), 1 không kiểm được; dòng "Đã sửa trước khi giao" ở đầu file ghi thiếu, sửa trước khi commit | `demo/auth-heavy/04_analysis.md` (`8de5ad6`); sinh viên tự chạy `curl` tái hiện bug và chụp ảnh |
| B16: Phiên điều phối: Kiểm từng bước, commit message, sửa skill, xuất prompt log | Phiên `bcc9276a`, từ C15, 29/11 đến 01/12/2026 | Kiểm số liệu từ `.jtl` thô và `monitor.csv`, lệnh commit, sửa skill, `tools/export_prompt_log.py` | INCOMPLETE | Một số câu phiên điều phối viết phải sửa: Stress "tối đa 2.000 thread" thành 1.532 thread chạy cùng lúc, 22 lần GC thành 20, RPS từng bậc chia sai khoảng thời gian | Sửa trong `ec9b75e` và các commit review Stress |
| B17: Báo cáo, README, các form | Phiên `bcc9276a`, từ C183, 01/12 đến 02/12/2026 | `report.md`, README, 3 form [AI-02], [AI-03], [AI-05] | VALID | Số liệu lấy từ các file đã kiểm; sinh viên đọc và duyệt | Sinh viên duyệt điểm tự chấm và AI Critique |

### Tổng kết độ chính xác AI

| Chỉ số | Số lượng | Tỉ lệ |
|---|---|---|
| Tổng artifact AI sinh đã audit | 17 | 100% |
| VALID (đúng, dùng nguyên) | 7 | 41,2% |
| INVALID (sai, loại bỏ) | 0 | 0,0% |
| INCOMPLETE (chấp nhận sau khi sửa) | 10 | 58,8% |

### Kết luận: Khi nào nên, không nên dùng AI?

Nên dùng AI cho phần việc khối lượng lớn mà kiểm được bằng máy: Sinh khung `.jmx` theo mẫu đã chạy được, sinh dữ liệu có script tái lập, tóm tắt `.jtl` bằng script, soạn báo cáo từ số liệu đã kiểm. Không nên để AI tự kết luận về hiệu năng khi chưa có bước tính lại từ log thô, và không nên tin giả định của AI về cấu hình công cụ hay hành vi hệ thống khi nó chưa đọc chính file plan và log. Các quyết định về tham số tải, ngưỡng và việc đăng issue phải do người làm bài chốt.
