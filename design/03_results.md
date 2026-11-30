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

## Ngưỡng endurance

Chưa có: Cần kết quả Stress (bậc cao nhất còn đạt) và Soak.
