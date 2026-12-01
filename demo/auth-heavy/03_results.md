# Demo nhóm auth-heavy của W3: Kết quả chạy chính thức

## DemoAuth

Trạng thái: Sinh viên đã chốt (01/12/2026). Số liệu do AI tóm tắt bằng script (2026-12-01 16:09).

- Plan: `demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx` (bản AI giữ nguyên sau review, commit `4155a19`), tham số mặc định: 100 thread, ramp-up 60 giây, `duration` 240 giây
- Chạy: 2026-12-01, mẫu đầu 16:01:06, mẫu cuối kết thúc 16:05:06 (240,0 giây); người chạy: 23120061; non-GUI (D2)
- Reset trước khi chạy: `Stop-Process -Id 29852` (backend cũ, còn 12 tài khoản của lần chạy thử), bật lại `node server.js` lúc 16:00:37 (DB seed lại, PID mới 31324); kiểm `GET /api/products` trả 5 sản phẩm. Bằng chứng: Cửa sổ PowerShell 1 và 2 trong `demoauth_running_taskmanager.png`
- Máy lúc chạy: JMeter và backend chung máy `LAPTOP-HH13KAN9`. Ứng dụng còn mở theo ảnh Task Manager: Visual Studio Code (khoảng 1,1 GB), Snipping Tool, File Explorer, Google Drive, OneDrive, Bitwarden, Power Automate, Tailscale, Lenovo Vantage, NVIDIA Container. RAM toàn máy dùng 73,6% đến 79,2% (`monitor.csv`, cột `sys_mem_pct`)
- Bằng chứng: `demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl` (15.406 dòng, 2,0 MB), `html/`, `jmeter.log`, `monitor.csv`, `demoauth_running_taskmanager.png` (JMeter ở giây 154 cùng Task Manager tab Processes, `Node` PID 31324, Java PID 11008), `demoauth_aggregate_graph.png` (Aggregate Graph nạp `.jtl`, bảng và biểu đồ); video quay chung với video demo skill, chưa có trong thư mục

### Số liệu

Lệnh: `python -I .claude/skills/performance-testing/scripts/summarize_jtl.py demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl --compare-stats demo/auth-heavy/results/DemoAuth/html/statistics.json --timeline 30`; đối chiếu `statistics.json`: Khớp hết.

Cả lần chạy (gồm ramp-up):

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 3882 | 0 | 0.00 | 3.8 | 2 | 3.0 | 5.0 | 6.0 | 16.3 | 129 | 16.19 |
| POST /api/login | 3842 | 0 | 0.00 | 1.2 | 0 | 1.0 | 2.0 | 2.0 | 4.6 | 22 | 16.22 |
| GET /api/users/me | 3841 | 0 | 0.00 | 0.7 | 0 | 1.0 | 1.0 | 2.0 | 3.0 | 19 | 16.23 |
| Tổng | 11565 | 0 | 0.00 | 1.9 | 0 | 1.0 | 4.0 | 5.0 | 8.0 | 129 | 48.21 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX DemoAuth journey | 3841 | 0 | 0.00 | 5.7 | 2 | 5.0 | 8.0 | 9.0 | 20.0 | 137 | 16.09 |

Pha giữ ổn định (bỏ 60 giây ramp-up, như W3 CH-workload-08): Lọc các dòng có `timeStamp` từ mẫu đầu + 60.000 ms ra một bản sao ngoài `results/` (13.038 trên 15.406 dòng), rồi chạy cùng lệnh `summarize_jtl.py <bản sao> --timeline 0`:

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/login | 3266 | 0 | 0.00 | 1.2 | 0 | 1.0 | 2.0 | 2.0 | 4.0 | 22 | 18.15 |
| GET /api/users/me | 3265 | 0 | 0.00 | 0.7 | 0 | 1.0 | 1.0 | 1.0 | 3.0 | 19 | 18.15 |
| POST /api/register | 3274 | 0 | 0.00 | 3.7 | 2 | 3.0 | 5.0 | 6.0 | 16.0 | 26 | 18.20 |
| Tổng | 9805 | 0 | 0.00 | 1.8 | 0 | 1.0 | 4.0 | 5.0 | 8.0 | 26 | 54.48 |

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TX DemoAuth journey | 3233 | 0 | 0.00 | 5.5 | 2 | 5.0 | 8.0 | 9.0 | 20.0 | 32 | 18.10 |

Theo thời gian (lệnh đầu tiên, khoảng 30 giây):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 0s | 51 | 470 | 0.00 | 3.2 | 7.0 | 129 | 15.67 |
| 30s | 100 | 1301 | 0.00 | 1.9 | 5.0 | 12 | 43.37 |
| 60s | 100 | 1643 | 0.00 | 1.9 | 5.0 | 16 | 54.77 |
| 90s | 100 | 1623 | 0.00 | 1.8 | 5.0 | 13 | 54.10 |
| 120s | 100 | 1611 | 0.00 | 1.8 | 4.0 | 14 | 53.70 |
| 150s | 100 | 1620 | 0.00 | 2.2 | 6.0 | 26 | 54.00 |
| 180s | 100 | 1659 | 0.00 | 1.7 | 4.0 | 12 | 55.30 |
| 210s | 100 | 1638 | 0.00 | 1.8 | 5.0 | 16 | 54.60 |

Riêng `POST /api/login` theo khoảng 30 giây (lọc label ra bản sao ngoài `results/`, chạy `summarize_jtl.py <bản sao> --timeline 30`), để xem login có chậm dần khi bảng `users` lớn lên không (`01_workload.md` mục 10):

| Label | Thread | Mẫu | Error % | Avg | p95 | Max | RPS |
|---|---|---|---|---|---|---|---|
| 0s | 56 | 184 | 0.00 | 1.7 | 3.0 | 6 | 6.13 |
| 30s | 100 | 444 | 0.00 | 1.2 | 2.7 | 6 | 14.80 |
| 60s | 100 | 548 | 0.00 | 1.2 | 2.0 | 15 | 18.27 |
| 90s | 100 | 543 | 0.00 | 1.1 | 2.0 | 5 | 18.10 |
| 120s | 100 | 543 | 0.00 | 1.2 | 2.0 | 22 | 18.10 |
| 150s | 100 | 541 | 0.00 | 1.2 | 2.0 | 16 | 18.03 |
| 180s | 100 | 552 | 0.00 | 1.1 | 2.0 | 6 | 18.40 |
| 210s | 100 | 487 | 0.00 | 1.2 | 2.0 | 9 | 16.23 |

Dòng TOTAL trong ảnh Aggregate Graph (`demoauth_aggregate_graph.png`) là 15.406 mẫu, p95 7 ms, khác dòng Tổng ở trên (11.565 mẫu, p95 5 ms): Listener trong GUI cộng cả 3.841 dòng TX vào TOTAL (`02_review.md` mục DemoAuth). Các dòng theo label trong ảnh khớp bảng cả lần chạy (ví dụ `POST /api/register` 3.882 mẫu, p95 6 ms). Khi trích số dùng dòng Tổng của HTML report.

### So với ngưỡng

Ngưỡng ở `01_workload.md` mục 6, so trên pha giữ ổn định (giây 60 tới 240).

| Tiêu chí | Ngưỡng | Thực tế | Kết luận |
|---|---|---|---|
| p95 mỗi label | ≤ 800 ms | Cao nhất 6 ms (`POST /api/register`); cả lần chạy cao nhất cũng 6 ms | Đạt |
| Error % | ≤ 1% | 0,00% (0 trên 9.805 mẫu; cả lần chạy 0 trên 11.565) | Đạt |
| Backend không dừng | Không dừng | `monitor.csv` đo liên tục cùng PID 31324 tới 16:05:08, sau mẫu cuối | Đạt |
| Khóa tài khoản | Không có 403 ở `POST /api/login` | Không có mẫu lỗi nào; DB sau khi chạy: 0 tài khoản có `login_attempts` > 0 hoặc `locked_until` khác trống | Đạt |

So với ước tính ở `01_workload.md` mục 5:

| Chỉ số | Ước tính | Thực tế |
|---|---|---|
| RPS pha giữ | khoảng 54,5 | 54,48 |
| Register mỗi giây pha giữ | khoảng 18,2 | 18,20 |
| Số mẫu (không gồm TX) | khoảng 11.450 | 11.565 |
| Dòng TX | khoảng 3.720 | 3.841 |
| Tài khoản mới (số lần `POST /api/register`) | khoảng 3.820 | 3.882 |
| Cỡ `.jtl` | khoảng 3,8 MB (250 byte mỗi dòng), khoảng 2 MB (133 byte) | 2.131.206 byte, khoảng 2,0 MB (khoảng 138 byte mỗi dòng, gồm cả dòng TX) |

### Lỗi

Không có mẫu lỗi nào (`success` = `false`: 0 dòng, kể cả 3.841 dòng TX). `jmeter.log` không có ERROR, Exception hay "End of file".

- Vòng dở dang: 3.882 lần register, 3.841 dòng TX hoàn tất, chênh 41. Vòng bị cắt khi hết `duration` không sinh dòng TX (`02_review.md` mục DemoAuth). Không tính là lỗi.
- Dòng CSV đã đọc: DB có 3.882 tài khoản `dau` nhưng email lớn nhất là `dau003941`, tức đã đọc 3.941 dòng (dư 59 so với số lần register, dùng 19,7% file 20.000 dòng). Cùng hiện tượng với lần chạy thử (`02_review.md` mục DemoAuth); nguyên nhân vẫn là giả thuyết.

### Tài nguyên

Lệnh: `python .claude/skills/performance-testing/scripts/monitor_process.py --summary demo/auth-heavy/results/DemoAuth/monitor.csv`

```
- 51 lần đo, từ 2026-12-01T16:00:57 đến 2026-12-01T16:05:08 (255 giây)
- CPU (% toàn máy): Trung bình 0.2, cao nhất 0.4
- Working set (MB): Đầu 47.8, cuối 117.6, cao nhất 118.2
- Private (MB): Đầu 58.6, cuối 142.5, cao nhất 142.9
- Xu hướng Private: Trung bình 10% đầu 59.7 MB, 10% cuối 142.4 MB, chênh +82.7 MB trong 4.2 phút (+19.83 MB/phút)
```

Đọc thêm từng dòng của `monitor.csv`:

- Một tiến trình duy nhất (PID 31324), khớp PID của `Node` trong ảnh Task Manager.
- Trong pha giữ (16:02:06 tới 16:05:06, 36 lần đo): CPU của `node.exe` theo một lõi (`cpu_pct_one_core`) trung bình 5,1%, cao nhất 8,8%; CPU toàn máy (`sys_cpu_pct`) trung bình 4,3%, cao nhất 12,4%.
- Private MB tăng theo bậc: 62,5 MB (16:01:22), 99,0 MB (16:02:23), 138,1 MB (16:02:53), 141,7 MB (16:03:53), giữ quanh 142,4 đến 142,9 MB tới hết. Mức "+19,83 MB/phút" so 10% đầu (trước khi có tải) với 10% cuối, nên không phải tốc độ tăng đều: Từ 16:03:53 tới 16:05:08 Private chỉ đổi từ 141,7 lên 142,5 MB.

### Nhận xét

- Ở 100 thread (54,48 RPS pha giữ, 18,2 lần register mỗi giây), mọi label có p95 từ 1 tới 6 ms, không có lỗi. Ngưỡng đạt với khoảng cách rất xa (6 ms so với 800 ms).
- Số đo khớp ước tính ở `01_workload.md` mục 5 (RPS pha giữ 54,48 so với 54,5), nên think-time và mô hình đóng đúng như thiết kế.
- So với Load W3 (pha giữ, `design/03_results.md`): Số lần register mỗi giây gấp khoảng 3,3 lần (18,20 so với 5,53), nhưng p95 gần như không đổi: `POST /api/register` 6 ms so với 5 ms, `POST /api/login` 2 ms so với 2 ms, `GET /api/users/me` 1 ms so với 1 ms.
- Login không chậm dần trong pha giữ: p95 mỗi khoảng 30 giây đều 2 ms, dù bảng `users` tăng từ 2 lên khoảng 3.884 dòng (đặc điểm 2 của `01_workload.md`). Giả thuyết: Ở cỡ bảng này, quét toàn bảng vẫn dưới 1 ms; Stress W3 (khoảng 34.500 dòng) mới là chỗ xem ảnh hưởng của cỡ bảng.
- `POST /api/register` chậm nhất trong 3 label (p95 6 ms, p99 16 ms). Giả thuyết: Do INSERT vào SQLite, như nhận xét ở Load W3; chưa có bằng chứng đo riêng.
- Max 129 ms của `POST /api/register` nằm ở khoảng 0s (pha ramp-up); trong pha giữ Max của mọi label không quá 26 ms.
- Backend dùng dưới 9% một lõi CPU; RAM của backend dừng quanh 142 MB Private sau khoảng 2 phút. Ở mức tải này chưa thấy dấu hiệu nghẽn.
- Giới hạn: Chạy chung máy với JMeter (Java 759,6 MB trong ảnh `demoauth_running_taskmanager.png`) và VS Code; RAM toàn máy dùng tới 79,2%. Lần chạy chỉ 240 giây, ngắn hơn Load W3 (420 giây).

Demo chỉ có kịch bản Load, nên không có mục ngưỡng endurance.
