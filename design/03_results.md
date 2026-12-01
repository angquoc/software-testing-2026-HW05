# W3 Khách mới đăng ký rồi mua: Kết quả chạy chính thức

## Load

Trạng thái: Sinh viên đã chốt (30/11/2026). Số liệu do AI tóm tắt bằng script.

- Plan: `test-plans/23120061_Load_20261130.jmx` (commit `9c0ed1e`), tham số mặc định: 100 thread, ramp-up 120 giây, duration 420 giây
- Chạy: 2026-11-30, mẫu đầu 21:43:26, mẫu cuối kết thúc 21:50:26 (420,0 giây); người chạy: 23120061; non-GUI (D2)
- Reset trước khi chạy: Bật lại backend `node server.js` lúc 21:42:26 (DB seed lại: 2 tài khoản, 5 sản phẩm, 0 đơn); kiểm `curl.exe http://localhost:3000/api/products` trả 5 sản phẩm. Không chạy thử sau khi bật lại
- Máy lúc chạy: JMeter và backend chung máy `LAPTOP-HH13KAN9`. Ngoài các cửa sổ PowerShell, Task Manager và công cụ quay màn hình (Snipping Tool), sinh viên không mở ứng dụng nào khác; các tiến trình chạy ngầm vẫn còn. RAM toàn máy dùng 48,4% đến 55,4% (`monitor.csv`, cột `sys_mem_pct`)
- Bằng chứng: `results/Load/23120061_Load_20261130.jtl` (17.984 dòng, 2,4 MB), `html/`, `jmeter.log`, `monitor.csv`, `load_running_taskmanager.png` (JMeter cùng Task Manager tab Processes, `node` PID 12124 và Java PID 29808), `load_aggregate_report.png`, video `load_running.mp4` (9:06, không commit)

### Số liệu

Lệnh: `python -I skills/performance-testing/scripts/summarize_jtl.py results/Load/23120061_Load_20261130.jtl --compare-stats results/Load/html/statistics.json`; đối chiếu `statistics.json`: Khớp hết.

Cả lần chạy (gồm ramp-up):

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 2048 | 0 | 0.00 | 3.5 | 1 | 3.0 | 5.0 | 6.0 | 10.0 | 95 | 4.88 |
| POST /api/login | 2038 | 0 | 0.00 | 1.2 | 0 | 1.0 | 2.0 | 2.0 | 4.0 | 12 | 4.89 |
| GET /api/users/me | 2038 | 0 | 0.00 | 0.7 | 0 | 1.0 | 1.0 | 1.0 | 3.0 | 7 | 4.89 |
| GET /api/products/:id | 4021 | 0 | 0.00 | 0.9 | 0 | 1.0 | 2.0 | 2.0 | 4.0 | 17 | 9.70 |
| POST /api/cart | 1983 | 0 | 0.00 | 0.8 | 0 | 1.0 | 1.0 | 2.0 | 3.0 | 5 | 4.86 |
| POST /api/checkout | 1960 | 0 | 0.00 | 4.0 | 2 | 4.0 | 5.0 | 6.0 | 10.4 | 30 | 4.84 |
| GET /api/orders/:id | 1948 | 0 | 0.00 | 0.8 | 0 | 1.0 | 1.0 | 2.0 | 3.0 | 12 | 4.83 |
| Tổng | 16036 | 0 | 0.00 | 1.6 | 0 | 1.0 | 4.0 | 4.0 | 7.0 | 95 | 38.20 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX W3 customer journey | 1948 | 0 | 0.00 | 12.8 | 5 | 12.0 | 17.0 | 19.0 | 25.0 | 138 | 4.84 |

Pha giữ ổn định (bỏ 120 giây ramp-up, CH-workload-08): Lọc các dòng có `timeStamp` từ mẫu đầu + 120.000 ms ra một bản sao ngoài `results/` (14.838 trên 17.984 dòng), rồi chạy cùng lệnh `summarize_jtl.py <bản sao> --timeline 0`:

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GET /api/products/:id | 3325 | 0 | 0.00 | 0.9 | 0 | 1.0 | 2.0 | 2.0 | 4.0 | 17 | 11.09 |
| POST /api/login | 1660 | 0 | 0.00 | 1.1 | 0 | 1.0 | 2.0 | 2.0 | 4.0 | 10 | 5.53 |
| GET /api/users/me | 1660 | 0 | 0.00 | 0.7 | 0 | 1.0 | 1.0 | 1.0 | 3.0 | 7 | 5.53 |
| POST /api/checkout | 1661 | 0 | 0.00 | 3.9 | 2 | 4.0 | 5.0 | 6.0 | 10.0 | 21 | 5.54 |
| POST /api/cart | 1661 | 0 | 0.00 | 0.7 | 0 | 1.0 | 1.0 | 2.0 | 3.0 | 5 | 5.54 |
| GET /api/orders/:id | 1657 | 0 | 0.00 | 0.8 | 0 | 1.0 | 1.0 | 2.0 | 3.0 | 12 | 5.53 |
| POST /api/register | 1657 | 0 | 0.00 | 3.3 | 1 | 3.0 | 4.0 | 5.0 | 10.0 | 24 | 5.53 |
| Tổng | 13281 | 0 | 0.00 | 1.5 | 0 | 1.0 | 4.0 | 4.0 | 6.0 | 24 | 44.28 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX W3 customer journey | 1557 | 0 | 0.00 | 12.3 | 5 | 12.0 | 16.0 | 17.0 | 23.4 | 40 | 5.52 |

Theo thời gian (lệnh đầu tiên, khoảng 60 giây):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 0s | 51 | 693 | 0.00 | 2.4 | 6.0 | 95 | 11.55 |
| 60s | 100 | 2066 | 0.00 | 1.7 | 5.0 | 17 | 34.43 |
| 120s | 100 | 2669 | 0.00 | 1.7 | 5.0 | 16 | 44.48 |
| 180s | 100 | 2660 | 0.00 | 1.5 | 4.0 | 19 | 44.33 |
| 240s | 100 | 2658 | 0.00 | 1.5 | 4.0 | 13 | 44.30 |
| 300s | 100 | 2667 | 0.00 | 1.6 | 4.0 | 24 | 44.45 |
| 360s | 100 | 2623 | 0.00 | 1.5 | 4.0 | 21 | 43.72 |

Dòng TOTAL trong ảnh Aggregate Report (`load_aggregate_report.png`) là 17.984 mẫu, p95 12 ms, khác dòng Tổng ở trên (16.036 mẫu, p95 4 ms). Listener trong GUI cộng cả 1.948 dòng TX vào TOTAL; HTML report và `summarize_jtl.py` thì không. Khi trích số trong report dùng dòng Tổng của HTML report.

### So với ngưỡng

Ngưỡng ở `01_workload.md` mục 6, so trên pha giữ ổn định.

| Tiêu chí | Ngưỡng | Thực tế | Kết luận |
|---|---|---|---|
| p95 mỗi label | ≤ 800 ms | Cao nhất 6 ms (`POST /api/checkout`); cả lần chạy cao nhất cũng 6 ms (`POST /api/register`, `POST /api/checkout`) | Đạt |
| Error % | ≤ 1% | 0,00% (0 trên 13.281 mẫu; cả lần chạy 0 trên 16.036) | Đạt |
| Backend không dừng | Không dừng | `monitor.csv` đo liên tục tới 21:50:34, sau mẫu cuối | Đạt |
| Khóa tài khoản | Không có 403 | Không có mẫu lỗi nào ở `POST /api/login` | Đạt |

So với ước tính ở `01_workload.md` mục 5:

| Chỉ số | Ước tính | Thực tế |
|---|---|---|
| RPS pha giữ | 44 | 44,28 |
| Số mẫu (không gồm TX) | khoảng 15.800 | 16.036 |
| Tài khoản mới (số lần `POST /api/register`) | khoảng 2.000 | 2.048 |
| Cỡ `.jtl` | khoảng 4 MB (250 byte mỗi dòng) | 2,4 MB (khoảng 133 byte mỗi dòng, gồm cả dòng TX) |

### Lỗi

Không có mẫu lỗi nào (`success` = `false`: 0 dòng, kể cả 1.948 dòng TX). `jmeter.log` không có ERROR hay Exception.

Số vòng dở dang: 2.048 lần đăng ký, 1.948 dòng TX hoàn tất, chênh 100, đúng bằng số thread: Mỗi thread có một vòng bị cắt khi hết `duration` (không sinh dòng TX, `02_review.md` mục Load). Không tính là lỗi.

### Tài nguyên

Lệnh: `python skills/performance-testing/scripts/monitor_process.py --summary results/Load/monitor.csv`

```
- 90 lần đo, từ 2026-11-30T21:43:09 đến 2026-11-30T21:50:34 (450 giây)
- CPU (% toàn máy): Trung bình 0.1, cao nhất 0.3
- Working set (MB): Đầu 47.8, cuối 167.9, cao nhất 168.5
- Private (MB): Đầu 59.0, cuối 206.8, cao nhất 207.2
- Xu hướng Private: Trung bình 10% đầu 60.5 MB, 10% cuối 206.6 MB, chênh +146.1 MB trong 7.4 phút (+19.68 MB/phút)
```

Đọc thêm từng dòng của `monitor.csv`:

- Một tiến trình duy nhất (PID 12124), khớp PID của `node` trong ảnh Task Manager.
- CPU của `node.exe` theo một lõi (`cpu_pct_one_core`) cao nhất 5,6%. CPU toàn máy (`sys_cpu_pct`) cao nhất 14,1%.
- Private MB tăng theo bậc: 59,0 MB (21:43:09, trước khi chạy), 83,3 MB (21:45:09), 100,7 MB (21:45:39), 139,0 MB (21:46:29), 205,1 MB (21:48:29), giữ quanh 206 đến 207 MB tới hết.
- Mức "+19,68 MB/phút" của dòng xu hướng so 10% đầu (trước khi tải lên đủ) với 10% cuối, nên không phải tốc độ tăng đều trong pha giữ: Từ 21:48:29 tới 21:50:34 Private chỉ đổi từ 205,1 lên 206,8 MB.

### Nhận xét

- Ở 100 thread (44,3 RPS pha giữ), mọi label có p95 từ 1 tới 6 ms, không có lỗi. Ngưỡng Load đạt với khoảng cách rất xa (6 ms so với 800 ms).
- Hai request ghi DB bằng INSERT chậm nhất: `POST /api/checkout` (p95 6 ms) và `POST /api/register` (p95 5 ms trong pha giữ). Các request còn lại có p95 không quá 2 ms. Giả thuyết: Do INSERT vào SQLite; chưa có bằng chứng đo riêng.
- Backend dùng dưới 6% của một lõi CPU. Ở mức tải này chưa thấy dấu hiệu nghẽn ở CPU hay thời gian phản hồi; bậc Stress đầu tiên (200 thread) nhiều khả năng vẫn dưới điểm gãy (giả thuyết, chờ Stress).
- Private MB của backend tăng theo bậc tới khoảng 207 MB rồi đứng từ 21:48:29. Working set thì vẫn tăng trong cùng khoảng đó: Từ 117,3 MB (21:48:34) lên 143,5 MB (21:49:24), rồi lên 168,4 MB (21:50:24). Giả thuyết: Heap của V8 cấp phát trước theo bậc (Private), rồi phần đã cấp được dùng dần (Working set tăng); dữ liệu tích lũy (giỏ hàng trong RAM, `01_workload.md` mục 2 đặc điểm 6) chưa đủ lớn để phân biệt trong 7 phút. Ở Soak cần xem cả hai cột: Working set có dừng ở dưới Private không, và Private có lên bậc mới không.

## Stress

Trạng thái: Sinh viên đã chốt (01/12/2026). Số liệu do AI tóm tắt bằng script.

- Plan: `test-plans/23120061_Stress_20261130.jmx` (commit `a43681d`, đã sửa CSV sau lần chạy hỏng 01:39, xem `02_review.md` mục Stress), chạy với `-Jstep_threads=400`: 5 bậc 400 / 800 / 1200 / 1600 / 2000 thread, mỗi bậc 120 giây gồm 30 giây ramp-up; Recovery 100 thread từ giây 615 trong 120 giây
- Chạy: 2026-12-01, mẫu đầu 02:15:15, mẫu cuối kết thúc 02:27:30 (735,8 giây); người chạy: 23120061; non-GUI
- Reset trước khi chạy: Bật lại backend `node server.js` lúc 02:14:45 (DB seed lại); kiểm `curl.exe http://localhost:3000/api/products` trả 5 sản phẩm
- Máy lúc chạy: JMeter và backend chung máy `LAPTOP-HH13KAN9`; ngoài PowerShell, Task Manager và Snipping Tool không mở ứng dụng nào khác
- Bằng chứng: `results/Stress/23120061_Stress_20261130.jtl` (298.938 dòng, 41 MB), `html/`, `jmeter.log`, `monitor.csv`, `stress_view_result_tree.png`, 6 ảnh `stress_step1_400.png` tới `stress_step5_2000.png` và `stress_recovery_100.png` (cắt từ video ở mốc đủ tải của từng bậc), video `stress_running.mp4` (14:25, không commit)
- Dữ liệu dùng: 33.871 dòng `users.csv` (5 bậc) và 639 dòng `users_recovery.csv`; `jmeter.log` không có "End of file", `OutOfMemoryError` hay ERROR

### Số liệu

Lệnh: `python -I skills/performance-testing/scripts/summarize_jtl.py results/Stress/23120061_Stress_20261130.jtl --compare-stats results/Stress/html/statistics.json --timeline 30`

Đối chiếu `statistics.json`: Số mẫu, số lỗi, Avg khớp; p90, p95, p99 lệch ở mọi label. Nguyên nhân đã kiểm: HTML report của JMeter tính percentile trên cửa sổ trượt 20.000 mẫu cuối của mỗi label (`jmeter.reportgenerator.statistic_window`, mặc định 20.000, dòng 80 của `user.properties` để comment). Ở Stress mọi label có trên 20.000 mẫu, nên percentile của HTML report chỉ phản ánh phần cuối lần chạy (bậc 2.000 thread). Tính lại percentile trên 20.000 mẫu cuối của từng label thì khớp HTML report từng số (ví dụ p95 `POST /api/register` 3284,00 so với 3284,0; p95 Tổng 3644,95 so với 3644,95). Số dưới đây là của cả lần chạy, tính trên mọi mẫu. Lần Load không bị vì mọi label dưới 20.000 mẫu.

Cả lần chạy:

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 34510 | 0 | 0.00 | 553.6 | 1 | 33.0 | 2016.0 | 2683.0 | 3483.0 | 4291 | 46.91 |
| POST /api/login | 33892 | 0 | 0.00 | 461.1 | 0 | 24.0 | 1722.0 | 2298.0 | 3423.0 | 4291 | 46.23 |
| GET /api/users/me | 33587 | 0 | 0.00 | 410.6 | 0 | 21.0 | 1609.2 | 2018.6 | 3285.7 | 4316 | 45.82 |
| GET /api/products/:id | 66328 | 61 | 0.09 | 314.6 | 0 | 9.0 | 1279.0 | 1880.0 | 2920.0 | 4245 | 90.75 |
| POST /api/cart | 32851 | 36 | 0.11 | 130.5 | 0 | 3.0 | 495.0 | 743.0 | 1235.4 | 2305 | 45.31 |
| POST /api/checkout | 32691 | 76 | 0.23 | 488.1 | 1 | 32.0 | 1804.0 | 2398.4 | 3529.2 | 4289 | 45.33 |
| GET /api/orders/:id | 32453 | 0 | 0.00 | 567.2 | 0 | 35.0 | 2062.0 | 2756.0 | 3739.9 | 4542 | 45.10 |
| Tổng | 266312 | 173 | 0.06 | 405.7 | 0 | 17.0 | 1602.0 | 2175.0 | 3366.9 | 4542 | 362.02 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX W3 customer journey | 32626 | 173 | 0.53 | 2958.5 | 4 | 1419.5 | 7978.3 | 9220.0 | 11155.7 | 13164 | 45.33 |

Theo bậc, chỉ khoảng đủ tải (90 giây cuối mỗi bậc; Recovery từ giây 645): Lọc các dòng có `timeStamp` trong khoảng ra bản sao ngoài `results/`, chạy `summarize_jtl.py <bản sao> --timeline 0`. Cột RPS = số mẫu bắt đầu trong khoảng chia độ dài khoảng (90 giây; Recovery từ giây 645 tới mẫu cuối, 90,8 giây), không lấy RPS của script vì script chia cho khoảng từ mẫu đầu tới lúc mẫu cuối kết thúc, dài hơn 90 giây khi request mất vài giây; CPU và Private lấy từ các dòng `monitor.csv` trong cùng khoảng.

| Bậc | Thread | Khoảng (giây) | Mẫu | RPS | p95 Tổng (ms) | p95 cao nhất (ms) | Error % | CPU `node.exe` một lõi TB / cao nhất (%) | Private cao nhất (MB) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 400 | 30 đến 120 | 15955 | 177.28 | 4.0 | 6.0 (`POST /api/checkout`) | 0.00 | 12,2 / 16,5 | 212,1 |
| 2 | 800 | 150 đến 240 | 31969 | 355.21 | 8.0 | 14.0 (`POST /api/checkout`) | 0.00 | 21,6 / 25,3 | 213,5 |
| 3 | 1200 | 270 đến 360 | 47237 | 524.86 | 125.0 | 135.0 (`POST /api/checkout`) | 0.00 | 28,2 / 31,9 | 153,5 |
| 4 | 1600 | 390 đến 480 | 51355 | 570.61 | 1850.0 | 2108.1 (`GET /api/orders/:id`) | 0.00 | 30,0 / 36,8 | 231,0 |
| 5 | 2000 | 510 đến 600 | 56645 | 629.39 | 3304.0 | 3624.9 (`GET /api/orders/:id`) | 0.26 | 42,0 / 70,6 | 240,6 |
| Recovery | 100 | 645 đến 735 | 4042 | 44.52 | 5.0 | 7.0 (`POST /api/checkout`) | 0.00 | 4,7 / 10,3 | 237,9 |

Theo thời gian (lệnh đầu tiên, khoảng 30 giây):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 0s | 400 | 2961 | 0.00 | 2.2 | 5.0 | 173 | 98.70 |
| 30s | 400 | 5215 | 0.00 | 1.5 | 4.0 | 25 | 173.83 |
| 60s | 400 | 5321 | 0.00 | 1.5 | 4.0 | 22 | 177.37 |
| 90s | 401 | 5428 | 0.00 | 1.6 | 4.0 | 25 | 180.93 |
| 120s | 800 | 8183 | 0.00 | 1.4 | 4.0 | 27 | 272.77 |
| 150s | 800 | 10559 | 0.00 | 1.3 | 4.0 | 40 | 351.97 |
| 180s | 800 | 10651 | 0.00 | 1.5 | 4.0 | 44 | 355.03 |
| 210s | 800 | 10744 | 0.00 | 3.8 | 15.0 | 65 | 358.13 |
| 240s | 1199 | 13501 | 0.00 | 17.2 | 88.0 | 175 | 450.03 |
| 270s | 1200 | 15654 | 0.00 | 29.5 | 122.0 | 244 | 521.80 |
| 300s | 1200 | 15903 | 0.00 | 33.7 | 103.0 | 188 | 530.10 |
| 330s | 1200 | 15669 | 0.00 | 40.8 | 143.0 | 257 | 522.30 |
| 360s | 1600 | 17060 | 0.00 | 259.5 | 658.0 | 970 | 568.67 |
| 390s | 1600 | 17359 | 0.00 | 497.3 | 1177.0 | 1662 | 578.63 |
| 420s | 1600 | 17726 | 0.00 | 400.2 | 1625.7 | 2313 | 590.87 |
| 450s | 1615 | 16242 | 0.00 | 698.4 | 2212.0 | 3006 | 541.40 |
| 480s | 1996 | 16678 | 0.14 | 969.6 | 3150.0 | 3997 | 555.93 |
| 510s | 2000 | 21175 | 0.13 | 644.3 | 2530.0 | 3514 | 705.83 |
| 540s | 2000 | 16794 | 0.02 | 1410.2 | 2265.0 | 3113 | 559.80 |
| 570s | 2000 | 18612 | 0.63 | 1108.9 | 3659.0 | 4542 | 620.40 |
| 600s | 779 | 326 | 0.00 | 1279.1 | 3006.7 | 3040 | 10.87 |
| 630s | 100 | 1183 | 0.00 | 2.8 | 9.0 | 34 | 39.43 |
| 660s | 100 | 1311 | 0.00 | 1.7 | 4.0 | 9 | 43.70 |
| 690s | 100 | 1345 | 0.00 | 1.8 | 4.0 | 13 | 44.83 |
| 720s | 100 | 712 | 0.00 | 1.8 | 4.0 | 10 | 23.73 |

### So với ngưỡng

Ngưỡng ở `01_workload.md` mục 6: Điểm gãy là bậc đầu tiên có p95 > 800 ms hoặc error > 1%; nhóm hồi phục phải đạt ngưỡng Load.

| Tiêu chí | Thực tế | Kết luận |
|---|---|---|
| Bậc cao nhất còn đạt | Bậc 3, 1200 thread: p95 cao nhất 135 ms, 0% lỗi, 524,86 RPS | |
| Điểm gãy | Bậc 4, 1600 thread: p95 Tổng 1850 ms, 6 trên 7 label có p95 > 800 ms (chỉ `POST /api/cart` 640 ms); lỗi vẫn 0% | Gãy ở 1600 thread do thời gian phản hồi, không do lỗi |
| Error % ở mọi bậc | Cao nhất 0,26% (bậc 5); khoảng 30 giây cao nhất 0,63% (giây 570) | Không bậc nào vượt 1% |
| Cách gãy | Thời gian phản hồi tăng vọt (p95 Tổng 125 → 1850 → 3304 ms) trong khi RPS tăng chậm hơn nhiều so với số thread (525 → 571 → 629: Thread tăng 33% thì RPS tăng 9%, thread tăng tiếp 25% thì RPS tăng 10%). Không có mã 5xx; 173 lỗi "Connection reset"; backend không dừng (`monitor.csv` đo cùng PID 20916 tới 02:27:40) | Suy giảm dần, không sập |
| Hồi phục | Recovery 100 thread: p95 Tổng 5 ms, cao nhất 7 ms, 0% lỗi, 44,52 RPS (Load: p95 4 ms, 44,28 RPS) | Đạt |

### Lỗi

173 dòng lỗi (không tính dòng TX), cùng một loại:

| Label | Mã | Thông báo | Số dòng |
|---|---|---|---|
| POST /api/checkout | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset | 76 |
| GET /api/products/:id | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset | 61 |
| POST /api/cart | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset | 36 |

- Thời điểm (giây từ mẫu đầu, theo khoảng 10 giây): 480 (17), 490 (7), 510 (28), 540 (3), 580 (1), 590 (116), 600 (1). Không có lỗi trước giây 480 (tức trước khi bậc 5 bắt đầu).
- Theo thread group: Bậc 1: 43, bậc 2: 28, bậc 3: 30, bậc 4: 35, bậc 5: 37; Recovery 0.
- Không có lỗi assertion (body sai) nào và không có `HttpHostConnectException` ("Connection refused") như lần chạy hỏng 01:39 (`results/Stress_failed_run1/`).
- Mẫu lỗi xem trong `stress_view_result_tree.png`: Connect Time 0, Sent bytes 0. Giả thuyết: JMeter gửi request trên một kết nối giữ sẵn (keep-alive) mà backend đã đóng, nên request chưa đi được; chưa có bằng chứng phía backend.

### Tài nguyên

Lệnh: `python skills/performance-testing/scripts/monitor_process.py --summary results/Stress/monitor.csv`

```
- 151 lần đo, từ 2026-12-01T02:15:09 đến 2026-12-01T02:27:40 (756 giây)
- CPU (% toàn máy): Trung bình 1.1, cao nhất 3.5
- Working set (MB): Đầu 47.9, cuối 85.9, cao nhất 223.6
- Private (MB): Đầu 59.0, cuối 98.7, cao nhất 240.6
- Xu hướng Private: Trung bình 10% đầu 109.0 MB, 10% cuối 97.8 MB, chênh -11.2 MB trong 12.5 phút (-0.90 MB/phút)
```

- Theo bậc (bảng ở mục Số liệu): Ở bậc gãy (1600 thread), CPU của `node.exe` trung bình 30,0% một lõi, cao nhất 36,8%; CPU toàn máy (`sys_cpu_pct`) trung bình 6,6%. Ở bậc 2000 thread cao nhất 70,6% một lõi.
- Ảnh `stress_step5_2000.png` (Task Manager, tab Processes): `node` 1,7% CPU, 186,3 MB; Java 1.395,3 MB; cột Disk toàn máy 69%, `node` 5,3 MB/s.
- Private của backend lên xuống trong lúc chạy (cao nhất 240,6 MB ở bậc 5, 153,5 MB ở bậc 3), không tăng đều.

### Nhận xét

- Điểm gãy ở 1600 thread: Từ bậc 3 lên bậc 4, p95 Tổng tăng từ 125 ms lên 1850 ms trong khi RPS chỉ tăng từ 525 lên 571. Thông lượng trung bình theo bậc cao nhất là 629 RPS ở bậc 5 (2000 thread), lúc p95 đã quá 3 giây.
- Khi gãy, backend không trả lỗi mà xếp hàng: Request chờ lâu hơn, lỗi rất ít (0,06% cả lần chạy). Ngưỡng error ≤ 1% không bao giờ bị vượt; điểm gãy chỉ thấy được qua p95.
- CPU của `node.exe` ở bậc gãy chỉ khoảng 30% một lõi, chưa chạm 100%. Giả thuyết: Nghẽn không nằm ở CPU của tiến trình Node mà ở chỗ khác, ví dụ ghi SQLite tuần tự trên một kết nối (`01_workload.md` mục 2 đặc điểm 11) hoặc I/O đĩa (Disk 69% trong ảnh bậc 5). Chưa có bằng chứng đo riêng; để Task 2 xét.
- Hồi phục tốt: Khi tải về 100 thread, p95 về 5 ms và 0 lỗi; ngay khoảng 30 giây đầu của Recovery (từ giây 630, còn đang ramp-up) p95 đã là 9 ms.
- Percentile trong HTML report của Stress chỉ tính trên 20.000 mẫu cuối mỗi label, nên cao hơn số của cả lần chạy (p95 Tổng 3644,95 so với 2175 ms). Khi trích số vào report hoặc khi kiểm bản phân tích của AI ở Task 2, dùng số của `summarize_jtl.py`.

## Spike

Trạng thái: Sinh viên đã chốt (01/12/2026). Số liệu do AI tóm tắt bằng script.

- Plan: `test-plans/23120061_Spike_20261201.jmx` (commit `1f18cb9`, giữ nguyên ở bước `review`), tham số mặc định: Nhóm nền 50 thread (ramp-up 60 giây, chạy 480 giây); nhóm đỉnh 1950 thread (ramp-up 10 giây, chạy 70 giây từ giây 180), tổng 2000 thread ở đỉnh
- Chạy: 2026-12-01, mẫu đầu 03:11:40, mẫu cuối kết thúc 03:19:40 (480,0 giây); người chạy: 23120061; non-GUI
- Reset trước khi chạy: Bật lại backend `node server.js` lúc 03:11:13 (DB seed lại)
- Máy lúc chạy: JMeter và backend chung máy `LAPTOP-HH13KAN9`; ngoài PowerShell, Task Manager và Snipping Tool không mở ứng dụng nào khác
- Bằng chứng: `results/Spike/23120061_Spike_20261201.jtl` (129.840 dòng, 32 MB), `html/`, `jmeter.log`, `monitor.csv`, `spike_response_time_graph.png`, 5 ảnh cắt từ video (`spike_before_50.png`, `spike_peak_2000.png`, `spike_peak_errors.png`, `spike_after_50.png`, `spike_end_50.png`), video `spike_running.mp4` (10:59, không commit)
- Dữ liệu dùng: 1.875 dòng `users.csv` (nhóm nền), 37.574 dòng `users_spike.csv` (nhóm đỉnh, trên 150.000); `jmeter.log` không có "End of file" hay `OutOfMemoryError`

### Số liệu

Lệnh: `python -I skills/performance-testing/scripts/summarize_jtl.py results/Spike/23120061_Spike_20261201.jtl --compare-stats results/Spike/html/statistics.json --timeline 10`

Đối chiếu `statistics.json`: Số mẫu, số lỗi, Avg khớp; p90, p95, p99 lệch ở `POST /api/register` (39.449 mẫu), `TX W3 customer journey` (38.492 mẫu) và Total (91.348 mẫu), là các dòng có trên 20.000 mẫu. Cùng nguyên nhân như ở Stress: HTML report chỉ tính percentile trên 20.000 mẫu cuối. Số dưới đây tính trên mọi mẫu.

Cả lần chạy:

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 39449 | 30797 | 78.07 | 164.0 | 0 | 57.0 | 164.0 | 192.0 | 3520.5 | 7825 | 82.23 |
| POST /api/login | 8125 | 279 | 3.43 | 187.9 | 0 | 1.0 | 64.0 | 1821.4 | 3677.4 | 7360 | 17.03 |
| GET /api/users/me | 7786 | 102 | 1.31 | 162.5 | 0 | 1.0 | 21.0 | 1086.6 | 3529.2 | 7828 | 16.32 |
| GET /api/products/:id | 14900 | 260 | 1.74 | 123.6 | 0 | 1.0 | 12.0 | 173.9 | 3415.0 | 7375 | 31.57 |
| POST /api/cart | 7172 | 85 | 1.19 | 79.8 | 0 | 0.0 | 114.0 | 683.3 | 1359.6 | 5154 | 15.34 |
| POST /api/checkout | 7045 | 98 | 1.39 | 427.5 | 1 | 5.0 | 2367.0 | 3140.5 | 3733.9 | 6680 | 15.18 |
| GET /api/orders/:id | 6871 | 213 | 3.10 | 476.3 | 0 | 2.0 | 2729.0 | 3348.8 | 3913.0 | 7821 | 14.87 |
| Tổng | 91348 | 31834 | 34.85 | 196.6 | 0 | 5.0 | 162.0 | 1298.5 | 3609.5 | 7828 | 190.42 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX W3 customer journey | 38492 | 31834 | 82.70 | 352.9 | 0 | 87.0 | 222.0 | 2244.0 | 6632.3 | 10764 | 83.27 |

Số của cả lần chạy bị cơn lỗi ở cuối đỉnh chi phối (31.834 trên 91.348 mẫu, đều trong giây 236 tới 251), nên phân tích theo khoảng dưới đây.

Theo khoảng (giây từ mẫu đầu; không tính dòng TX; p95 theo cách "weibull" như `summarize_jtl.py`, tính bằng script tạm trên `.jtl`):

| Khoảng | Nhóm | Mẫu | Lỗi | Error % | p95 (ms) | RPS |
|---|---|---|---|---|---|---|
| 60 đến 180 (trước đỉnh) | Nền | 2672 | 0 | 0.00 | 5.0 | 22.3 |
| 180 đến 230 (đỉnh, 50 giây đầu) | Cả hai | 41195 | 0 | 0.00 | 18.0 | 823.9 |
| 180 đến 230 | Nền | 1106 | 0 | 0.00 | 16.0 | 22.1 |
| 230 đến 250 (đỉnh, 20 giây cuối) | Cả hai | 38409 | 28554 | 74.34 | 3261.0 | 1920.5 |
| 230 đến 250 | Nền | 449 | 172 | 38.31 | 3464.5 | 22.4 |
| 250 đến 280 (30 giây đầu sau đỉnh) | Cả hai | 3908 | 3280 | 83.93 | 175.0 | 130.3 |
| 250 đến 280 | Nền | 1070 | 453 | 42.34 | 99.8 | 35.7 |
| 280 đến 310 (30 giây tiếp) | Nền | 675 | 0 | 0.00 | 9.0 | 22.5 |
| 310 đến 450 | Nền | 3113 | 0 | 0.00 | 8.0 | 22.2 |
| 450 đến 480 | Nền | 656 | 0 | 0.00 | 4.0 | 21.9 |

Theo thời gian, quanh đỉnh (lệnh đầu tiên, khoảng 10 giây):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 160s | 50 | 227 | 0.00 | 1.9 | 5.0 | 9 | 22.70 |
| 170s | 105 | 280 | 0.00 | 2.1 | 5.0 | 10 | 28.00 |
| 180s | 2000 | 6695 | 0.00 | 2.5 | 5.0 | 83 | 669.50 |
| 190s | 2000 | 7215 | 0.00 | 2.0 | 8.0 | 62 | 721.50 |
| 200s | 2000 | 10137 | 0.00 | 6.7 | 27.0 | 111 | 1013.70 |
| 210s | 2000 | 7959 | 0.00 | 3.8 | 15.0 | 85 | 795.90 |
| 220s | 2000 | 9328 | 0.00 | 4.5 | 18.0 | 106 | 932.80 |
| 230s | 2000 | 6867 | 0.13 | 779.9 | 2982.4 | 3868 | 686.70 |
| 240s | 2000 | 32379 | 91.29 | 379.2 | 3291.0 | 7828 | 3237.90 |
| 250s | 1296 | 2444 | 92.68 | 54.7 | 94.0 | 2154 | 244.40 |
| 260s | 50 | 230 | 0.00 | 5.9 | 26.0 | 43 | 23.00 |
| 270s | 50 | 212 | 0.00 | 4.1 | 18.3 | 45 | 21.20 |
| 280s | 50 | 233 | 0.00 | 3.0 | 9.0 | 14 | 23.30 |
| 290s | 50 | 211 | 0.00 | 2.3 | 9.0 | 14 | 21.10 |
| 300s | 50 | 231 | 0.00 | 2.9 | 8.0 | 15 | 23.10 |

Các khoảng 10 giây từ 310 tới 440 có p95 từ 7,9 đến 9 ms, 0 lỗi; từ 450 về 4 đến 4,4 ms.

### So với ngưỡng

Ngưỡng ở `01_workload.md` mục 6 (Spike) và CH-workload-06a.

| Tiêu chí | Thực tế | Kết luận |
|---|---|---|
| p95 ≤ 800 ms trước đỉnh | 5 ms (giây 60 đến 180) | Đạt |
| Error ≤ 1% ngoài khoảng đỉnh | Trước đỉnh 0%. Cơn lỗi kéo dài 1,2 giây quá mốc kết thúc đỉnh (giây 250): Nhóm nền 453 lỗi trong khoảng 250 đến 280 (42,34%); từ giây 251,2 về sau 0% | Không đạt, chỉ do 1,2 giây đuôi của cơn lỗi |
| Không có lỗi phía kết nối trong đỉnh | 28.554 lỗi trong giây 230 đến 250, gần hết là `HttpHostConnectException` ("Connection refused") | Không đạt |
| Hồi phục (CH-workload-06a): Trong 60 giây sau đỉnh, p95 mỗi khoảng 30 giây ≤ 1,2 × p95 trước đỉnh = 6 ms | 250 đến 280: 175 ms (cả hai nhóm), 99,8 ms (nền); 280 đến 310: 9 ms | Không đạt. p95 về ≤ 6 ms từ khoảng giây 450, tức khoảng 200 giây sau đỉnh |

### Lỗi

| Nhóm | Loại | Số dòng |
|---|---|---|
| Spike peak | `HttpHostConnectException` ("Connection refused") | 31.147 |
| Spike base | `HttpHostConnectException` ("Connection refused") | 624 |
| Spike peak | `SocketException` ("Connection reset") | 62 |
| Spike base | `SocketException` ("Connection reset") | 1 |

- Mọi lỗi nằm trong giây 236 đến 251,2. Theo khoảng 2 giây: 236 (2), 238 (7), 240 (21), 242 (1.387), 244 (8.905), 246 (8.812), 248 (9.420), 250 (3.280).
- Không có lỗi assertion (body sai), không có mã 5xx.
- `POST /api/register` có 30.797 lỗi vì request lỗi bỏ phần còn lại của vòng (`startnextloop`) và vòng mới bắt đầu bằng đăng ký, không qua think-time: Lúc cơn lỗi, số request vọt lên: Giây 230 đến 250 trung bình 1.920,5 RPS, riêng giây 240 đến 250 là 3.237,9 RPS.

### Tài nguyên

Lệnh: `python skills/performance-testing/scripts/monitor_process.py --summary results/Spike/monitor.csv`

```
- 110 lần đo, từ 2026-12-01T03:11:35 đến 2026-12-01T03:20:40 (551 giây)
- CPU (% toàn máy): Trung bình 0.3, cao nhất 3.1
- Working set (MB): Đầu 47.6, cuối 66.5, cao nhất 207.2
- Private (MB): Đầu 58.8, cuối 75.8, cao nhất 228.7
- Xu hướng Private: Trung bình 10% đầu 61.6 MB, 10% cuối 75.8 MB, chênh +14.2 MB trong 9.1 phút (+1.56 MB/phút)
```

Đọc thêm từng dòng của `monitor.csv` (PID 31608, khớp `node` trong ảnh Task Manager), giây tính từ mẫu đầu:

| Giây | CPU `node.exe` một lõi (%) | Handle | CPU toàn máy (%) | Private (MB) |
|---|---|---|---|---|
| 179 | 2,5 | 266 | 2,7 | 73,0 |
| 189 | 54,2 | 2.216 | 13,5 | 150,4 |
| 204 | 62,2 | 2.217 | 12,9 | 155,3 |
| 234 | 37,5 | 2.216 | 7,8 | 223,9 |
| 239 | 26,5 | 2.211 | 7,1 | 226,9 |
| 244 | 23,4 | 2.077 | 21,7 | 228,7 |
| 249 | 29,9 | 952 | 63,5 | 227,2 |
| 254 | 11,9 | 266 | 14,0 | 223,9 |
| 319 | 2,2 | 266 | 2,9 | 83,9 |

### Nhận xét

- Trong 50 giây đầu của đỉnh, hệ thống trả 670 đến 1.010 request mỗi giây với p95 không quá 27 ms, cao hơn mức ổn định tối đa của Stress (khoảng 524 RPS ở 1200 thread). Giả thuyết: Lúc này các thread đỉnh mới đi những bước đầu của vòng (đăng ký, đăng nhập, xem hồ sơ) và bị think-time dàn ra; chưa đủ dữ kiện để coi đây là năng lực thật.
- Từ khoảng giây 230 hệ thống sụp: p95 lên khoảng 3 giây (giây 230 đến 240, lỗi 0,13%), rồi từ giây 242 lỗi "Connection refused" dồn dập. Cùng lúc, số handle của `node.exe` giảm từ 2.211 xuống 952, tức nhiều kết nối bị đóng cùng lúc; CPU của `node.exe` chỉ 23 đến 30% một lõi. Giả thuyết: Khi response chậm, kết nối giữ sẵn (keep-alive) bị backend đóng, JMeter mở lại kết nối ồ ạt, hàng đợi kết nối của backend đầy nên từ chối; thread lỗi quay vòng không nghỉ nên thành cơn thử lại liên tục (CPU toàn máy 63,5% ở giây 249). Chưa có bằng chứng phía backend; để Task 2 xét.
- Người dùng nền cũng bị ảnh hưởng: 624 lỗi "Connection refused" và p95 3,5 giây ở nhóm nền trong 20 giây cuối của đỉnh.
- So với Stress: Bậc 2000 thread của Stress (tăng dần, ramp-up 30 giây) chỉ có 173 lỗi "Connection reset". Cùng 2000 thread nhưng dồn trong 10 giây thì có hơn 31.000 lỗi từ chối kết nối.
- Hồi phục: Lỗi hết 1,2 giây sau khi nhóm đỉnh dừng; từ giây 280 nhóm nền có p95 9 ms (trước đỉnh 5 ms), từ giây 450 về 4 ms. Theo từng label của nhóm nền, p95 sau đỉnh (giây 280 đến 450) không cao hơn trước đỉnh (ví dụ `POST /api/checkout` 11 ms so với 18,5 ms); p95 tổng tăng từ 5 lên 8 đến 9 ms là do phân bố pha trộn giữa các label. Tiêu chí 1,2 lần p95 trước đỉnh (6 ms) là con số AI đề xuất (CH-workload-06); ở mức vài mili giây, tiêu chí này rất chặt.

## Soak

Trạng thái: Sinh viên đã chốt (01/12/2026). Số liệu do AI tóm tắt bằng script.

- Plan: `test-plans/23120061_Load_20261130.jmx` (commit `9c0ed1e`, D1), chạy với `-Jthreads=960 -Jrampup=120 -Jduration=720` (`jmeter.log` ghi đủ ba thuộc tính): Ramp-up 120 giây, giữ 600 giây (10 phút)
- Thời lượng giữ: 10 phút theo checklist của AI, áp quy tắc "trên khoảng 900 thread thì giữ 10 phút" ở `01_workload.md` mục 5 mà không tính lại với cỡ `.jtl` đo thật. Tính lại (mục Ngưỡng endurance bên dưới) thì giữ 15 phút vẫn dưới 100 MB. 10 phút vẫn nằm trong khoảng 10 đến 15 phút đề yêu cầu
- Chạy: 2026-12-01, mẫu đầu 10:03:23, mẫu cuối kết thúc 10:15:24 (720,3 giây); người chạy: 23120061; non-GUI; không quay video (`WORKFLOW.md` mục 1.3 chỉ bắt buộc cho Load, Stress, Spike)
- Reset trước khi chạy: Bật lại backend `node server.js` lúc 10:03:08 (DB seed lại)
- Bằng chứng: `results/Soak/23120061_Load_20261130.jtl` (315.609 dòng, 42,7 MB), `html/`, `jmeter.log`, `monitor.csv`, `soak_min03_960.png`, `soak_min07_960.png`, `soak_min11_960.png` (JMeter cùng Task Manager ở mốc 3:36, 7:06, 11:36), `soak_aggregate_report.png`. Bốn ảnh do sinh viên chụp, AI đổi tên theo yêu cầu (tên cũ dạng `Screenshot 2026-12-01 100720.png`), MD5 không đổi
- Dữ liệu dùng: 35.557 dòng `users.csv`; `jmeter.log` không có ERROR, "End of file" hay `OutOfMemoryError`

### Số liệu

Lệnh: `python -I skills/performance-testing/scripts/summarize_jtl.py results/Soak/23120061_Load_20261130.jtl --compare-stats results/Soak/html/statistics.json --timeline 60`

Đối chiếu `statistics.json`: Số mẫu, số lỗi, Avg khớp; p90, p95, p99 lệch ở mọi label vì mọi label có trên 20.000 mẫu (cùng nguyên nhân như Stress). Số dưới đây tính trên mọi mẫu.

Cả lần chạy:

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 35557 | 0 | 0.00 | 10.6 | 1 | 6.0 | 24.0 | 34.0 | 64.0 | 150 | 49.38 |
| POST /api/login | 35461 | 0 | 0.00 | 8.4 | 0 | 3.0 | 22.0 | 33.0 | 68.0 | 160 | 49.39 |
| GET /api/users/me | 35461 | 0 | 0.00 | 6.6 | 0 | 1.0 | 20.0 | 30.0 | 60.0 | 154 | 49.39 |
| GET /api/products/:id | 70327 | 0 | 0.00 | 7.3 | 0 | 2.0 | 21.0 | 31.0 | 63.0 | 150 | 98.37 |
| POST /api/cart | 34898 | 0 | 0.00 | 2.4 | 0 | 1.0 | 7.0 | 12.0 | 26.0 | 82 | 49.28 |
| POST /api/checkout | 34711 | 0 | 0.00 | 12.5 | 1 | 8.0 | 27.0 | 38.0 | 73.0 | 156 | 49.19 |
| GET /api/orders/:id | 34597 | 0 | 0.00 | 7.5 | 0 | 2.0 | 21.0 | 31.0 | 65.0 | 142 | 49.10 |
| Tổng | 281012 | 0 | 0.00 | 7.8 | 0 | 3.0 | 21.0 | 31.0 | 62.0 | 160 | 390.25 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX W3 customer journey | 34597 | 0 | 0.00 | 61.7 | 4 | 54.0 | 123.0 | 149.0 | 213.0 | 379 | 48.92 |

Dòng TOTAL trong `soak_aggregate_report.png` (315.609 mẫu) cộng cả 34.597 dòng TX, như ở Load.

5 phút đầu và 5 phút cuối của pha giữ: Lọc dòng có `timeStamp` trong giây 120 đến 420 và 420 đến 720 ra bản sao ngoài `results/`, chạy `summarize_jtl.py <bản sao> --timeline 0`.

| Label | p95 5 phút đầu (ms) | p95 5 phút cuối (ms) | Thay đổi |
|---|---|---|---|
| POST /api/register | 34.0 | 37.0 | +8,8% |
| POST /api/login | 32.0 | 36.0 | +12,5% |
| GET /api/users/me | 29.0 | 33.0 | +13,8% |
| GET /api/products/:id | 30.0 | 35.0 | +16,7% |
| POST /api/cart | 12.0 | 13.0 | +8,3% |
| POST /api/checkout | 38.0 | 40.0 | +5,3% |
| GET /api/orders/:id | 30.0 | 34.0 | +13,3% |
| Tổng | 30.0 | 34.0 | +13,3% |

Tổng của hai nửa: 127.547 và 127.404 mẫu, 0 lỗi cả hai, RPS 425,15 và 424,68; p50 2 và 6 ms; Avg 7,5 và 9,5 ms. Cả pha giữ (giây 120 đến 720): 254.951 mẫu, 0 lỗi, 424,92 RPS, p95 Tổng 32 ms, p95 cao nhất 39 ms (`POST /api/checkout`).

Theo thời gian (lệnh đầu tiên, khoảng 60 giây):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 0s | 483 | 6699 | 0.00 | 1.5 | 4.0 | 150 | 111.65 |
| 60s | 960 | 19397 | 0.00 | 1.5 | 4.0 | 78 | 323.28 |
| 120s | 960 | 25570 | 0.00 | 4.8 | 23.0 | 135 | 426.17 |
| 180s | 960 | 25320 | 0.00 | 11.1 | 41.0 | 145 | 422.00 |
| 240s | 960 | 25453 | 0.00 | 5.3 | 24.0 | 113 | 424.22 |
| 300s | 960 | 25701 | 0.00 | 5.7 | 24.0 | 125 | 428.35 |
| 360s | 960 | 25489 | 0.00 | 10.5 | 38.0 | 160 | 424.82 |
| 420s | 960 | 25418 | 0.00 | 8.2 | 29.0 | 111 | 423.63 |
| 480s | 960 | 25573 | 0.00 | 5.8 | 22.0 | 156 | 426.22 |
| 540s | 960 | 25507 | 0.00 | 10.1 | 32.0 | 135 | 425.12 |
| 600s | 960 | 25435 | 0.00 | 11.9 | 41.0 | 153 | 423.92 |
| 660s | 960 | 25436 | 0.00 | 11.3 | 39.0 | 147 | 423.93 |
| 720s | 11 | 14 | 0.00 | 3.0 | 8.0 | 8 | 0.23 |

### So với ngưỡng

Ngưỡng ở `01_workload.md` mục 6 (Soak).

| Tiêu chí | Ngưỡng | Thực tế | Kết luận |
|---|---|---|---|
| p95 mỗi label | ≤ 800 ms | Cao nhất 39 ms trong pha giữ | Đạt |
| Error % | ≤ 1% | 0% (0 trên 281.012) | Đạt |
| p95 5 phút cuối so với 5 phút đầu | Không cao hơn quá 20% | Tổng +13,3%; label tăng nhiều nhất +16,7% (`GET /api/products/:id`) | Đạt |
| RAM lớn nhất, xu hướng | Báo số | Private cao nhất 219,6 MB; xu hướng +0,73 MB/phút trong pha giữ (mục Tài nguyên) | Báo số |

### Tài nguyên

Lệnh: `python skills/performance-testing/scripts/monitor_process.py --summary results/Soak/monitor.csv`

```
- 167 lần đo, từ 2026-12-01T10:03:21 đến 2026-12-01T10:17:12 (836 giây)
- CPU (% toàn máy): Trung bình 1.1, cao nhất 2.2
- Working set (MB): Đầu 49.1, cuối 67.1, cao nhất 180.8
- Private (MB): Đầu 60.5, cuối 81.6, cao nhất 219.6
- Xu hướng Private: Trung bình 10% đầu 102.3 MB, 10% cuối 147.3 MB, chênh +45.0 MB trong 13.8 phút (+3.25 MB/phút)
```

Dòng "Xu hướng Private" của script so 10% đầu (gồm cả lúc chưa có tải) với 10% cuối, nên không dùng làm xu hướng của pha giữ. Đọc từng dòng `monitor.csv` (PID 33368, khớp `node` trong ảnh), 120 lần đo trong pha giữ (giây 120 đến 720):

- Private dao động răng cưa từ 91,8 đến 219,6 MB: Khoảng 148 MB (giây 184 đến 304), lên 218 MB (giây 364 đến 424), rơi về 118 MB (giây 484), lên lại khoảng 157 MB (giây 604 đến 724).
- Hồi quy tuyến tính trên pha giữ: Private +0,73 MB/phút, Working set +0,54 MB/phút. Trung bình 5 phút cuối thấp hơn 5 phút đầu (Private 141,8 so với 163,9 MB; Working set 118,5 so với 135,4 MB).
- CPU của `node.exe` một lõi: Trung bình 22,9% (5 phút đầu) và 29,9% (5 phút cuối), cao nhất 43,8%. CPU toàn máy trung bình 4,2% và 4,6%.
- Ảnh Task Manager: `node` 93,6 MB (mốc 3:36), 47,3 MB (7:06), 98,4 MB (11:36).

### Nhận xét

- Ở 960 thread, hệ thống giữ khoảng 425 RPS suốt 10 phút, 0 lỗi, p95 Tổng 30 đến 34 ms. Mức này nằm dưới điểm gãy của Stress (1600 thread) và dưới bậc còn đạt (1200 thread, 524 RPS).
- Có dấu hiệu chậm dần nhẹ. Giữa hai nửa pha giữ, p50 Tổng tăng từ 2 lên 6 ms, Avg từ 7,5 lên 9,5 ms, CPU của `node.exe` từ 22,9% lên 29,9% một lõi, trong khi RPS không đổi. Mức tăng p95 (+13,3%) vẫn dưới ngưỡng 20%. Giả thuyết: Bảng `users` không có index lớn thêm khoảng 35.000 dòng trong lần chạy, nên mỗi lần đăng nhập quét lâu hơn (`01_workload.md` mục 2 đặc điểm 2); chưa có bằng chứng đo riêng, để Task 2 xét.
- RAM không tăng đều trong 10 phút: Dao động răng cưa, nửa sau thấp hơn nửa trước. Giả thuyết: Heap của V8 nới ra rồi thu gom rác. Giỏ hàng trong RAM (đặc điểm 6) có tích lũy nhưng chưa thấy được trong 10 phút ở cỡ dữ liệu này.

## Ngưỡng endurance

Từ Stress và Soak:

| Chỉ số | Giá trị | Lấy từ |
|---|---|---|
| RPS ổn định tối đa (ngắn hạn) | 524,86 RPS | Stress bậc 3 (1200 thread), giây 270 đến 360: 47.237 mẫu / 90 giây |
| p95 tại mức đó | 125 ms (Tổng), cao nhất 135 ms (`POST /api/checkout`) | Như trên |
| Error % tại mức đó | 0% | Như trên |
| RPS giữ được lâu (Soak) | 424,92 RPS trong 10 phút, 960 thread | Soak, giây 120 đến 720, `summarize_jtl.py` trên bản lọc |
| p95 khi giữ lâu | 32 ms (Tổng), cao nhất 39 ms; 5 phút cuối 34 ms | Như trên |
| Error % khi giữ lâu | 0% | Như trên |
| Điểm gãy | 1600 thread, khoảng 560 RPS, p95 Tổng 1850 ms | Stress bậc 4 |
| Trần bộ nhớ (Private MB) | 240,6 MB (Stress bậc 5); 219,6 MB (Soak) | `results/Stress/monitor.csv`, `results/Soak/monitor.csv` |
| Xu hướng bộ nhớ khi soak | +0,73 MB/phút (hồi quy tuyến tính trên pha giữ, dao động 91,8 đến 219,6 MB) | `results/Soak/monitor.csv` |

Mức Soak theo CH-workload-07a: 80% của 1200 = 960 thread. Mức khoảng 900 thread ở `01_workload.md` mục 5 tính theo 250 byte mỗi dòng `.jtl`; thực đo ở Load và Stress khoảng 139 byte mỗi dòng (Stress: 41.436.503 byte / 298.938 dòng). Với 960 thread giữ 15 phút (`duration` 1020): Khoảng 960 × 960 giây × 0,443 ≈ 408.000 request, cộng 1/8 dòng TX ≈ 459.000 dòng, khoảng 64 MB, dưới 100 MB; khoảng 51.000 tài khoản, dưới 200.000 dòng `users.csv`. Vậy giữ đủ 15 phút được; chốt ở bước chạy Soak. Lần chạy Soak thực tế giữ 10 phút (`duration` 720), xem mục Soak: Cỡ `.jtl` đo được 42,7 MB.
