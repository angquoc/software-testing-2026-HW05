# W3 Khách mới đăng ký rồi mua: Phân tích log JMeter (bản AI)

- Bước: `analyze` (Task 2)
- Thời gian tạo: 2026-12-01 10:42 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`); Python 3.12 (pandas, numpy) qua script tự viết ở mục "File"
- Căn cứ:
  - Log: `results/Load/23120061_Load_20261130.jtl`, `results/Stress/23120061_Stress_20261130.jtl`, `results/Spike/23120061_Spike_20261201.jtl`, `results/Soak/23120061_Load_20261130.jtl`, `results/Stress_failed_run1/23120061_Stress_20261130.jtl`; `monitor.csv` và `jmeter.log` của cả năm thư mục.
  - Thiết kế: `design/01_workload.md` (tham số, ngưỡng mục 6); plan đã review `test-plans/23120061_Load_20261130.jmx`, `23120061_Stress_20261130.jmx`, `23120061_Spike_20261201.jmx` (thread group, timer, `on_sample_error`, keep-alive).
  - Mã backend `eshop-sut/backend/server.js`, `database.js` (commit `85af3ba`): Chỉ đọc sau khi đã có số liệu và giả thuyết từ log, dùng ở mục 7 (đối chiếu nguyên nhân) và mục 8 (đề xuất tối ưu), theo D3 trong `WORKFLOW.md`.
  - Cấu hình mặc định của công cụ, đọc bằng lệnh: `C:\tools\apache-jmeter-5.6.3\bin\jmeter.properties` (dòng 104, 445); `node -e` in `keepAliveTimeout` mặc định của Node 24.11.0.
  - Không đọc: `design/03_results.md`, `design/02_review.md`, `statistics.json`, trang HTML report, output của `summarize_jtl.py`.
- Đã sửa trước khi giao: Không

## Giả định

- GĐ-01: Mốc 0 của mỗi lần chạy là `timeStamp` nhỏ nhất trong `.jtl` (muộn hơn dòng "Starting ... threads" trong `jmeter.log` khoảng 0,1 giây). Các cửa sổ thời gian (pha giữ, bậc Stress, đỉnh Spike) tính theo mốc này và theo tham số trong plan và `jmeter.log`.
- GĐ-02: Tham số thật của lần chạy lấy từ `jmeter.log` và giá trị mặc định trong plan, không từ `01_workload.md` (đã đổi sau bước `review`): Stress `step_threads=400` (400, 800, 1200, 1600, 2000 rồi 100); Spike nền 50, đỉnh thêm 1950 (mặc định `spike_threads` của plan); Soak `threads=960`, `rampup=120`, `duration=720` (giữ 600 giây).
- GĐ-03: Percentile tính bằng `numpy.percentile` mặc định (nội suy tuyến tính). Cách này có thể lệch vài ms so với cách JMeter tính trong HTML report.
- GĐ-04: "Đủ tải" của mỗi bậc Stress là đoạn sau 30 giây ramp-up tới khi bậc sau bắt đầu: [30, 120), [150, 240), [270, 360), [390, 480), [510, 600); hồi phục [645, 735).

## Câu hỏi cho sinh viên

- CH-analyze-01: Error % của Spike báo thế nào, khi phần lớn lỗi là vòng lặp thử lại ngay lập tức (mục 7, GT-04)? Phương án: a. Chỉ báo theo mẫu (34,85%); b. Báo theo mẫu, kèm theo thread (1351 / 2000 thread gặp lỗi) và theo hành trình (TX lỗi 82,70%); c. Chỉ báo theo hành trình. Đề xuất: b, vì số mẫu lỗi bị thổi lên bởi vòng lặp thử lại của plan, một con số riêng lẻ dễ hiểu sai.
- CH-analyze-02: "Ngoài khoảng đỉnh" của Spike tính thế nào? Nhóm đỉnh hết `duration` ở giây 250 nhưng còn mẫu tới giây 250,7 và lỗi tới giây 251,2. Phương án: a. Tính từ giây 250 theo thiết kế, mọi thread (30 giây đầu sau đỉnh lỗi 83,93%); b. Tính từ giây 250, chỉ nhóm nền (lỗi 42,34%); c. Tính từ giây 252. Đề xuất: b, vì nhóm nền là tải còn lại sau đỉnh, lỗi của nhóm đỉnh lúc dừng là phần đuôi của đỉnh.
- CH-analyze-03: Task 3 (CI) dùng ngưỡng nào? Phương án: a. Ngưỡng đã chốt ở `01_workload.md` mục 6 (p95 800 ms, lỗi 1%); b. Ngưỡng hồi quy AI đề xuất ở mục 6 (NT-02 đến NT-06); c. Cả hai: a để đạt / không đạt, b để cảnh báo. Đề xuất: c.
- CH-analyze-04: Từ chối kết nối và `Connection reset` dưới tải có đưa sang bước `bugs` không? Phương án: a. Một issue hiệu năng chung; b. Hai issue (từ chối kết nối khi khoảng 2000 kết nối; `Connection reset` trên kết nối keep-alive); c. Không tạo issue, chỉ ghi trong report. Đề xuất: b, vì hai hiện tượng khác nguyên nhân (mục 7).

## 1. Cách đọc log

| Kịch bản | File `.jtl` | Số dòng (gồm TX) | Dòng request | Mốc 0 (UTC+7) | Tải thật |
|---|---|---|---|---|---|
| Load | `results/Load/23120061_Load_20261130.jtl` | 17.984 | 16.036 | 2026-11-30 21:43:26,365 | 100 thread, ramp-up 120 giây, `duration` 420 |
| Stress | `results/Stress/23120061_Stress_20261130.jtl` | 298.938 | 266.312 | 2026-12-01 02:15:15,167 | 5 bậc 400 thread, mỗi bậc cách 120 giây, ramp-up 30 giây; hồi phục 100 thread từ giây 615 |
| Spike | `results/Spike/23120061_Spike_20261201.jtl` | 129.840 | 91.348 | 2026-12-01 03:11:40,619 | Nền 50 (ramp-up 60 giây, 480 giây); đỉnh 1950 từ giây 180, ramp-up 10 giây, `duration` 70 |
| Soak | `results/Soak/23120061_Load_20261130.jtl` | 315.609 | 281.012 | 2026-12-01 10:03:23,797 | 960 thread, ramp-up 120 giây, `duration` 720 |
| Stress lần hỏng | `results/Stress_failed_run1/23120061_Stress_20261130.jtl` | 318.924 | 269.897 | 2026-12-01 01:39:57,229 | Như Stress |

Cách làm:

- Đọc `.jtl` bằng `pandas.read_csv`. Cột `failureMessage` có xuống dòng trong ngoặc kép, nên đếm bằng `wc -l` ra số sai (Spike: 320.845 dòng vật lý so với 129.840 dòng dữ liệu).
- Tách dòng `TX W3 customer journey` (mẫu của Transaction Controller, `parent` = `false`) khỏi dòng request. Số liệu theo label và TOTAL chỉ gồm 7 label request; TX báo riêng (tỉ lệ hành trình lỗi).
- Mọi số thời gian là cột `elapsed` (ms), gồm cả dòng lỗi. Error % = dòng `success` = `false` / số dòng.
- RPS cả lần chạy = số dòng / (max(`timeStamp` + `elapsed`) − min(`timeStamp`)); RPS của cửa sổ [a, b) = số dòng / (b − a).
- Theo thời gian: Chia theo khoảng 10, 30 hoặc 60 giây; cột `threads` là max của `allThreads` trong khoảng.
- `monitor.csv`: Căn theo cột `time` so với mốc 0 của `.jtl`. CPU dùng cột `cpu_pct_one_core` (% của một nhân); RAM dùng `rss_mb` (working set). Xu hướng RAM = hệ số góc hồi quy tuyến tính (`numpy.polyfit` bậc 1) của `rss_mb` theo phút.
- Tự đối chiếu: Số mẫu, avg và error % của cả lần chạy khớp dòng `summary =` cuối của `jmeter.log` (Load 16.036 mẫu; Stress 266.312, avg 405 ms, 173 lỗi; Spike 91.348, 31.834 lỗi; Soak 281.012, 0 lỗi). Summariser của JMeter bỏ dòng TX, nên khớp với số dòng request.

Lệnh đã chạy (script ở mục "File", lưu là `ai_analyze.py`):

```bash
P="python -I -X utf8 ai_analyze.py"
$P jtl   results/Load/23120061_Load_20261130.jtl 30 "120:420:Load giữ đủ tải (100 thread)"
$P mon   results/Load/monitor.csv results/Load/23120061_Load_20261130.jtl 120:420
$P jtl   results/Stress/23120061_Stress_20261130.jtl 30 "30:120:Bậc 1 (400) đủ tải" "150:240:Bậc 2 (800) đủ tải" "270:360:Bậc 3 (1200) đủ tải" "390:480:Bậc 4 (1600) đủ tải" "510:600:Bậc 5 (2000) đủ tải" "645:735:Hồi phục (100) đủ tải"
$P mon   results/Stress/monitor.csv results/Stress/23120061_Stress_20261130.jtl 30:120 150:240 270:360 390:480 510:600 645:735
$P extra results/Stress/23120061_Stress_20261130.jtl 30:120 150:240 270:360 360:390 390:420 420:450 450:480 510:600 645:735
$P jtl   results/Spike/23120061_Spike_20261201.jtl 10 "60:180:Trước đỉnh (50)" "180:250:Đỉnh (50 + 1950)" "250:280:30 giây đầu sau đỉnh" "280:310:30 giây thứ hai sau đỉnh" "310:480:Phần còn lại"
$P mon   results/Spike/monitor.csv results/Spike/23120061_Spike_20261201.jtl 60:180 180:250 250:310 310:480
$P extra results/Spike/23120061_Spike_20261201.jtl 60:180 180:200 200:220 220:235 235:243 243:252 250:280 280:310 310:340 440:480
$P jtl   results/Soak/23120061_Load_20261130.jtl 60 "120:720:Soak giữ đủ tải (960)" "120:420:5 phút đầu sau ramp-up" "420:720:5 phút cuối"
$P mon   results/Soak/monitor.csv results/Soak/23120061_Load_20261130.jtl 120:720 120:420 420:720
$P extra results/Soak/23120061_Load_20261130.jtl 120:240 240:360 360:480 480:600 600:720
$P jtl   results/Stress_failed_run1/23120061_Stress_20261130.jtl 30 "390:480:Bậc 4 (1600) đủ tải" "510:600:Bậc 5 (2000) đủ tải"
$P mon   results/Stress_failed_run1/monitor.csv results/Stress_failed_run1/23120061_Stress_20261130.jtl 390:480 510:600
$P extra results/Stress_failed_run1/23120061_Stress_20261130.jtl 390:480 510:570 570:600
```

Các khối số bên dưới chép nguyên văn từ output của lệnh trên (giữ dấu chấm thập phân). Cột: `n` số mẫu, `err%`, `avg`, `p50`, `p90`, `p95`, `p99`, `max` (ms), `rps`.

## 2. Số liệu từng kịch bản

### 2.1 Load (100 thread)

Cả lần chạy (gồm ramp-up):

```text
### Cả lần chạy, theo label
                             n  err%  avg  p50  p90  p95   p99   max    rps
GET /api/orders/:id     1948.0   0.0  0.8  1.0  1.0  2.0   3.0  12.0   4.83
GET /api/products/:id   4021.0   0.0  0.9  1.0  2.0  2.0   4.0  17.0   9.70
GET /api/users/me       2038.0   0.0  0.7  1.0  1.0  1.0   3.0   7.0   4.89
POST /api/cart          1983.0   0.0  0.8  1.0  1.0  2.0   3.0   5.0   4.86
POST /api/checkout      1960.0   0.0  4.0  4.0  5.0  6.0  10.0  30.0   4.84
POST /api/login         2038.0   0.0  1.2  1.0  2.0  2.0   4.0  12.0   4.89
POST /api/register      2048.0   0.0  3.5  3.0  5.0  6.0  10.0  95.0   4.88
TOTAL                  16036.0   0.0  1.6  1.0  4.0  4.0   7.0  95.0  38.20
```

Pha giữ đủ tải, giây 120 tới 420 (CH-workload-08):

```text
### Load giữ đủ tải (100 thread): t trong [120, 420)
                             n  err%  avg  p50  p90  p95   p99   max    rps
GET /api/orders/:id     1657.0   0.0  0.8  1.0  1.0  2.0   3.0  12.0   5.52
GET /api/products/:id   3325.0   0.0  0.9  1.0  2.0  2.0   4.0  17.0  11.08
GET /api/users/me       1660.0   0.0  0.7  1.0  1.0  1.0   3.0   7.0   5.53
POST /api/cart          1661.0   0.0  0.7  1.0  1.0  2.0   3.0   5.0   5.54
POST /api/checkout      1661.0   0.0  3.9  4.0  5.0  6.0  10.0  21.0   5.54
POST /api/login         1660.0   0.0  1.1  1.0  2.0  2.0   4.0  10.0   5.53
POST /api/register      1657.0   0.0  3.3  3.0  4.0  5.0   9.4  24.0   5.52
TOTAL                  13281.0   0.0  1.5  1.0  4.0  4.0   6.0  24.0  44.27
```

- TX: 1948 hành trình, 0 lỗi. Không có dòng lỗi nào.
- Pha giữ: p95 lớn nhất theo label là 6 ms (`POST /api/checkout`), TOTAL 4 ms; RPS 44,27, khớp ước tính 0,44 × 100 = 44 của `01_workload.md` mục 5.
- Request ghi DB chậm nhất: `POST /api/checkout` (avg 3,9 ms) và `POST /api/register` (avg 3,3 ms); `POST /api/cart` (chỉ ghi RAM) avg 0,7 ms.

### 2.2 Stress (400 tới 2000 thread, rồi 100)

Cả lần chạy:

```text
### Cả lần chạy, theo label
                              n  err%    avg   p50     p90     p95     p99     max     rps
GET /api/orders/:id     32453.0  0.00  567.2  35.0  2062.0  2755.4  3739.0  4542.0   45.10
GET /api/products/:id   66328.0  0.09  314.6   9.0  1279.0  1880.0  2919.7  4245.0   90.75
GET /api/users/me       33587.0  0.00  410.6  21.0  1609.0  2018.0  3284.0  4316.0   45.82
POST /api/cart          32851.0  0.11  130.5   3.0   495.0   743.0  1233.0  2305.0   45.31
POST /api/checkout      32691.0  0.23  488.1  32.0  1804.0  2398.0  3528.1  4289.0   45.33
POST /api/login         33892.0  0.00  461.1  24.0  1721.9  2298.0  3422.1  4291.0   46.23
POST /api/register      34510.0  0.00  553.6  33.0  2016.0  2683.0  3483.0  4291.0   46.91
TOTAL                  266312.0  0.06  405.7  17.0  1602.0  2175.0  3366.0  4542.0  362.02
```

TX: 32.626 hành trình, 173 lỗi (0,53%).

TOTAL của từng bậc, chỉ phần đủ tải (GĐ-04):

| Bậc | Thread | Cửa sổ (giây) | n | err% | avg | p50 | p90 | p95 | p99 | max | RPS | RPS ước tính (0,44 × thread) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 400 | [30, 120) | 15955 | 0.0 | 1.5 | 1.0 | 3.0 | 4.0 | 8.0 | 25 | 177.28 | 176 |
| 2 | 800 | [150, 240) | 31969 | 0.0 | 2.2 | 1.0 | 5.0 | 8.0 | 21.0 | 65 | 355.21 | 352 |
| 3 | 1200 | [270, 360) | 47237 | 0.0 | 34.6 | 19.0 | 96.0 | 125.0 | 172.0 | 257 | 524.86 | 528 |
| 4 | 1600 | [390, 480) | 51355 | 0.0 | 525.6 | 247.0 | 1542.0 | 1850.0 | 2321.0 | 3006 | 570.61 | 704 |
| 5 | 2000 | [510, 600) | 56645 | 0.26 | 1015.6 | 779.0 | 2473.0 | 3304.0 | 3837.0 | 4542 | 629.39 | 880 |
| Hồi phục | 100 | [645, 735) | 3989 | 0.0 | 1.8 | 1.0 | 4.0 | 5.0 | 7.0 | 15 | 44.32 | 44 |

Theo label ở bậc 3, 4, 5 và hồi phục:

```text
### Bậc 3 (1200) đủ tải: t trong [270, 360)
                             n  err%   avg   p50    p90    p95    p99    max     rps
GET /api/orders/:id     5896.0   0.0  37.6  21.0  104.0  130.0  177.0  257.0   65.51
GET /api/products/:id  11838.0   0.0  34.8  19.0   96.0  126.0  171.6  241.0  131.53
GET /api/users/me       5873.0   0.0  35.7  20.0  101.8  129.0  173.0  239.0   65.26
POST /api/cart          5920.0   0.0  13.0   6.0   38.0   53.0   75.0  137.0   65.78
POST /api/checkout      5937.0   0.0  42.5  26.0  108.0  135.0  179.6  257.0   65.97
POST /api/login         5874.0   0.0  37.2  21.0  101.0  132.0  177.0  244.0   65.27
POST /api/register      5899.0   0.0  41.5  25.0  106.0  131.0  181.0  236.0   65.54
TOTAL                  47237.0   0.0  34.6  19.0   96.0  125.0  172.0  257.0  524.86

### Bậc 4 (1600) đủ tải: t trong [390, 480)
                             n  err%    avg    p50     p90     p95     p99     max     rps
GET /api/orders/:id     6238.0   0.0  743.6  563.0  1839.3  2108.0  2570.8  3006.0   69.31
GET /api/products/:id  13182.0   0.0  392.4  110.0  1215.0  1654.9  2249.0  2906.0  146.47
GET /api/users/me       6281.0   0.0  558.7  315.0  1571.0  1732.0  2157.8  2816.0   69.79
POST /api/cart          6742.0   0.0  167.9   75.0   478.9   639.9   936.6  1234.0   74.91
POST /api/checkout      6422.0   0.0  666.8  480.0  1692.0  2029.0  2583.6  2899.0   71.36
POST /api/login         6283.0   0.0  599.3  371.0  1570.4  1863.9  2425.2  2846.0   69.81
POST /api/register      6207.0   0.0  723.3  546.0  1747.4  1983.0  2214.0  2789.0   68.97
TOTAL                  51355.0   0.0  525.6  247.0  1542.0  1850.0  2321.0  3006.0  570.61

### Bậc 5 (2000) đủ tải: t trong [510, 600)
                             n  err%     avg     p50     p90     p95     p99     max     rps
GET /api/orders/:id     7560.0  0.00  1309.6  1242.5  3093.1  3624.0  4031.0  4542.0   84.00
GET /api/products/:id  13552.0  0.38   893.1   605.0  2227.0  2663.9  3695.5  4245.0  150.58
GET /api/users/me       6777.0  0.00  1014.6   923.0  2179.4  2755.8  3491.0  4316.0   75.30
POST /api/cart          6828.0  0.44   360.3   256.0   891.3  1119.0  1547.7  1807.0   75.87
POST /api/checkout      7398.0  0.89  1147.6  1036.5  2738.3  3308.2  3975.1  4289.0   82.20
POST /api/login         7125.0  0.00  1127.2  1089.0  2546.6  3312.6  3921.8  4291.0   79.17
POST /api/register      7405.0  0.00  1305.6  1283.0  3330.0  3405.8  3652.0  4291.0   82.28
TOTAL                  56645.0  0.26  1015.6   779.0  2473.0  3304.0  3837.0  4542.0  629.39

### Hồi phục (100) đủ tải: t trong [645, 735)
                            n  err%  avg  p50  p90  p95   p99   max    rps
GET /api/orders/:id     498.0   0.0  0.7  1.0  1.0  2.0   3.0   7.0   5.53
GET /api/products/:id  1001.0   0.0  0.9  1.0  2.0  3.0   4.0   6.0  11.12
GET /api/users/me       499.0   0.0  0.7  1.0  1.0  1.0   3.0   5.0   5.54
POST /api/cart          496.0   0.0  0.6  1.0  1.0  2.0   2.0   3.0   5.51
POST /api/checkout      496.0   0.0  4.0  4.0  6.0  7.0  11.0  15.0   5.51
POST /api/login         499.0   0.0  3.5  3.0  4.0  5.0   6.0  10.0   5.54
POST /api/register      500.0   0.0  3.4  3.0  5.0  6.0   8.0  10.0   5.56
TOTAL                  3989.0   0.0  1.8  1.0  4.0  5.0   7.0  15.0  44.32
```

Lỗi (toàn bộ là lỗi phía kết nối, không có mã HTTP lỗi hay assertion body fail):

```text
### Lỗi theo label | responseCode | responseMessage
POST /api/checkout | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset       76
GET /api/products/:id | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset    61
POST /api/cart | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset           36
Lỗi đầu tiên ở t = 481.8 ; cuối ở t = 600.0
```

```text
### Dòng lỗi: elapsed, Connect
       elapsed  Connect
count    173.0    173.0
mean    1383.6      0.0
std      184.1      0.0
min     1010.0      0.0
25%     1250.0      0.0
50%     1373.0      0.0
75%     1516.0      0.0
max     1834.0      0.0
```

- Điểm gãy: Bậc 4 (1600 thread). Bậc 3 p95 125 ms, bậc 4 p95 1850 ms (> 800 ms). Error % không vượt 1% ở bậc nào (lớn nhất 0,26% ở bậc 5).
- Cách gãy: Thời gian phản hồi tăng và thông lượng chững lại ở 570 đến 630 RPS (thấp hơn ước tính 704 và 880), không có mã 5xx, backend không dừng. Từ giây 481 có 173 lỗi `Connection reset` rải rác.
- Hồi phục: Sau 15 giây nghỉ, 100 thread chạy p95 5 ms, 0 lỗi.

### 2.3 Spike (nền 50, đỉnh thêm 1950)

Cả lần chạy:

```text
### Cả lần chạy, theo label
                             n   err%    avg   p50     p90     p95     p99     max     rps
GET /api/orders/:id     6871.0   3.10  476.3   2.0  2729.0  3343.0  3911.6  7821.0   14.87
GET /api/products/:id  14900.0   1.74  123.6   1.0    12.0   172.1  3414.0  7375.0   31.57
GET /api/users/me       7786.0   1.31  162.5   1.0    21.0  1086.0  3527.2  7828.0   16.32
POST /api/cart          7172.0   1.19   79.8   0.0   113.7   681.9  1351.6  5154.0   15.34
POST /api/checkout      7045.0   1.39  427.5   5.0  2366.6  3136.6  3729.0  6680.0   15.18
POST /api/login         8125.0   3.43  187.9   1.0    63.6  1817.2  3672.8  7360.0   17.03
POST /api/register     39449.0  78.07  164.0  57.0   164.0   192.0  3519.5  7825.0   82.23
TOTAL                  91348.0  34.85  196.6   5.0   162.0  1297.6  3609.0  7828.0  190.42
```

TX: 38.492 hành trình, 31.834 lỗi (82,70%). Theo nhóm:

```text
### TX theo thread group: số dòng, số dòng thành công
             size   sum
grp                    
Spike base   1825  1200
Spike peak  36667  5458
```

Theo pha:

| Pha | Cửa sổ (giây) | n | err% | avg | p50 | p90 | p95 | p99 | max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|
| Trước đỉnh | [60, 180) | 2681 | 0.0 | 2.1 | 1.0 | 4.0 | 5.0 | 19.0 | 40 | 22.34 |
| Đỉnh | [180, 250) | 79604 | 35.87 | 221.7 | 6.0 | 178.0 | 1968.0 | 3647.0 | 7828 | 1137.20 |
| 30 giây đầu sau đỉnh | [250, 280) | 3908 | 83.93 | 75.1 | 41.0 | 164.0 | 175.0 | 913.8 | 2154 | 130.27 |
| 30 giây thứ hai sau đỉnh | [280, 310) | 675 | 0.0 | 2.8 | 1.0 | 8.0 | 8.3 | 11.0 | 15 | 22.50 |
| Phần còn lại | [310, 480) | 3769 | 0.0 | 2.4 | 1.0 | 8.0 | 8.0 | 10.0 | 17 | 22.17 |

Theo label trong đỉnh:

```text
### Đỉnh (50 + 1950): t trong [180, 250)
                             n   err%    avg   p50     p90     p95     p99     max      rps
GET /api/orders/:id     5825.0   3.26  560.2   4.0  2950.6  3416.6  3936.5  7821.0    83.21
GET /api/products/:id  12764.0   1.95  143.4   1.0    17.0   716.1  3538.2  7375.0   182.34
GET /api/users/me       6706.0   1.48  187.6   1.0    27.0  1992.8  3569.0  7828.0    95.80
POST /api/cart          6132.0   1.35   93.0   0.0   280.0   775.9  1394.9  5154.0    87.60
POST /api/checkout      6002.0   1.43  499.3   5.0  2591.7  3254.7  3766.0  6680.0    85.74
POST /api/login         7018.0   3.53  215.6   2.0   101.0  2110.1  3737.6  7360.0   100.26
POST /api/register     35157.0  78.50  176.8  59.0   166.0   195.0  3541.0  7825.0   502.24
TOTAL                  79604.0  35.87  221.7   6.0   178.0  1968.0  3647.0  7828.0  1137.20
```

Lỗi:

```text
### Lỗi theo label | responseCode | responseMessage
POST /api/register | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1       30797
POST /api/login | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1            279
GET /api/products/:id | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1      247
GET /api/orders/:id | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1        213
GET /api/users/me | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1          102
POST /api/cart | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1              73
POST /api/checkout | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1          60
POST /api/checkout | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                        38
GET /api/products/:id | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                     13
POST /api/cart | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                            12
Lỗi đầu tiên ở t = 238.0 ; cuối ở t = 251.2
```

```text
### Dòng lỗi: elapsed, Connect
       elapsed  Connect
count  31834.0  31834.0
mean      81.3     78.6
std       80.8     55.8
min        0.0      0.0
25%       29.0     29.0
50%       70.0     70.0
75%      119.0    118.0
max     1735.0    319.0

### Lỗi theo thread group
grp
Spike base      625
Spike peak    31209
Số thread có ít nhất 1 lỗi: 1351; lỗi mỗi thread: trung vị 15, max 165
```

- 31.771 / 31.834 lỗi (99,8%) là `Connection refused` (`HttpHostConnectException`), 30.797 trong số đó ở `POST /api/register`. 63 lỗi còn lại là `Connection reset`.
- Lỗi chỉ nằm trong giây 238 tới 251,2 (cột `t` làm tròn một chữ số); 1351 / 2000 thread gặp ít nhất một lỗi, trung vị 15 lỗi mỗi thread, nhiều nhất 165.
- Nhóm nền cũng bị: 625 lỗi, 619 ở `POST /api/register`.

### 2.4 Soak (960 thread, giữ 10 phút)

Pha giữ đủ tải, giây 120 tới 720:

```text
### Soak giữ đủ tải (960): t trong [120, 720)
                              n  err%   avg  p50   p90   p95   p99    max     rps
GET /api/orders/:id     31866.0   0.0   8.0  3.0  22.0  32.0  67.0  142.0   53.11
GET /api/products/:id   63731.0   0.0   8.0  3.0  22.0  32.0  65.0  150.0  106.22
GET /api/users/me       31878.0   0.0   7.3  1.0  21.0  32.0  62.0  154.0   53.13
POST /api/cart          31872.0   0.0   2.5  1.0   7.0  12.0  27.0   82.0   53.12
POST /api/checkout      31861.0   0.0  13.3  9.0  28.0  39.0  75.0  156.0   53.10
POST /api/login         31878.0   0.0   9.2  4.0  24.0  34.0  70.0  160.0   53.13
POST /api/register      31865.0   0.0  11.4  7.0  25.0  35.0  66.0  143.0   53.11
TOTAL                  254951.0   0.0   8.5  4.0  22.0  32.0  65.0  160.0  424.92
```

5 phút đầu và 5 phút cuối của pha giữ:

```text
### 5 phút đầu sau ramp-up: t trong [120, 420)
                              n  err%   avg  p50   p90   p95   p99    max     rps
GET /api/orders/:id     15944.0   0.0   7.1  2.0  19.0  30.0  67.0  129.0   53.15
GET /api/products/:id   31893.0   0.0   7.0  2.0  20.0  30.0  64.0  146.0  106.31
GET /api/users/me       15960.0   0.0   6.2  1.0  19.0  29.0  64.0  154.0   53.20
POST /api/cart          15926.0   0.0   2.3  1.0   6.0  12.0  27.0   82.0   53.09
POST /api/checkout      15920.0   0.0  12.1  7.0  26.0  38.0  75.8  136.0   53.07
POST /api/login         15960.0   0.0   7.8  2.0  21.0  32.0  70.0  160.0   53.20
POST /api/register      15944.0   0.0  10.4  6.0  24.0  34.0  67.0  124.0   53.15
TOTAL                  127547.0   0.0   7.5  2.0  20.0  30.0  65.0  160.0  425.16

### 5 phút cuối: t trong [420, 720)
                              n  err%   avg   p50   p90   p95   p99    max     rps
GET /api/orders/:id     15922.0   0.0   9.0   4.0  23.0  34.0  67.0  142.0   53.07
GET /api/products/:id   31838.0   0.0   9.0   4.0  24.0  35.0  66.0  150.0  106.13
GET /api/users/me       15918.0   0.0   8.4   3.0  23.0  33.0  60.0  143.0   53.06
POST /api/cart          15946.0   0.0   2.8   1.0   8.0  13.0  27.0   73.0   53.15
POST /api/checkout      15941.0   0.0  14.4  10.0  30.0  40.0  74.0  156.0   53.14
POST /api/login         15918.0   0.0  10.6   6.0  26.0  36.0  69.8  153.0   53.06
POST /api/register      15921.0   0.0  12.6   7.0  27.0  37.0  65.8  143.0   53.07
TOTAL                  127404.0   0.0   9.5   6.0  24.0  34.0  64.0  156.0  424.68
```

- 0 lỗi trên 281.012 mẫu và 34.597 hành trình.
- p95 TOTAL: 30 ms (5 phút đầu) và 34 ms (5 phút cuối), tăng 13,3%. Theo label, mức tăng lớn nhất là `GET /api/products/:id` (30 lên 35 ms, 16,7%); `POST /api/login` 32 lên 36 ms (12,5%).
- RPS giữ 424 đến 426 suốt pha giữ, khớp ước tính 0,44 × 960 = 422.
- Thời lượng giữ 10 phút (không phải 15 phút như bảng của `01_workload.md` mục 5), đúng quy tắc giảm về 10 phút khi Soak vượt 900 thread ở cùng mục.

### 2.5 Stress lần hỏng (để so sánh)

```text
### Cả lần chạy, theo label
                              n   err%    avg   p50     p90     p95     p99      max     rps
GET /api/orders/:id     30351.0   0.11  675.0  40.0  2567.0  3647.0  4796.5  10282.0   51.90
GET /api/products/:id   63443.0   0.23  257.8  10.0   766.0  1565.9  3346.0  10309.0  106.89
GET /api/users/me       31777.0   0.06  442.3  32.0  1549.0  2290.2  3709.0  10063.0   54.14
POST /api/cart          31583.0   0.28  124.8   5.0   381.8   705.0  1446.4   8904.0   53.52
POST /api/checkout      30920.0   0.65  551.2  38.0  1997.0  2963.0  4330.8  10165.0   52.64
POST /api/login         31823.0   0.14  533.5  33.0  1941.8  2887.0  4357.1  10288.0   54.21
POST /api/register      50000.0  36.35  451.5  13.0  1647.0  3073.0  4621.0  10342.0   85.26
TOTAL                  269897.0   6.93  412.9  17.0  1434.0  2520.0  4223.0  10342.0  449.43
```

```text
### Lỗi theo label | responseCode | responseMessage
POST /api/register | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1       18177
POST /api/checkout | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                       195
GET /api/products/:id | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                    103
POST /api/cart | Non HTTP response code: java.net.SocketException | Non HTTP response message: Connection reset                                                                                            76
POST /api/login | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1             46
GET /api/products/:id | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1       40
GET /api/orders/:id | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1         32
GET /api/users/me | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1           20
POST /api/cart | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1              12
POST /api/checkout | Non HTTP response code: org.apache.http.conn.HttpHostConnectException | Non HTTP response message: Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1           7
Lỗi đầu tiên ở t = 463.2 ; cuối ở t = 583.3
```

```text
### Cửa sổ: tài khoản đã có (2 seed + đăng ký thành công trước a), ghi/giây, login/giây, p95 theo thread group
[390, 480): threads 1600; rps 548; ghi/giây 203; login/giây 68; tài khoản 17816; p95 2031.0; login p95 2087.0; err 0.01% | Stress step 1: n 12331, p95 2030.0, err 0.00% | Stress step 2: n 12336, p95 2036.0, err 0.01% | Stress step 3: n 12382, p95 2021.9, err 0.01% | Stress step 4: n 12306, p95 2034.0, err 0.01%
[510, 570): threads 2000; rps 643; ghi/giây 242; login/giây 76; tài khoản 26079; p95 3695.0; login p95 3809.0; err 0.45% | Stress step 1: n 7744, p95 3705.0, err 0.40% | Stress step 2: n 7727, p95 3691.7, err 0.36% | Stress step 3: n 7659, p95 3703.0, err 0.43% | Stress step 4: n 7760, p95 3696.0, err 0.55% | Stress step 5: n 7714, p95 3655.3, err 0.49%
[570, 600): threads 2000; rps 970; ghi/giây 730; login/giây 43; tài khoản 30712; p95 4537.4; login p95 5231.1; err 63.60% | Stress step 1: n 7415, p95 4320.9, err 72.42% | Stress step 2: n 7989, p95 4256.2, err 74.09% | Stress step 3: n 6300, p95 4507.0, err 65.24% | Stress step 4: n 4343, p95 4634.0, err 50.40% | Stress step 5: n 3060, p95 4824.1, err 30.20%
```

- Đến bậc 4 giống lần chính thức (p95 bậc 4: 2031 ms so với 1850 ms).
- Ở bậc 5, giây 574 tới 581 có 18.177 lỗi `Connection refused` ở `POST /api/register`, giống Spike. `POST /api/register` có đúng 50.000 dòng, nhóm `Recovery` không có mẫu nào: Khớp với việc file CSV hết dòng và thread dừng (`Stop thread on EOF`); chưa kiểm số dòng của CSV lúc chạy.
- Lần chính thức không có `Connection refused`, dù cùng plan và cùng 2000 thread.

## 3. Diễn biến theo thời gian

### 3.1 Load

```text
### Theo thời gian, khoảng 30 giây (threads = max allThreads trong khoảng)
        n  threads  err  avg  p95  maxrt   rps
bin                                           
0     189       26  0.0  3.1  7.0     95   6.3
30    499       51  0.0  2.2  6.0     10  16.6
60    872       76  0.0  1.7  5.0     17  29.1
90   1195      100  0.0  1.6  4.0     12  39.8
120  1322      100  0.0  1.8  5.0     16  44.1
150  1338      100  0.0  1.6  4.0      9  44.6
180  1335      100  0.0  1.5  4.0     19  44.5
210  1327      100  0.0  1.4  4.0      9  44.2
240  1329      100  0.0  1.5  4.0     13  44.3
270  1335      100  0.0  1.5  4.0     10  44.5
300  1329      100  0.0  1.7  5.0     24  44.3
330  1336      100  0.0  1.5  4.0     13  44.5
360  1312      100  0.0  1.4  4.0     11  43.7
390  1318      100  0.0  1.5  4.0     21  43.9
```

Không có biến động: p95 4 đến 5 ms mỗi khoảng sau ramp-up, RPS 43,7 đến 44,6.

### 3.2 Stress

```text
### Theo thời gian, khoảng 30 giây (threads = max allThreads trong khoảng)
         n  threads   err     avg     p95  maxrt    rps
bin                                                    
0     2925      400  0.00     2.2     5.0    173   97.5
30    5208      400  0.00     1.5     4.0     25  173.6
60    5324      400  0.00     1.4     4.0     22  177.5
90    5423      400  0.00     1.6     4.0     25  180.8
120   8157      798  0.00     1.4     4.0     27  271.9
150  10554      800  0.00     1.3     4.0     40  351.8
180  10648      800  0.00     1.5     4.0     44  354.9
210  10767      800  0.00     3.7    15.0     65  358.9
240  13458     1196  0.00    17.2    88.0    175  448.6
270  15640     1200  0.00    29.0   122.0    244  521.3
300  15898     1200  0.00    34.2   103.1    188  529.9
330  15699     1200  0.00    40.7   143.0    257  523.3
360  17018     1600  0.00   257.0   658.0    970  567.3
390  17366     1600  0.00   500.2  1177.0   1662  578.9
420  17725     1600  0.00   400.3  1624.6   2313  590.8
450  16264     1614  0.00   689.2  2212.0   3006  542.1
480  16570     1992  0.14   983.3  3153.1   3997  552.3
510  21172     2000  0.13   644.0  2530.0   3514  705.7
540  16925     2000  0.02  1394.3  2261.8   3113  564.2
570  18548     2000  0.63  1094.2  3660.0   4542  618.3
600    469     1143  0.21  1849.5  3120.0   3231   15.6
630   1174      100  0.00     2.8     9.0     34   39.1
660   1314      100  0.00     1.7     4.0     11   43.8
690   1346      100  0.00     1.8     4.0     13   44.9
720    720      100  0.00     1.7     4.0     10   24.0
```

Tài khoản đã có, tốc độ ghi và p95 theo cửa sổ:

```text
### Cửa sổ: tài khoản đã có (2 seed + đăng ký thành công trước a), ghi/giây, login/giây, p95 theo thread group
[30, 120): threads 400; rps 177; ghi/giây 66; login/giây 22; tài khoản 564; p95 4.0; login p95 2.0; err 0.00% | Stress step 1: n 15955, p95 4.0, err 0.00%
[150, 240): threads 800; rps 355; ghi/giây 133; login/giây 44; tài khoản 3753; p95 8.0; login p95 7.0; err 0.00% | Stress step 1: n 15982, p95 8.0, err 0.00% | Stress step 2: n 15987, p95 8.0, err 0.00%
[270, 360): threads 1200; rps 525; ghi/giây 197; login/giây 65; tài khoản 9629; p95 125.0; login p95 132.0; err 0.00% | Stress step 1: n 15756, p95 124.0, err 0.00% | Stress step 2: n 15779, p95 125.0, err 0.00% | Stress step 3: n 15702, p95 126.0, err 0.00%
[360, 390): threads 1600; rps 567; ghi/giây 220; login/giây 76; tài khoản 15528; p95 658.0; login p95 667.3; err 0.00% | Stress step 1: n 4804, p95 648.8, err 0.00% | Stress step 2: n 4859, p95 654.0, err 0.00% | Stress step 3: n 4861, p95 649.0, err 0.00% | Stress step 4: n 2494, p95 689.3, err 0.00%
[390, 420): threads 1600; rps 579; ghi/giây 217; login/giây 75; tài khoản 17854; p95 1177.0; login p95 1200.0; err 0.00% | Stress step 1: n 4391, p95 1183.0, err 0.00% | Stress step 2: n 4373, p95 1161.0, err 0.00% | Stress step 3: n 4355, p95 1171.6, err 0.00% | Stress step 4: n 4247, p95 1191.0, err 0.00%
[420, 450): threads 1600; rps 591; ghi/giây 210; login/giây 70; tài khoản 20009; p95 1624.6; login p95 1701.8; err 0.00% | Stress step 1: n 4416, p95 1607.0, err 0.00% | Stress step 2: n 4407, p95 1639.6, err 0.00% | Stress step 3: n 4428, p95 1650.6, err 0.00% | Stress step 4: n 4474, p95 1637.7, err 0.00%
[450, 480): threads 1614; rps 542; ghi/giây 203; login/giây 65; tài khoản 22108; p95 2212.0; login p95 2269.0; err 0.00% | Stress step 1: n 4025, p95 2215.0, err 0.00% | Stress step 2: n 4024, p95 2205.0, err 0.00% | Stress step 3: n 4075, p95 2203.0, err 0.00% | Stress step 4: n 4140, p95 2212.0, err 0.00%
[510, 600): threads 2000; rps 629; ghi/giây 244; login/giây 79; tài khoản 26354; p95 3304.0; login p95 3312.6; err 0.26% | Stress step 1: n 11324, p95 3310.0, err 0.31% | Stress step 2: n 11335, p95 3280.3, err 0.20% | Stress step 3: n 11341, p95 3310.0, err 0.20% | Stress step 4: n 11299, p95 3313.1, err 0.27% | Stress step 5: n 11346, p95 3259.0, err 0.33%
[645, 735): threads 100; rps 44; ghi/giây 17; login/giây 6; tài khoản 34007; p95 5.0; login p95 5.0; err 0.00% | Recovery: n 3989, p95 5.0, err 0.00%
```

- Bậc 1, 2 (tới giây 210): p95 4 đến 8 ms.
- Khoảng giây 210 (800 thread, gần cuối bậc 2): p95 lên 15 ms. Bậc 3 (giây 240 tới 360): p95 88 đến 143 ms.
- Giây 360 (bậc 4 bắt đầu): p95 658 ms, rồi tăng đều mỗi 30 giây: 1177, 1625, 2212 ms, trong khi số thread đứng ở 1600. Thời gian phản hồi tăng theo thời gian ở cùng mức tải, nghĩa là hàng đợi phía server dài dần.
- Bậc 5: p95 2262 đến 3660 ms; RPS dao động 552 đến 706.
- Ở mọi cửa sổ, p95 của 5 thread group gần như bằng nhau: Chậm là do server, không do thread group nào.
- Giây 630 (hồi phục): p95 9 ms, sau đó 4 ms.

### 3.3 Spike

```text
### Theo thời gian, khoảng 10 giây (threads = max allThreads trong khoảng)
         n  threads    err    avg     p95  maxrt     rps
bin                                                     
0       27        9   0.00   10.0     7.7    179     2.7
10      59       17   0.00    3.1     6.1     30     5.9
20      99       26   0.00    2.2     5.0      7     9.9
30     137       34   0.00    2.1     5.0      9    13.7
40     169       42   0.00    2.0     5.0      8    16.9
50     220       50   0.00    2.0     5.0     12    22.0
60     216       50   0.00    1.7     5.0      8    21.6
70     234       50   0.00    1.7     4.0      9    23.4
80     206       50   0.00    1.7     5.0      7    20.6
90     224       50   0.00    1.8     5.0      7    22.4
100    224       50   0.00    1.8     5.0     11    22.4
110    227       50   0.00    1.8     5.0     10    22.7
120    226       50   0.00    3.6    20.0     37    22.6
130    226       50   0.00    3.4    19.8     40    22.6
140    224       50   0.00    1.8     5.0      7    22.4
150    216       50   0.00    1.6     5.0     13    21.6
160    223       50   0.00    1.9     5.0      9    22.3
170    235       60   0.00    1.9     5.0     10    23.5
180   6577     2000   0.00    2.5     5.0     83   657.7
190   7161     2000   0.00    1.9     8.0     62   716.1
200  10185     2000   0.00    6.7    27.0    111  1018.5
210   7922     2000   0.00    3.8    15.0     85   792.2
220   9350     2000   0.00    4.3    17.0    106   935.0
230   6963     2000   0.13  729.0  2922.0   3868   696.3
240  31446     2000  90.77  394.4  3318.0   7828  3144.6
250   3468     1649  94.58   84.0   176.0   2154   346.8
260    226       50   0.00    6.0    25.8     43    22.6
270    214       50   0.00    4.0    17.3     45    21.4
280    227       50   0.00    3.0     9.0     14    22.7
290    217       50   0.00    2.3     8.2     14    21.7
300    231       50   0.00    2.9     8.0     15    23.1
310    215       50   0.00    2.5     9.0     16    21.5
320    234       50   0.00    2.8     9.0     11    23.4
330    206       50   0.00    2.7     8.0     13    20.6
340    229       50   0.00    2.5     8.0     17    22.9
350    219       50   0.00    2.8     8.0     15    21.9
360    213       50   0.00    2.7     9.0     15    21.3
370    240       50   0.00    2.9     8.0     13    24.0
380    209       50   0.00    2.4     9.0     14    20.9
390    232       50   0.00    2.6     8.0     17    23.2
400    214       50   0.00    2.5     8.0      9    21.4
410    225       50   0.00    2.7     8.0     17    22.5
420    229       50   0.00    2.7     8.0     14    22.9
430    207       50   0.00    2.4     8.7     11    20.7
440    241       50   0.00    2.2     8.0     13    24.1
450    209       50   0.00    1.5     4.0      6    20.9
460    231       50   0.00    1.6     4.0      6    23.1
470    216       50   0.00    1.7     4.0      6    21.6
```

```text
### Cửa sổ: tài khoản đã có (2 seed + đăng ký thành công trước a), ghi/giây, login/giây, p95 theo thread group
[60, 180): threads 60; rps 22; ghi/giây 8; login/giây 3; tài khoản 114; p95 5.0; login p95 3.0; err 0.00% | Spike base: n 2672, p95 5.0, err 0.00% | Spike peak: n 9, p95 5.0, err 0.00%
[180, 200): threads 2000; rps 687; ghi/giây 275; login/giây 110; tài khoản 457; p95 7.0; login p95 6.0; err 0.00% | Spike base: n 444, p95 6.0, err 0.00% | Spike peak: n 13294, p95 7.0, err 0.00%
[200, 220): threads 2000; rps 905; ghi/giây 352; login/giây 115; tài khoản 2886; p95 25.0; login p95 29.0; err 0.00% | Spike base: n 438, p95 24.1, err 0.00% | Spike peak: n 17669, p95 25.0, err 0.00%
[220, 235): threads 2000; rps 872; ghi/giây 312; login/giây 113; tài khoản 5280; p95 17.0; login p95 19.6; err 0.00% | Spike base: n 322, p95 18.9, err 0.00% | Spike peak: n 12756, p95 17.0, err 0.00%
[235, 243): threads 2000; rps 568; ghi/giây 259; login/giây 55; tài khoản 6806; p95 3833.8; login p95 3854.0; err 0.90% | Spike base: n 112, p95 3418.7, err 0.00% | Spike peak: n 4431, p95 3845.0, err 0.93%
[243, 252): threads 2000; rps 3718; ghi/giây 3571; login/giây 49; tài khoản 7371; p95 765.6; login p95 3866.3; err 95.02% | Spike base: n 721, p95 2670.0, err 86.69% | Spike peak: n 32737, p95 278.0, err 95.21%
[250, 280): threads 1649; rps 130; ghi/giây 116; login/giây 4; tài khoản 8015; p95 175.0; login p95 895.8; err 83.93% | Spike base: n 1070, p95 94.8, err 42.34% | Spike peak: n 2838, p95 175.0, err 99.61%
[280, 310): threads 50; rps 22; ghi/giây 9; login/giây 3; tài khoản 8095; p95 8.3; login p95 2.0; err 0.00% | Spike base: n 675, p95 8.3, err 0.00%
[310, 340): threads 50; rps 22; ghi/giây 8; login/giây 3; tài khoản 8187; p95 9.0; login p95 2.0; err 0.00% | Spike base: n 655, p95 9.0, err 0.00%
[440, 480): threads 50; rps 22; ghi/giây 8; login/giây 3; tài khoản 8539; p95 5.0; login p95 2.5; err 0.00% | Spike base: n 897, p95 5.0, err 0.00%
```

- Giây 180 tới 235 (2000 thread): RPS mỗi khoảng 10 giây từ 658 đến 1019, p95 5 đến 27 ms. Hệ thống chịu được 55 giây đầu của đỉnh, với RPS cao hơn mức trần đo ở Stress (630).
- Giây 235 tới 243: p95 3834 ms; RPS rơi xuống 568.
- Giây 243 tới 251: Bão `Connection refused`, khoảng 4400 đến 5000 lỗi mỗi giây; RPS biểu kiến 3718 vì các request lỗi trả về ngay (trung vị 70 ms) rồi vòng lặp chạy lại.
- Cột `ghi/giây` của khối cửa sổ đếm mọi dòng của 3 label ghi, gồm dòng lỗi: 3571 ghi/giây ở [243, 252) phần lớn là đăng ký bị từ chối, không phải lệnh ghi tới DB.
- Giây 252: Nhóm đỉnh đã dừng, nhóm nền 50 thread chạy tiếp không lỗi.
- Sau đỉnh: p95 8 đến 9 ms từ giây 280 tới khoảng giây 440, rồi về 4 đến 5 ms (như trước đỉnh) từ giây 450. Từ log không thấy lý do của mốc 450.

### 3.4 Soak

```text
### Theo thời gian, khoảng 60 giây (threads = max allThreads trong khoảng)
         n  threads  err   avg   p95  maxrt    rps
bin                                               
0     6655      481  0.0   1.5   4.0    150  110.9
60   19338      960  0.0   1.5   4.0     78  322.3
120  25617      960  0.0   4.8  23.0    135  427.0
180  25302      960  0.0  11.1  41.0    145  421.7
240  25460      960  0.0   5.3  24.0    113  424.3
300  25670      960  0.0   5.4  23.0    117  427.8
360  25498      960  0.0  10.8  39.0    160  425.0
420  25424      960  0.0   8.2  29.0    111  423.7
480  25571      960  0.0   5.7  22.0    156  426.2
540  25527      960  0.0  10.2  33.0    135  425.4
600  25424      960  0.0  11.8  41.0    153  423.7
660  25458      960  0.0  11.4  39.1    147  424.3
720     68       55  0.0   3.9  10.0     16    1.1
```

```text
### Cửa sổ: tài khoản đã có (2 seed + đăng ký thành công trước a), ghi/giây, login/giây, p95 theo thread group
[120, 240): threads 960; rps 424; ghi/giây 159; login/giây 53; tài khoản 3689; p95 33.0; login p95 36.0; err 0.00% | W3 customers: n 50919, p95 33.0, err 0.00%
[240, 360): threads 960; rps 426; ghi/giây 160; login/giây 53; tài khoản 10033; p95 24.0; login p95 25.0; err 0.00% | W3 customers: n 51130, p95 24.0, err 0.00%
[360, 480): threads 960; rps 424; ghi/giây 159; login/giây 53; tài khoản 16452; p95 34.0; login p95 37.0; err 0.00% | W3 customers: n 50922, p95 34.0, err 0.00%
[480, 600): threads 960; rps 426; ghi/giây 160; login/giây 53; tài khoản 22804; p95 28.0; login p95 29.0; err 0.00% | W3 customers: n 51098, p95 28.0, err 0.00%
[600, 720): threads 960; rps 424; ghi/giây 159; login/giây 53; tài khoản 29188; p95 40.0; login p95 42.0; err 0.00% | W3 customers: n 50882, p95 40.0, err 0.00%
```

p95 mỗi phút dao động 22 đến 41 ms, không tăng đơn điệu; RPS đứng ở 422 đến 428.

## 4. Tài nguyên (CPU, RAM của `node.exe`)

```text
File: results/Load/monitor.csv; 90 mẫu, mỗi 5 giây; t từ -17 tới 428; pid [12124]
rss_mb: Đầu 47.8, max 168.5 (t = 423), cuối 167.9; private_mb max 207.2
cpu_pct_one_core max 5.6; cpu_pct max 0.3; sys_cpu_pct max 14.1; sys_mem_pct max 55.4; handles max 316
[120, 420): 60 mẫu; cpu_pct_one_core avg 3.7 max 5.6; sys_cpu_pct avg 3.5 max 12.3; rss_mb avg 119.2 min 70.2 max 168.4; xu hướng rss 19.37 MB/phút
```

```text
File: results/Stress/monitor.csv; 151 mẫu, mỗi 5 giây; t từ -6 tới 745; pid [20916]
rss_mb: Đầu 47.9, max 223.6 (t = 600), cuối 85.9; private_mb max 240.6
cpu_pct_one_core max 70.6; cpu_pct max 3.5; sys_cpu_pct max 20.6; sys_mem_pct max 61.4; handles max 2223
[30, 120): 18 mẫu; cpu_pct_one_core avg 12.2 max 16.5; sys_cpu_pct avg 4.3 max 5.9; rss_mb avg 143.3 min 86.9 max 172.0; xu hướng rss 64.47 MB/phút
[150, 240): 18 mẫu; cpu_pct_one_core avg 21.6 max 25.3; sys_cpu_pct avg 5.2 max 7.3; rss_mb avg 113.8 min 66.9 max 174.2; xu hướng rss -89.88 MB/phút
[270, 360): 18 mẫu; cpu_pct_one_core avg 28.2 max 31.9; sys_cpu_pct avg 6.4 max 7.2; rss_mb avg 119.8 min 96.6 max 129.9; xu hướng rss 25.03 MB/phút
[390, 480): 18 mẫu; cpu_pct_one_core avg 30.0 max 36.8; sys_cpu_pct avg 6.6 max 7.6; rss_mb avg 201.5 min 192.9 max 210.0; xu hướng rss 12.91 MB/phút
[510, 600): 18 mẫu; cpu_pct_one_core avg 42.8 max 70.6; sys_cpu_pct avg 7.9 max 14.1; rss_mb avg 216.1 min 213.8 max 219.3; xu hướng rss 1.08 MB/phút
[645, 735): 18 mẫu; cpu_pct_one_core avg 4.6 max 10.3; sys_cpu_pct avg 3.3 max 8.4; rss_mb avg 129.4 min 81.2 max 220.8; xu hướng rss -118.98 MB/phút
```

```text
File: results/Spike/monitor.csv; 110 mẫu, mỗi 5 giây; t từ -6 tới 539; pid [31608]
rss_mb: Đầu 47.6, max 207.2 (t = 244), cuối 66.5; private_mb max 228.7
cpu_pct_one_core max 62.2; cpu_pct max 3.1; sys_cpu_pct max 63.5; sys_mem_pct max 66.1; handles max 2217
[60, 180): 24 mẫu; cpu_pct_one_core avg 1.9 max 3.4; sys_cpu_pct avg 2.7 max 4.0; rss_mb avg 59.8 min 56.5 max 62.0; xu hướng rss 2.69 MB/phút
[180, 250): 14 mẫu; cpu_pct_one_core avg 41.0 max 62.2; sys_cpu_pct avg 14.0 max 63.5; rss_mb avg 160.6 min 79.0 max 207.2; xu hướng rss 103.84 MB/phút
[250, 310): 12 mẫu; cpu_pct_one_core avg 2.4 max 11.9; sys_cpu_pct avg 3.6 max 14.0; rss_mb avg 203.7 min 203.3 max 204.0; xu hướng rss -0.08 MB/phút
[310, 480): 34 mẫu; cpu_pct_one_core avg 1.9 max 3.1; sys_cpu_pct avg 2.9 max 4.6; rss_mb avg 75.7 min 66.5 max 204.0; xu hướng rss -11.29 MB/phút
```

```text
File: results/Soak/monitor.csv; 167 mẫu, mỗi 5 giây; t từ -3 tới 828; pid [33368]
rss_mb: Đầu 49.1, max 180.8 (t = 433), cuối 67.1; private_mb max 219.6
cpu_pct_one_core max 43.8; cpu_pct max 2.2; sys_cpu_pct max 12.4; sys_mem_pct max 63.8; handles max 1177
[120, 720): 120 mẫu; cpu_pct_one_core avg 26.4 max 43.8; sys_cpu_pct avg 4.4 max 9.2; rss_mb avg 127.0 min 78.6 max 180.8; xu hướng rss 0.54 MB/phút
[120, 420): 60 mẫu; cpu_pct_one_core avg 22.9 max 28.4; sys_cpu_pct avg 4.2 max 7.5; rss_mb avg 135.4 min 91.4 max 180.5; xu hướng rss 18.55 MB/phút
[420, 720): 60 mẫu; cpu_pct_one_core avg 29.9 max 43.8; sys_cpu_pct avg 4.6 max 9.2; rss_mb avg 118.5 min 78.6 max 180.8; xu hướng rss 6.01 MB/phút
```

```text
File: results/Stress_failed_run1/monitor.csv; 139 mẫu, mỗi 5 giây; t từ -28 tới 663; pid [19020]
rss_mb: Đầu 47.6, max 224.5 (t = 533), cuối 217.6; private_mb max 243.0
cpu_pct_one_core max 73.4; cpu_pct max 3.7; sys_cpu_pct max 27.3; sys_mem_pct max 60.4; handles max 2219
[390, 480): 18 mẫu; cpu_pct_one_core avg 28.2 max 40.2; sys_cpu_pct avg 6.5 max 8.1; rss_mb avg 201.6 min 190.5 max 211.9; xu hướng rss 13.35 MB/phút
[510, 600): 18 mẫu; cpu_pct_one_core avg 37.2 max 73.4; sys_cpu_pct avg 9.3 max 27.3; rss_mb avg 218.9 min 211.3 max 224.5; xu hướng rss 1.68 MB/phút
```

- CPU của backend chưa bao giờ chạm một nhân: Lớn nhất 70,6% (Stress), 73,4% (lần hỏng), 62,2% (Spike) của một nhân, theo mẫu 5 giây. Ở bậc 5 trung bình 42,8%.
- CPU toàn máy (`sys_cpu_pct`) lớn nhất 63,5% (Spike, trong đỉnh), các lần khác 12,4% đến 27,3%: Máy chưa hết CPU, nhưng JMeter chạy chung máy nên không tách hẳn được phần chậm do JMeter.
- RAM (`rss_mb`) lớn nhất 224,5 MB (lần hỏng), 223,6 MB (Stress), 207,2 MB (Spike), 180,8 MB (Soak), 168,5 MB (Load). Sau tải RAM giảm về 66 đến 86 MB (Stress, Spike).
- `handles` lớn nhất khoảng 2220 ở Stress và Spike, khoảng 1177 ở Soak: Mỗi thread JMeter giữ một kết nối.
- Soak: Xu hướng RAM cả pha giữ 0,54 MB/phút; RAM đi theo răng cưa (lên 180 MB rồi rơi về 79 MB ở giây khoảng 438), đây là dạng của bộ thu gom rác, không phải tăng đều. CPU trung bình tăng từ 22,9% (5 phút đầu) lên 29,9% (5 phút cuối) của một nhân, tức tăng 30,6% ở cùng RPS.
- Load: Xu hướng RAM 19,37 MB/phút trong pha giữ 5 phút (70 lên 168 MB, chưa thấy lần thu gom nào), nên số này không đo được rò rỉ; Soak dài hơn cho số đáng tin hơn.

## 5. So với ngưỡng đã chốt (`01_workload.md` mục 6)

| Kịch bản | Tiêu chí | Đo được | Kết quả |
|---|---|---|---|
| Load | p95 mỗi label ≤ 800 ms (pha giữ) | Lớn nhất 6 ms (`POST /api/checkout`) | Đạt |
| Load | Error ≤ 1% | 0% | Đạt |
| Stress | Điểm gãy | Bậc 4, 1600 thread (p95 1850 ms) | Bậc 3 (1200 thread) là bậc cao nhất còn đạt |
| Stress | Cách gãy | Thời gian phản hồi tăng, thông lượng chững ở 570 đến 630 RPS; 173 `Connection reset`; không 5xx; backend không dừng | |
| Stress | Hồi phục đạt ngưỡng Load | p95 5 ms, 0 lỗi | Đạt |
| Spike | p95 trước đỉnh ≤ 800 ms | 5 ms | Đạt |
| Spike | Không lỗi kết nối trong đỉnh | 31.834 lỗi `Non HTTP response` | Không đạt |
| Spike | Error ≤ 1% ngoài đỉnh | Từ giây 250, mọi thread: 83,93% trong 30 giây đầu; nhóm nền: 42,34%; từ giây 280: 0% | Tùy CH-analyze-02 |
| Spike | p95 mỗi 30 giây trong 60 giây sau đỉnh ≤ 1,2 × p95 trước đỉnh (6 ms) | 175 ms ([250, 280)), 8,3 ms ([280, 310)) | Không đạt (cả hai khoảng) |
| Soak | p95 ≤ 800 ms, error ≤ 1% | 32 ms, 0% | Đạt |
| Soak | p95 5 phút cuối ≤ 1,2 × 5 phút đầu | 34 / 30 = 1,13 | Đạt |
| Soak | Báo RAM lớn nhất, xu hướng | 180,8 MB; 0,54 MB/phút | |

## 6. Ngưỡng đề xuất

| Mã | Ngưỡng | Giá trị đề xuất | Lý do |
|---|---|---|---|
| NT-01 | RPS ổn định tối đa (workload W3, máy này) | 525 RPS (1200 thread); mức vận hành 425 RPS (960 thread) | Bậc 3 Stress: p95 125 ms, 0 lỗi, RPS đúng ước tính. Soak 960 thread giữ 10 phút: p95 32 ms, 0 lỗi. Từ 1600 thread thông lượng không tăng theo tải (571 so với 704 ước tính) |
| NT-02 | p95 mỗi label, dùng cho kiểm hồi quy | ≤ 20 ms ở 100 thread; ≤ 100 ms ở 960 thread | Đo được 6 ms (Load) và 40 ms (Soak, label chậm nhất) nên còn dư 3,3 lần và 2,5 lần. Ngưỡng 800 ms của slide quá lỏng với hệ thống này: Từ 125 ms (1200 thread) lên 1850 ms (1600 thread) chỉ trong một bậc, 800 ms không báo sớm được |
| NT-03 | Lỗi | 0% lỗi phía kết nối (`Non HTTP response`) tới 1200 thread; error tổng ≤ 0,1% | Mọi lỗi đã gặp đều là lỗi kết nối, không có lỗi chức năng. Lỗi 1% là quá rộng để bắt `Connection reset` (0,06% ở Stress) |
| NT-04 | Số kết nối đồng thời | ≤ 1200 | Khoảng 2000 kết nối: Từ chối kết nối ở 2 trong 3 lần chạy (Spike, Stress lần hỏng) |
| NT-05 | RAM `node.exe` | RSS ≤ 250 MB; xu hướng trong pha giữ Soak ≤ 5 MB/phút | Lớn nhất đo được 224,5 MB; xu hướng Soak 0,54 MB/phút |
| NT-06 | CPU khi Soak | CPU trung bình 5 phút cuối ≤ 1,2 × 5 phút đầu | Hiện tại 29,9 / 22,9 = 1,31: Không đạt. Dấu hiệu chi phí mỗi request tăng theo dữ liệu (GT-02), cần soak dài hơn để biết có ảnh hưởng tới p95 không |

## 7. Điểm nghẽn và giả thuyết nguyên nhân

Phần "Từ log" chỉ dựa trên số liệu ở mục 2 đến 4. Phần "Đối chiếu mã" đọc sau, ghi rõ file và dòng.

### GT-01: Một hàng đợi chung phía server, không phải CPU

Từ log:

- Từ bậc 4, p95 của mọi label và mọi thread group tăng cùng nhau (mục 3.2), và tăng theo thời gian ở cùng số thread: Có hàng đợi dài dần.
- `POST /api/cart` chậm ít hơn hẳn: p95 bậc 4 là 640 ms so với 1655 đến 2108 ms của các label còn lại; bậc 5 là 1119 ms so với 2664 đến 3624 ms. Có một phần chờ mà `POST /api/cart` không phải chịu.
- CPU của `node.exe` ở bậc 4, 5 trung bình 30,0% và 42,8% của một nhân: Tiến trình đang chờ, không phải đang tính.

Đối chiếu mã: `database.js:5` mở một kết nối SQLite duy nhất cho cả server; không đặt `PRAGMA journal_mode` hay `synchronous` (mặc định của SQLite là journal `DELETE`, `synchronous` `FULL`), nên mỗi `INSERT`, `UPDATE` là một giao dịch riêng có ghi đĩa đồng bộ. Một vòng có 3 lệnh ghi DB (`server.js:22-29` đăng ký, `:47-50` đăng nhập, `:301-307` checkout) và 5 lệnh đọc. `POST /api/cart` chỉ thêm vào object `userCarts` trong RAM (`server.js:290-295`), không chạm DB, khớp với việc nó chậm ít nhất. Giả thuyết: Các lệnh trên một kết nối đi tuần tự, nên khi tốc độ ghi vượt khoảng 200 lệnh mỗi giây (mục 3.2: 197 ghi/giây ở bậc 3 còn ổn, 210 đến 220 ở bậc 4 thì gãy) hàng đợi bắt đầu dài ra.

Chưa giải thích được: Spike chịu 312 đến 352 ghi/giây trong 35 giây mà p95 vẫn dưới 30 ms (mục 3.3). Khác biệt với Stress là bảng `users` nhỏ hơn (457 đến 5280 tài khoản so với 15.528 trở lên), nên trần có thể phụ thuộc cả cỡ dữ liệu (GT-02), không chỉ tốc độ ghi.

### GT-02: Chi phí đăng nhập tăng theo số tài khoản

Từ log:

- Cùng 100 thread: Pha hồi phục của Stress (34.007 tài khoản) có `POST /api/login` avg 3,5 ms, p95 5 ms; pha giữ của Load (từ 393 tới khoảng 2000 tài khoản) avg 1,1 ms, p95 2 ms. Các label không đọc theo email gần như không đổi (`GET /api/products/:id` 0,9 so với 0,9 ms; `GET /api/users/me` 0,7 so với 0,7 ms).
- Soak: CPU tăng 30,6% từ 5 phút đầu tới 5 phút cuối ở cùng RPS, trong lúc số tài khoản tăng từ 3689 lên hơn 29.188.

Đối chiếu mã: Bảng `users` không có index cho `email` và `email` không `UNIQUE` (`database.js:50-61`); đăng nhập chạy `SELECT * FROM users WHERE email = ?` (`server.js:35`), tức quét cả bảng. Mỗi vòng thêm một tài khoản, nên mỗi lần đăng nhập đọc nhiều dòng hơn lần trước.

Giới hạn: Ở Soak p95 của login tăng ngang các label khác (12,5% so với 16,7% của sản phẩm), nên trong 10 phút chi phí quét chưa phải phần chính của thời gian phản hồi.

### GT-03: `Connection reset` do kết nối keep-alive hết hạn

Từ log:

- 173 lỗi ở Stress, 63 ở Spike, 374 ở lần hỏng; chỉ ở `GET /api/products/:id`, `POST /api/cart`, `POST /api/checkout`. Trong plan, đây đúng là ba request đứng sau think-time 2 đến 5 giây ("Think 2-5 s after profile", "after first product", "after second product", "after cart").
- Ở Stress, mọi dòng lỗi có `Connect` = 0 (dùng lại kết nối cũ), `elapsed` 1010 đến 1834 ms; lỗi chỉ xuất hiện khi tải cao (từ giây 481).

Đối chiếu cấu hình: Plan bật keep-alive (`HTTPSampler.use_keepalive` = `true`). Node 24.11.0 đóng kết nối rảnh sau 5000 ms (`keepAliveTimeout` mặc định, `server.js:570` không đổi giá trị này). JMeter kiểm lại kết nối rảnh quá 4900 ms trước khi dùng (`httpclient4.validate_after_inactivity` mặc định, `jmeter.properties:445`). Giả thuyết: Think-time gần 5 giây cộng với độ trễ của server khi tải cao (khoảng 1 giây) làm request được gửi đúng lúc server đóng kết nối.

### GT-04: Bão từ chối kết nối khi Spike (và ở lần Stress hỏng)

Từ log:

- Ở Spike, 82,8% dòng `POST /api/register` (request đầu vòng) có `Connect` > 0, tức mất từ 1 ms để mở kết nối; các label khác 1,5% đến 4,1%. Ở Stress, `POST /api/register` chỉ 5,9%. Request đầu vòng mở kết nối mới, và ở Spike việc mở kết nối chậm hẳn (dòng lỗi: `Connect` trung bình 78,6 ms).
- Khi một request bị từ chối, thread sang vòng mới ngay (`on_sample_error` = `startnextloop`), không qua think-time, và lại mở kết nối mới. 1351 thread tạo ra 31.834 lỗi, phần lớn trong 9 giây từ giây 243 tới 251 (trung vị 15 lỗi mỗi thread). Phần lớn số mẫu lỗi là do plan thử lại liên tục, không phải 31.834 khách.
- Nhóm nền cũng bị từ chối (86,69% lỗi trong giây 243 tới 252): Cả server không nhận kết nối mới, không riêng nhóm đỉnh.
- Lần Stress hỏng có cùng hiện tượng ở 2000 thread (giây 574 tới 581); lần chính thức thì không.

Đối chiếu cấu hình và mã: JMeter mặc định đóng kết nối ở đầu mỗi vòng (`httpclient.reset_state_on_thread_group_iteration=true`, `jmeter.properties:104`), nên request đầu vòng luôn mở kết nối mới. Backend gọi `app.listen(PORT)` không truyền `backlog` (`server.js:570`), Node dùng mặc định 511. Giả thuyết: Khi server chậm (giây 235 tới 242, p95 vài giây), kết nối mới xếp hàng quá hàng đợi `listen` và Windows từ chối; mỗi lần từ chối lại sinh thêm một lần kết nối, nên lỗi tự khuếch đại.

Chưa rõ: Vì sao server chậm đột ngột ở giây 235, sau 55 giây chịu tải tốt. Từ log chỉ thấy RAM lên mức cao nhất (207,2 MB) ở giây 244.

### GT-05: Quá tải không có tín hiệu rõ

Không có mẫu nào trả 429 hay 503 ở cả năm lần chạy. Quá tải chỉ thấy qua thời gian phản hồi, `Connection reset` và `Connection refused`. Đối chiếu mã: `server.js` chỉ có `cors` và `bodyParser`, không giới hạn tốc độ hay số request đồng thời.

## 8. Đề xuất tối ưu

Mỗi vòng W3 có 8 lệnh SQL: 3 ghi (đăng ký, `UPDATE` khi đăng nhập, checkout), 5 đọc (đăng nhập, hồ sơ, 2 sản phẩm, đơn hàng). Số cải thiện ghi "ước lượng" là AI tính tay, chưa đo.

| Mã | Làm gì | Ở đâu | Chỉ số kỳ vọng cải thiện | Bao nhiêu |
|---|---|---|---|---|
| O-01 | Thêm `CREATE UNIQUE INDEX idx_users_email ON users(email)` | `database.js`, sau lệnh tạo bảng `users` (dòng 50-61) | `POST /api/login` avg ở bảng lớn; CPU tăng dần khi Soak (GT-02) | Ước lượng: Login avg ở 34.000 tài khoản từ 3,5 ms về khoảng 1,1 ms (mức của Load); CPU Soak 5 phút cuối gần bằng 5 phút đầu (NT-06 đạt). Lưu ý: `UNIQUE` làm đăng ký trùng email trả 500, cần đối chiếu FR-01 |
| O-02 | Bật `PRAGMA journal_mode=WAL` và `PRAGMA synchronous=NORMAL` ngay khi mở DB | `database.js:5` | Thời gian chờ của lệnh ghi; trần thông lượng (GT-01) | Ước lượng: Trần thông lượng tăng, điểm gãy dời lên trên 1600 thread; mức cụ thể phải chạy lại Stress để đo |
| O-03 | Chỉ chạy `UPDATE users SET login_attempts = 0 ...` khi `login_attempts` > 0 hoặc `locked_until` khác `NULL` | `server.js:47-50` | Số lệnh ghi mỗi vòng | 3 xuống 2 lệnh ghi mỗi vòng (giảm 33%). Ở bậc 4: Khoảng 215 xuống 145 lệnh ghi mỗi giây, dưới mức 197 của bậc 3 vốn còn ổn |
| O-04 | Cache sản phẩm theo id trong RAM (5 sản phẩm), xóa cache khi sản phẩm bị sửa | `server.js:159-165` | Số lệnh SQL mỗi vòng; p95 của `GET /api/products/:id` | 8 xuống 6 lệnh SQL mỗi vòng (giảm 25%); `GET /api/products/:id` không còn xếp hàng chờ DB, p95 ở bậc 4 ước lượng gần mức của `POST /api/cart` (640 ms thay vì 1655 ms) |
| O-05 | Tăng `server.keepAliveTimeout` (ví dụ 65.000 ms) và `server.headersTimeout` lớn hơn nó | `server.js:570`, giữ giá trị trả về của `app.listen` | Lỗi `Connection reset` (GT-03) | 173 (Stress) và 63 (Spike) xuống 0 |
| O-06 | Giới hạn số request đang xử lý, vượt thì trả 503 kèm `Retry-After`; truyền `backlog` lớn hơn cho `app.listen` | Middleware mới trước các route trong `server.js`; `server.js:570` | Lỗi `Connection refused` khi Spike (GT-04, GT-05) | Từ chối kết nối chuyển thành 503 trả nhanh, client biết lúc nào thử lại; số request bị từ chối phụ thuộc giới hạn chọn, chưa ước lượng được |
| O-07 | Xóa giỏ của người dùng sau checkout thành công | `server.js:297-309` (`userCarts` khai báo ở `:14`, thêm ở `:290-295`) | RAM khi chạy lâu; đúng FR-08 | Ước lượng: Mỗi giỏ vài trăm byte; Soak có 34.898 lần `POST /api/cart` thành công, tức 34.898 giỏ không bao giờ xóa, khoảng 10 đến 20 MB; xu hướng RAM Soak giảm phần tương ứng |
| O-08 | Chạy nhiều tiến trình Node (`cluster` hoặc PM2) | `server.js` | Thông lượng | AI không khuyến nghị làm trước: CPU backend chưa tới một nhân (mục 4), và nhiều tiến trình cùng ghi một file SQLite sẽ tranh khóa (`SQLITE_BUSY`). Chỉ có ích sau O-01 đến O-03 và khi CPU thành nghẽn |

Đề xuất cho test plan (không phải tối ưu hệ thống):

- P-01: Khi request lỗi kết nối, nghỉ một think-time trước vòng sau (ví dụ If Controller theo `${JMeterThread.last_sample_ok}`), để lỗi không tự khuếch đại (GT-04) và error % phản ánh số khách bị ảnh hưởng.
- P-02: Ghi lại trong report rằng JMeter mở kết nối mới mỗi vòng (`httpclient.reset_state_on_thread_group_iteration`), tức mỗi khách mới là một kết nối mới, khớp mô hình W3.

## 9. Giới hạn của bản phân tích

- JMeter và backend chạy chung máy; cột `Latency` gần bằng `elapsed` nên không tách được thời gian chờ phía JMeter. CPU toàn máy cao nhất 63,5% (Spike) nên phần lớn thời gian máy chưa bão hòa, nhưng mẫu 5 giây có thể bỏ sót đỉnh ngắn.
- `monitor.csv` lấy mẫu 5 giây: Không thấy được hiện tượng dưới 5 giây (ví dụ lúc server chậm đột ngột ở giây 235 của Spike).
- Soak chỉ 10 phút giữ: Xu hướng RAM và CPU chưa đủ để kết luận rò rỉ hay suy giảm dài hạn.
- Giả thuyết ở mục 7 chưa kiểm bằng thí nghiệm. Cách kiểm nhanh nhất: Chạy lại Stress sau từng đề xuất O-01, O-02, O-03 và so điểm gãy.
- Percentile theo GĐ-03 có thể lệch vài ms so với HTML report.

## File

File: `analysis/ai_raw/ai_analyze.py` (chỉ để trong file này, không tạo file thật)

```python
"""Đọc .jtl thô và monitor.csv của HW05, in số liệu cho bản phân tích của AI.

Cách dùng:
  python -I -X utf8 ai_analyze.py jtl <file.jtl> <bề rộng khoảng, giây> [a:b:tên ...]
  python -I -X utf8 ai_analyze.py mon <monitor.csv> <file.jtl> [a:b ...]
  python -I -X utf8 ai_analyze.py extra <file.jtl> [a:b ...]

Cách tính:
- Đọc .jtl bằng pandas (failureMessage có xuống dòng trong ngoặc kép, nên không đếm dòng bằng wc).
- Dòng request: Mọi label trừ "TX W3 customer journey". Dòng TX tính riêng.
- t (giây) = (timeStamp - t0) / 1000, t0 = timeStamp nhỏ nhất của file .jtl.
- Percentile: numpy.percentile mặc định (nội suy tuyến tính), trên cột elapsed, gồm cả dòng lỗi.
- RPS cả lần chạy = số dòng / (max(timeStamp + elapsed) - min(timeStamp)); RPS của cửa sổ [a, b) = số dòng / (b - a).
- Error % = số dòng success = false / số dòng.
- monitor.csv: Căn theo cột time (giờ máy, UTC+7) so với t0 của .jtl; xu hướng RAM = hệ số góc numpy.polyfit bậc 1 của rss_mb theo phút.
"""
import sys
import numpy as np
import pandas as pd

TX = "TX W3 customer journey"
WRITES = ["POST /api/register", "POST /api/login", "POST /api/checkout"]


def load(path):
    df = pd.read_csv(path, dtype={"responseCode": str, "failureMessage": str, "responseMessage": str})
    df["success"] = df["success"].astype(str).str.lower() == "true"
    t0 = df["timeStamp"].min()
    df["t"] = (df["timeStamp"] - t0) / 1000.0
    df["end"] = df["timeStamp"] + df["elapsed"]
    df["grp"] = df["threadName"].str.replace(r" \d+-\d+$", "", regex=True)
    return df


def stats(g):
    e = g["elapsed"].to_numpy()
    span = (g["end"].max() - g["timeStamp"].min()) / 1000.0
    return {
        "n": len(g),
        "err%": round(100.0 * (~g["success"]).sum() / len(g), 2),
        "avg": round(e.mean(), 1),
        "p50": round(np.percentile(e, 50), 1),
        "p90": round(np.percentile(e, 90), 1),
        "p95": round(np.percentile(e, 95), 1),
        "p99": round(np.percentile(e, 99), 1),
        "max": int(e.max()),
        "rps": round(len(g) / span, 2) if span > 0 else None,
    }


def per_label(req, a=None, b=None):
    rows = {lab: stats(g) for lab, g in req.groupby("label")}
    tot = stats(req)
    if a is not None:
        for lab, g in req.groupby("label"):
            rows[lab]["rps"] = round(len(g) / (b - a), 2)
        tot["rps"] = round(len(req) / (b - a), 2)
    rows["TOTAL"] = tot
    print(pd.DataFrame(rows).T.to_string())


def windows(args):
    for spec in args:
        parts = spec.split(":", 2)
        yield float(parts[0]), float(parts[1]), (parts[2] if len(parts) > 2 else "")


def cmd_jtl(path, width, specs):
    df = load(path)
    req = df[df["label"] != TX]
    print("File:", path, "; số dòng:", len(df), "; dòng request:", len(req))
    print("t0 =", pd.to_datetime(df["timeStamp"].min(), unit="ms") + pd.Timedelta(hours=7), "(UTC+7)")
    print("\n### Cả lần chạy, theo label")
    per_label(req)
    tx = df[df["label"] == TX]
    if len(tx):
        print(f"\nTX: {len(tx)} dòng, lỗi {(~tx['success']).sum()} ({100.0 * (~tx['success']).mean():.2f}%)")
    print("\n### Lỗi theo label | responseCode | responseMessage")
    bad = req[~req["success"]]
    if bad.empty:
        print("Không có dòng lỗi")
    else:
        key = bad["label"] + " | " + bad["responseCode"].fillna("") + " | " + bad["responseMessage"].fillna("").str.slice(0, 100)
        print(key.value_counts().to_string())
        print("Lỗi đầu tiên ở t =", round(bad["t"].min(), 1), "; cuối ở t =", round(bad["t"].max(), 1))
    print(f"\n### Theo thời gian, khoảng {width} giây (threads = max allThreads trong khoảng)")
    r = req.assign(bin=(req["t"] // width * width).astype(int))
    out = r.groupby("bin").agg(
        n=("elapsed", "size"),
        threads=("allThreads", "max"),
        err=("success", lambda s: round(100.0 * (~s).sum() / len(s), 2)),
        avg=("elapsed", "mean"),
        p95=("elapsed", lambda e: np.percentile(e, 95)),
        maxrt=("elapsed", "max"),
    )
    out["rps"] = (out["n"] / width).round(1)
    out["avg"] = out["avg"].round(1)
    out["p95"] = out["p95"].round(1)
    print(out.to_string())
    for a, b, name in windows(specs):
        w = req[(req["t"] >= a) & (req["t"] < b)]
        print(f"\n### {name}: t trong [{a:g}, {b:g})")
        if w.empty:
            print("Không có mẫu")
        else:
            per_label(w, a, b)


def cmd_mon(path, jtl, specs):
    t0 = pd.read_csv(jtl, usecols=["timeStamp"])["timeStamp"].min()
    t0 = pd.to_datetime(t0, unit="ms") + pd.Timedelta(hours=7)
    m = pd.read_csv(path)
    m["t"] = (pd.to_datetime(m["time"]) - t0).dt.total_seconds().round()
    print(f"File: {path}; {len(m)} mẫu, mỗi {m['elapsed_s'].diff().median():g} giây; t từ {m['t'].min():g} tới {m['t'].max():g}; pid {list(m['pid'].unique())}")
    i = m["rss_mb"].idxmax()
    print(f"rss_mb: Đầu {m['rss_mb'].iloc[0]}, max {m['rss_mb'].max()} (t = {m['t'][i]:g}), cuối {m['rss_mb'].iloc[-1]}; private_mb max {m['private_mb'].max()}")
    print(f"cpu_pct_one_core max {m['cpu_pct_one_core'].max()}; cpu_pct max {m['cpu_pct'].max()}; sys_cpu_pct max {m['sys_cpu_pct'].max()}; sys_mem_pct max {m['sys_mem_pct'].max()}; handles max {m['handles'].max()}")
    for a, b, _ in windows(specs):
        w = m[(m["t"] >= a) & (m["t"] < b)]
        if len(w) < 3:
            print(f"[{a:g}, {b:g}): Ít hơn 3 mẫu")
            continue
        slope = np.polyfit(w["t"] / 60.0, w["rss_mb"], 1)[0]
        print(f"[{a:g}, {b:g}): {len(w)} mẫu; cpu_pct_one_core avg {w['cpu_pct_one_core'].mean():.1f} max {w['cpu_pct_one_core'].max()};"
              f" sys_cpu_pct avg {w['sys_cpu_pct'].mean():.1f} max {w['sys_cpu_pct'].max()}; rss_mb avg {w['rss_mb'].mean():.1f}"
              f" min {w['rss_mb'].min()} max {w['rss_mb'].max()}; xu hướng rss {slope:.2f} MB/phút")
    print("\nMỗi 4 mẫu một dòng:")
    print(m[["t", "cpu_pct_one_core", "rss_mb", "private_mb", "handles", "sys_cpu_pct"]].iloc[::4].to_string(index=False))


def cmd_extra(path, specs):
    df = load(path)
    req = df[df["label"] != TX]
    print("File:", path)
    print("\n### Tỉ lệ dòng có Connect > 0 (mở kết nối mới), theo label")
    print(req.groupby("label")["Connect"].apply(lambda c: round((c > 0).mean(), 3)).to_string())
    bad = req[~req["success"]]
    if len(bad):
        print("\n### Dòng lỗi: elapsed, Connect")
        print(bad[["elapsed", "Connect"]].describe().round(1).to_string())
        print("\n### Lỗi theo thread group")
        print(bad.groupby("grp").size().to_string())
        per_thread = bad.groupby("threadName").size()
        print(f"Số thread có ít nhất 1 lỗi: {len(per_thread)}; lỗi mỗi thread: trung vị {per_thread.median():g}, max {per_thread.max()}")
        print("\n### Lỗi mỗi giây quanh lúc có lỗi")
        s = bad["t"].astype(int).value_counts().sort_index()
        print(s.to_string())
    tx = df[df["label"] == TX]
    if len(tx):
        print("\n### TX theo thread group: số dòng, số dòng thành công")
        print(tx.groupby("grp")["success"].agg(["size", "sum"]).to_string())
    reg = req[(req["label"] == "POST /api/register") & req["success"]].sort_values("t")
    print(f"\nĐăng ký thành công: {len(reg)}; tổng dòng POST /api/register: {(req['label'] == 'POST /api/register').sum()}")
    print("\n### Cửa sổ: tài khoản đã có (2 seed + đăng ký thành công trước a), ghi/giây, login/giây, p95 theo thread group")
    for a, b, _ in windows(specs):
        w = req[(req["t"] >= a) & (req["t"] < b)]
        if w.empty:
            continue
        lg = w[w["label"] == "POST /api/login"]
        users = int((reg["t"] < a).sum()) + 2
        writes = w["label"].isin(WRITES).sum() / (b - a)
        line = (f"[{a:g}, {b:g}): threads {w['allThreads'].max()}; rps {len(w) / (b - a):.0f}; ghi/giây {writes:.0f};"
                f" login/giây {len(lg) / (b - a):.0f}; tài khoản {users}; p95 {np.percentile(w['elapsed'], 95):.1f};"
                f" login p95 {np.percentile(lg['elapsed'], 95) if len(lg) else float('nan'):.1f}; err {100.0 * (~w['success']).mean():.2f}%")
        for g, gw in w.groupby("grp"):
            line += f" | {g}: n {len(gw)}, p95 {np.percentile(gw['elapsed'], 95):.1f}, err {100.0 * (~gw['success']).mean():.2f}%"
        print(line)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "jtl":
        cmd_jtl(sys.argv[2], int(sys.argv[3]), sys.argv[4:])
    elif mode == "mon":
        cmd_mon(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif mode == "extra":
        cmd_extra(sys.argv[2], sys.argv[3:])
```
