# Demo nhóm auth-heavy của W3 analyze: Phân tích `.jtl` lần chạy DemoAuth (bản AI)

- Bước: `analyze`, kịch bản DemoAuth (kiểu Load)
- Thời gian tạo: 2026-12-01 16:19 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`)
- Căn cứ: `demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl` (15.406 dòng dữ liệu); `demo/auth-heavy/results/DemoAuth/monitor.csv` (51 dòng dữ liệu); `demo/auth-heavy/01_workload.md` (tham số, ngưỡng, đặc điểm hệ thống); `demo/auth-heavy/02_review.md` (ghi chú cho bước phân tích); plan `demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx` (cấu hình HTTP, thread group); `eshop-sut/backend/server.js`, `database.js`, `package.json`, `node_modules/sqlite3/package.json` (commit `85af3ba`, D3); `C:\tools\apache-jmeter-5.6.3\bin\jmeter.properties` dòng 584; giờ sửa file của 2 ảnh trong thư mục kết quả (lệnh `stat`, không mở ảnh)
- Không đọc: `03_results.md`, `html/` (gồm `statistics.json`), `jmeter.log` của lần chạy, kết quả của `summarize_jtl.py`, bài phân tích của Load W3 (phạm vi chỉ DemoAuth)
- Đã sửa trước khi giao: 2 chỗ, lúc 16:22, sau khi đối chiếu lại số dòng mã và bảng theo khoảng 30 giây: Mục 7 O-02 sửa `server.js:68` thành `server.js:70` (dòng `SELECT` của `forgot-password`); mục 6 dòng ngưỡng hồi quy p95 sửa p95 khoảng xấu nhất của `me` từ 2 ms thành 3 ms (khoảng giây 0 tới 30)

## Giả định

- GĐ-01: Cột `timeStamp` là giờ bắt đầu mẫu. Căn cứ: `jmeter.properties:584` có `sampleresult.timestamp.start=true`.
- GĐ-02: Mốc 0 của lần chạy là `timeStamp` nhỏ nhất (mẫu đầu, 16:01:06,038 UTC+7). Thread 1 gửi request đầu ngay khi bắt đầu nên mốc này lệch giờ bắt đầu thread group dưới 0,1 giây.
- GĐ-03: Pha giữ là các mẫu **bắt đầu** trong [60, 240) giây, theo `01_workload.md` mục 6 (giây 60 tới 240). Thread cuối (1-100) gửi request đầu ở giây 59,317, nên từ giây 60 đủ 100 thread.
- GĐ-04: Dòng TX nhận theo label `TX DemoAuth journey`; Total tính trên 3 label request, không gồm TX (`01_workload.md` mục 6).
- GĐ-05: Giờ trong `monitor.csv` là giờ máy UTC+7 (lệnh `date` trả `SEAST`), chính xác tới giây; gióng với `.jtl` theo mốc ở GĐ-02 nên lệch tới 1 giây.

## Câu hỏi cho sinh viên

- CH-analyze-01: Ngưỡng hồi quy ở mục 7 (p95 register ≤ 20 ms, login và `me` ≤ 10 ms, lỗi 0%, RPS pha giữ ≥ 52) dùng thế nào. Phương án: a. Giữ ngưỡng đạt của `01_workload.md` (p95 ≤ 800 ms, lỗi ≤ 1%) để kết luận, ngưỡng hồi quy chỉ ghi để so lần chạy sau trên cùng máy; b. Thay ngưỡng đạt bằng ngưỡng hồi quy; c. Không dùng ngưỡng hồi quy. Đề xuất: a, vì ngưỡng đạt đã chốt từ trước khi chạy, còn ngưỡng hồi quy rút từ đúng một lần chạy nên chỉ dùng để phát hiện chậm đi.
- CH-analyze-02: Cụm mẫu chậm ở giây 152 tới 157 (mục 3.2) có trùng lúc sinh viên chụp ảnh Task Manager không. File `demoauth_running_taskmanager.png` lưu lúc 16:03:41,12, tức giây 155,1 của lần chạy. Phương án: a. Trùng, ghi là nhiễu do thao tác của người chạy; b. Không trùng, cần tìm nguyên nhân khác (Windows Update, phần mềm diệt virus, tác vụ nền). Đề xuất: Chỉ sinh viên biết; AI nghiêng về a vì giờ lưu ảnh nằm giữa cụm và CPU toàn máy lên 12,4% đúng khoảng đó.

## 1. Cách đọc log

- Đọc `.jtl` (CSV, có dòng tiêu đề) bằng pandas, script tự viết `analyze_demoauth.py` và `analyze_demoauth_extra.py` (chép nguyên văn ở mục 10). Không dùng `summarize_jtl.py`.
- Lệnh, từ thư mục gốc `HW05`:

  ```
  python -I -X utf8 analyze_demoauth.py demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl demo/auth-heavy/results/DemoAuth/monitor.csv
  python -I -X utf8 analyze_demoauth_extra.py demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl
  ```

- Lọc: Không có setUp Thread Group nên không bỏ dòng nào. Dòng TX tách riêng (GĐ-04). Mẫu lỗi vẫn tính vào thời gian phản hồi (lần này không có mẫu lỗi).
- Percentile: Cách nearest-rank, phần tử thứ `ceil(p/100 × n)` của cột `elapsed` đã sắp xếp. Cách này có thể lệch 1 ms so với cách nội suy của HTML report JMeter ở vài percentile.
- RPS: Số mẫu chia cho độ dài khoảng. Cả lần chạy: Từ `timeStamp` nhỏ nhất tới `timeStamp + elapsed` lớn nhất (239,975 giây, làm tròn 240,0). Pha giữ: 180 giây.
- `monitor.csv`: Đọc mọi cột; xu hướng RAM tính bằng hồi quy tuyến tính (`numpy.polyfit` bậc 1) theo phút.

## 2. Số liệu

### 2.1 Cả lần chạy (giây 0 tới 240)

Nguồn: `.jtl`, mọi dòng; cột `elapsed`, `success`; nhóm theo `label`. Đơn vị ms, RPS là mẫu mỗi giây.

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 3882 | 0 | 0.0 | 3.77 | 2 | 3 | 5 | 6 | 16 | 129 | 16.18 |
| POST /api/login | 3842 | 0 | 0.0 | 1.19 | 0 | 1 | 2 | 2 | 4 | 22 | 16.01 |
| GET /api/users/me | 3841 | 0 | 0.0 | 0.73 | 0 | 1 | 1 | 2 | 3 | 19 | 16.01 |
| Total (3 request) | 11565 | 0 | 0.0 | 1.90 | 0 | 1 | 4 | 5 | 8 | 129 | 48.19 |
| TX DemoAuth journey (tham khảo) | 3841 | 0 | 0.0 | 5.69 | 2 | 5 | 8 | 9 | 20 | 137 | 16.01 |

### 2.2 Pha giữ (mẫu bắt đầu trong [60, 240) giây)

Nguồn: Như 2.1, lọc `timeStamp` theo GĐ-03.

| Label | Mẫu | Lỗi | Error % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| POST /api/register | 3274 | 0 | 0.0 | 3.66 | 2 | 3 | 5 | 6 | 16 | 26 | 18.19 |
| POST /api/login | 3266 | 0 | 0.0 | 1.16 | 0 | 1 | 2 | 2 | 4 | 22 | 18.14 |
| GET /api/users/me | 3265 | 0 | 0.0 | 0.70 | 0 | 1 | 1 | 1 | 3 | 19 | 18.14 |
| Total (3 request) | 9805 | 0 | 0.0 | 1.84 | 0 | 1 | 4 | 5 | 8 | 26 | 54.47 |
| TX DemoAuth journey (tham khảo) | 3233 | 0 | 0.0 | 5.52 | 2 | 5 | 8 | 9 | 20 | 32 | 17.96 |

### 2.3 So với ngưỡng (`01_workload.md` mục 6)

| Điều kiện | Ngưỡng | Đo được (pha giữ) | Kết quả |
|---|---|---|---|
| p95 `POST /api/register` | ≤ 800 ms | 6 ms | Đạt |
| p95 `POST /api/login` | ≤ 800 ms | 2 ms | Đạt |
| p95 `GET /api/users/me` | ≤ 800 ms | 1 ms | Đạt |
| Error % | ≤ 1% | 0% (0 trên 9.805 mẫu; cả lần chạy 0 trên 11.565) | Đạt |
| Backend không dừng | | `monitor.csv` chỉ có một PID 31324 từ 16:00:57 tới 16:05:08; mọi mẫu có `responseCode` 200 | Đạt |
| Không có 403 ở `POST /api/login` | | `responseCode` của 11.565 mẫu request đều là 200 | Đạt |

### 2.4 Lỗi

Nguồn: Dòng có `success` = `false`. Không có dòng nào. Phân bố `responseCode` (3 label request): `200` 11.565 mẫu. Không có lỗi khóa tài khoản (403 ở login), không có lỗi token (401, 403 ở `me`), không có lỗi kết nối.

### 2.5 So với ước tính của `01_workload.md` mục 5

| Đại lượng | Ước tính | Đo được | Nguồn và cách tính |
|---|---|---|---|
| RPS pha giữ | khoảng 54,5 | 54,47 | Mục 2.2, dòng Total |
| Register mỗi giây | khoảng 18,2 | 18,19 | Mục 2.2, `POST /api/register` |
| Số mẫu không gồm TX | khoảng 11.450 | 11.565 | Mục 2.1, Total |
| Tài khoản mới (register thành công) | khoảng 3.820 | 3.882 | Số dòng `POST /api/register` có `success` = `true` |
| Dòng TX | khoảng 3.720 | 3.841 | Số dòng label `TX DemoAuth journey` |
| Cỡ `.jtl` | 2 tới 3,8 MB | 2.131.206 byte (khoảng 2,1 MB, 138 byte mỗi dòng) | `ls -la`; chia cho 15.406 dòng |

- Vòng bị cắt khi hết `duration`: 3.882 register so với 3.841 dòng TX, chênh 41 (ước tính khoảng 100, GĐ-06 của `01_workload.md`). 40 vòng bị cắt sau register (trong think-time 1 đến 3 giây), 1 vòng bị cắt giữa login và `me` (3.842 login, 3.841 `me`).
- Mô hình đóng khớp: RPS đo được bằng ước tính trong khoảng 0,1%, nghĩa là thời gian phản hồi không làm chậm vòng lặp; tải do think-time quyết định.

## 3. Diễn biến theo thời gian

### 3.1 Theo khoảng 30 giây

Nguồn: `.jtl`, nhóm theo `floor(t / 30) × 30` với `t` là giây từ mốc 0 (GĐ-02) tính theo `timeStamp`; `threads_max` là giá trị lớn nhất của cột `allThreads`; `req` không gồm TX. Đơn vị ms.

```
 from_s  threads_max  req   rps  err  reg_avg  reg_p95  reg_max  login_avg  login_p95  login_max  me_avg  me_p95  me_max
      0           55  470 15.67    0     6.30     13.0      129       1.77        3.0          6    1.15     3.0       5
     30          100 1290 43.00    0     3.66      6.0       12       1.21        2.0          6    0.77     2.0       8
     60          100 1649 54.97    0     3.61      6.0       16       1.19        2.0         15    0.81     2.0      10
     90          100 1621 54.03    0     3.60      5.0       13       1.12        2.0          5    0.68     1.0       4
    120          100 1616 53.87    0     3.47      5.0       14       1.13        2.0          5    0.67     1.0       6
    150          100 1617 53.90    0     4.61     18.0       26       1.25        3.0         22    0.72     2.0      19
    180          100 1656 55.20    0     3.25      5.0       12       1.11        2.0          6    0.70     1.0       7
    210          100 1646 54.87    0     3.44      6.0       16       1.16        2.0          9    0.62     1.0       7
```

- Ramp-up (giây 0 tới 60): RPS tăng 15,67 rồi 43,00 theo số thread. Register ở khoảng đầu chậm hơn (avg 6,30 ms, max 129 ms): Mẫu 129 ms là request đầu tiên của lần chạy (thread 1-1, `Connect` 20 ms); các mẫu 22 đến 26 ms ở giây 3 tới 7 là register đầu của các thread 7 tới 13. Đây là chi phí khởi động (kết nối mới, lần đầu chạy câu lệnh), không phải do tải.
- Pha giữ: RPS ổn định 53,87 tới 55,20; p95 register 5 đến 6 ms, login 2 ms, `me` 1 đến 2 ms, trừ khoảng 150 tới 180.
- Không thấy xu hướng chậm dần theo thời gian: Avg register của khoảng 210 (3,44 ms) thấp hơn khoảng 60 (3,61 ms).

### 3.2 Cụm mẫu chậm ở giây 152 tới 157

Nguồn: `analyze_demoauth_extra.py`, các mẫu có `elapsed` ≥ 10 ms; `monitor.csv` cột `sys_cpu_pct`.

- Số mẫu ≥ 10 ms theo giây (chỉ giây có từ 3 mẫu): Giây 152: 12, 153: 11, 154: 4, 155: 4, 156: 5, 157: 3, 161: 3. Ngoài các giây này không có giây nào từ 3 mẫu chậm trở lên.
- Trong giây 150 tới 156 có 32 mẫu ≥ 10 ms: 26 register, 5 login, 1 `me`. Register chiếm phần lớn trong khi ba label có số mẫu mỗi giây gần bằng nhau.
- Các mẫu này có `Connect` 0 đến 2 ms và `Latency` bằng `elapsed`: Thời gian nằm ở phía server hoặc máy, không ở bước mở kết nối.
- `sys_cpu_pct` của dòng 16:03:43 (khoảng giây 152 tới 157) là 12,4%, cao nhất cả lần chạy (trung bình 4,53%). CPU của `node.exe` cùng khoảng là 7,5% một lõi, trong mức bình thường (3,1 tới 8,8%).
- File `demoauth_running_taskmanager.png` có giờ sửa 16:03:41,12 (lệnh `stat`), tức giây 155,1.
- Giả thuyết (chưa có bằng chứng trực tiếp): Thao tác chụp và lưu ảnh làm máy bận CPU và đĩa vài giây; register chịu nhiều nhất vì phải chờ ghi DB xong mới trả lời (mục 6). Xem CH-analyze-02.
- Ảnh hưởng: p95 register của khoảng 150 tới 180 lên 18 ms; p95 cả pha giữ vẫn 6 ms. Không ảnh hưởng kết luận đạt ngưỡng.

### 3.3 Số thread

Nguồn: Cột `allThreads`, lấy giá trị lớn nhất theo từng giây; giờ mẫu đầu của từng `threadName`.

- Thread 1-1 gửi request đầu ở giây 0,089, thread 1-100 ở giây 59,317; mỗi thread cách nhau khoảng 0,6 giây (60 / 100), đúng ramp-up.
- `allThreads` = 100 suốt giây 61 tới 234 (min 100, max 100): Không thread nào dừng sớm, không hết dòng CSV (`01_workload.md` mục 8).
- Mọi thread có mẫu kết thúc sau giây 235. `allThreads` giảm từ giây 236 (95, 87, 69, 38 ở giây 236 tới 239) do hết `duration` 240 giây.
- Cột `allThreads` đạt 100 từ giây 56, sớm hơn lúc thread 1-100 gửi request đầu (giây 59,3). AI không xác định được vì sao; không ảnh hưởng vì pha giữ bắt đầu từ giây 60.

### 3.4 Login theo số tài khoản trong bảng `users`

`01_workload.md` mục 2 đặc điểm 2 dự kiến login chậm dần vì `SELECT * FROM users WHERE email = ?` quét cả bảng (`server.js:35`, `database.js:50-61` không có index trên `email`).

Nguồn: Số tài khoản lúc login bắt đầu = 2 (seed) + số register thành công đã kết thúc trước đó (so `timeStamp` của login với `timeStamp + elapsed` của register). Đơn vị ms.

| Tài khoản trong bảng | Mẫu login | Avg | p50 | p95 | Max |
|---|---|---|---|---|---|
| 1 tới 500 | 468 | 1.43 | 1 | 3 | 6 |
| 501 tới 1000 | 491 | 1.18 | 1 | 2 | 15 |
| 1001 tới 1500 | 500 | 1.11 | 1 | 2 | 6 |
| 1501 tới 2000 | 498 | 1.12 | 1 | 2 | 5 |
| 2001 tới 2500 | 508 | 1.33 | 1 | 3 | 22 |
| 2501 tới 3000 | 497 | 1.07 | 1 | 2 | 7 |
| 3001 tới 3500 | 493 | 1.12 | 1 | 2 | 6 |
| 3501 tới 3884 | 387 | 1.16 | 1 | 2 | 9 |

- Hệ số tương quan Pearson giữa số tài khoản và `elapsed` của login: -0,060; hệ số góc -0,051 ms mỗi 1.000 tài khoản. Không thấy login chậm dần tới 3.884 dòng.
- Nhóm 2001 tới 2500 có p95 3 ms và max 22 ms vì chứa cụm giây 152 tới 157 (mục 3.2), không phải do cỡ bảng.
- Ở cỡ bảng này, chi phí quét bảng nhỏ hơn độ phân giải 1 ms của cột `elapsed`. Từ dữ liệu này không suy ra được bảng lớn cỡ nào thì quét bảng thành đáng kể.

### 3.5 Kết nối

Nguồn: Cột `Connect`; khoảng nghỉ = `timeStamp` của mẫu trừ `timeStamp + elapsed` của mẫu trước cùng thread.

- Mẫu có `Connect` > 0: 365 (register 266, login 99, `me` 0). Bỏ mẫu đầu của mỗi thread thì còn 271 (register 172, login 99). `Connect` làm tròn tới ms nên lần mở kết nối dưới 1 ms ghi là 0; số lần mở kết nối thật có thể nhiều hơn.
- Ở 271 mẫu đó, `Connect` avg 1,13 ms, max 3 ms; khoảng nghỉ trước đó từ 1,034 tới 4,999 giây. Plan bật `use_keepalive` ở cả 3 request; backend gọi `app.listen` không đặt `keepAliveTimeout` (`server.js:570`). Khoảng nghỉ ngắn nhất (1 giây) cho thấy không phải mọi lần mở lại đều do server đóng kết nối nghỉ; AI không xác định được nguyên nhân từ log.
- Ảnh hưởng nhỏ: Register có `Connect` > 0 avg 4,72 ms so với 3,64 ms khi `Connect` = 0; login 2,35 so với 1,16 ms. 271 mẫu là 2,4% số mẫu request.

### 3.6 Cỡ response

Nguồn: Cột `bytes`, trung bình theo label: Register 318,7; login 659,8; `me` 473,0 byte.

## 4. Tài nguyên (`monitor.csv`)

Nguồn: `monitor.csv`, PID 31324, mỗi 5 giây, 51 dòng từ 16:00:57 tới 16:05:08; dòng trong lần chạy (giây 0 tới 240 theo GĐ-05): 48 dòng. `cpu_pct` chia cho số luồng CPU logic; `cpu_pct_one_core` theo một lõi; `private_mb` gần với cột Memory của Task Manager (theo docstring `monitor_process.py`).

| Chỉ số | Min | Max | Trung bình | Ghi chú |
|---|---|---|---|---|
| CPU `node.exe`, % toàn máy (`cpu_pct`) | 0.0 | 0.4 | 0.21 | Cả file |
| CPU `node.exe`, % một lõi (`cpu_pct_one_core`) | 0.0 | 8.8 | 4.23 | Cả file; trong lần chạy avg 4,45, max 8,8 |
| RAM working set (`rss_mb`) | 47.8 | 118.2 | 91.07 | |
| RAM riêng (`private_mb`) | 58.6 | 142.9 | 112.82 | |
| CPU toàn máy (`sys_cpu_pct`) | 2.5 | 12.4 | 4.53 | Max ở dòng 16:03:43 (mục 3.2) |
| RAM toàn máy (`sys_mem_pct`) | 73.6 | 79.2 | 76.57 | |
| Handle | 216 | 317 | 297.98 | |

- CPU: Backend dùng tối đa 8,8% một lõi ở 54,5 RPS, còn rất xa mức bão hòa của một lõi (Node xử lý JavaScript trên một luồng).
- RAM: `private_mb` tăng từ 58,6 MB (trước khi chạy) lên khoảng 139 MB ở giây 107 tới 160, rồi đi ngang 141,6 tới 142,9 MB từ giây 160 tới hết. Xu hướng tuyến tính:

  | Khoảng (giây) | Điểm | `rss_mb` MB/phút | `private_mb` MB/phút |
  |---|---|---|---|
  | 60 tới 240 | 36 | 17.61 | 18.02 |
  | 60 tới 160 | 20 | 33.94 | 40.40 |
  | 160 tới 240 | 16 | 0.49 | 0.61 |

  Con số 18 MB/phút của cả pha giữ gộp đoạn tăng và đoạn đi ngang nên không dùng được để kết luận rò rỉ. 80 giây cuối gần như phẳng (0,6 MB/phút). Pha giữ 180 giây quá ngắn để kết luận về rò rỉ bộ nhớ; cần chạy soak.
- Sau khi hết tải (dòng 16:05:08), RAM giữ ở 117,6 / 142,5 MB, chưa trả lại hệ điều hành; `monitor.csv` dừng ngay sau đó nên không thấy diễn biến tiếp.
- Handle: 216 trước khi chạy, tăng đều trong ramp-up lên 316 ở giây 61, giữ 316 tới 317 suốt pha giữ, về 216 ở dòng cuối. Chênh 100 bằng số thread: Mỗi thread giữ một kết nối keep-alive tới backend.

## 5. Điểm nghẽn và giả thuyết nguyên nhân

Ở 100 thread (54,5 RPS) **không có điểm nghẽn**: 0 lỗi, p95 mọi label ≤ 6 ms, CPU backend ≤ 8,8% một lõi, RPS đúng bằng mức think-time cho phép. Lần chạy không cho biết hệ thống chịu được tối đa bao nhiêu.

Chỗ chậm nhất tương đối là `POST /api/register`: Avg pha giữ 3,66 ms, gấp khoảng 3,2 lần login (1,16 ms) và 5,2 lần `me` (0,70 ms). Giả thuyết dựa trên mã (D3):

1. Register chờ ghi DB xong: `server.js:22-29` gọi `db.run("INSERT ...")` và chỉ trả lời trong callback. `database.js` không đặt `PRAGMA` nào, SQLite chạy chế độ journal mặc định; mỗi INSERT là một transaction tự commit, phải ghi file journal và đồng bộ xuống đĩa trước khi callback chạy.
2. Login không chờ ghi: `server.js:47-50` gọi `db.run("UPDATE ...")` không có callback rồi trả lời ngay ở dòng 51-52. Thời gian login chỉ gồm `SELECT` và ký JWT, nên login nhanh dù cũng là request ghi.
3. `me` chỉ kiểm JWT và đọc theo khóa chính (`server.js:100-116`).
4. Register nhạy với đĩa nên chịu cụm chậm giây 152 tới 157 nhiều nhất (mục 3.2). Đây là quan sát phù hợp với giả thuyết 1, không phải bằng chứng.

Điểm có thể thành nghẽn ở tải cao hơn (chưa thấy trong lần chạy này):

- Mọi thao tác DB đi qua một kết nối SQLite (`database.js:5`); số lần ghi mỗi vòng là 2 (INSERT, UPDATE), tức khoảng 36 lần ghi mỗi giây ở pha giữ.
- Login quét cả bảng `users` (mục 3.3): Chi phí tăng theo số tài khoản; ở 3.884 dòng chưa đo được.
- Mật khẩu so bằng chuỗi thường (`server.js:46`), không băm. Nếu sau này sửa lỗi bảo mật này bằng hàm băm chậm (bcrypt và tương tự), login sẽ chậm hơn nhiều và ngưỡng ở mục 6 phải đo lại.

Ước lượng thô (chưa đo, không dùng làm ngưỡng): Nếu CPU của `node.exe` tăng tuyến tính theo RPS, một lõi bão hòa ở khoảng 54,5 × 100 / 4,45 ≈ 1.200 RPS. Con số này bỏ qua giới hạn ghi đĩa của SQLite và tranh CPU với JMeter trên cùng máy, nên mức thật có thể thấp hơn nhiều. Muốn biết phải chạy stress.

## 6. Ngưỡng đề xuất

| Chỉ số | Đề xuất | Lý do |
|---|---|---|
| Ngưỡng đạt p95 mỗi label, error % | Giữ ≤ 800 ms, ≤ 1% (`01_workload.md` mục 6) | Đã chốt trước khi chạy; lần chạy đạt với khoảng cách rất xa |
| Ngưỡng hồi quy p95 (cùng tham số, cùng máy) | Register ≤ 20 ms; login ≤ 10 ms; `me` ≤ 10 ms | Register: p95 khoảng 30 giây xấu nhất là 18 ms (mục 3.1), đặt 20 ms để chịu được nhiễu cỡ cụm giây 152 tới 157. Login, `me`: p95 khoảng xấu nhất đều 3 ms, max 22 và 19 ms; 10 ms gấp hơn 3 lần p95 xấu nhất |
| Ngưỡng hồi quy error % | 0% | Lần chạy có 0 lỗi; bất kỳ lỗi nào cũng là thay đổi hành vi |
| RPS pha giữ | ≥ 52 (khoảng 95% của 54,5) | Ở mô hình đóng, RPS do think-time quyết định (mục 2.5); RPS thấp hơn nghĩa là thời gian phản hồi đã làm chậm vòng lặp hoặc thread dừng sớm. Đây là kiểm tra tải đã tạo đủ, không phải năng lực tối đa |
| RPS ổn định tối đa | Chưa xác định; tối thiểu 54,5 RPS (18,2 vòng mỗi giây) với 0 lỗi | Không thấy bão hòa (mục 5) |
| Trần bộ nhớ `private_mb` | Báo động khi vượt 200 MB trong một lần chạy cùng tham số | Đi ngang ở 141,6 tới 142,9 MB (mục 4); 200 MB là khoảng 1,4 lần mức đi ngang. Chỉ để phát hiện thay đổi, không thay cho soak |

Xem CH-analyze-01.

## 7. Đề xuất tối ưu

Ở tải này hệ thống đã đạt ngưỡng xa, nên các đề xuất dưới đây nhằm giảm chi phí ghi DB và chuẩn bị cho tải cao hơn, không để sửa một vi phạm ngưỡng nào. Mọi mức cải thiện là ước lượng, chưa đo.

### O-01: Bật WAL cho SQLite

- Làm gì: Sau khi mở kết nối, chạy `PRAGMA journal_mode = WAL` và `PRAGMA synchronous = NORMAL`.
- Ở đâu: `database.js:5-11` (callback mở DB) hoặc đầu `initDatabase()` (`database.js:13-14`).
- Kỳ vọng: Giảm thời gian commit của INSERT ở `POST /api/register`, vì WAL ghi nối vào một file và ở `synchronous = NORMAL` không đồng bộ đĩa ở mỗi commit. Chỉ số: Avg và p95 register. Mức: Không quá phần chênh giữa register và login, khoảng 2,5 ms avg (3,66 so với 1,16 ms ở pha giữ), nếu phần chênh đó đúng là do commit (giả thuyết 1 mục 5). Có thể giảm cả độ nhạy với đĩa như cụm giây 152 tới 157.
- Đánh đổi: Ở `synchronous = NORMAL`, mất điện có thể mất các transaction cuối. Với DB bị xóa và seed lại mỗi lần bật (`database.js:13-21`) thì không quan trọng; ở hệ thống thật cần cân nhắc.

### O-02: Index UNIQUE trên `users.email`

- Làm gì: `CREATE UNIQUE INDEX idx_users_email ON users(email)` sau khi tạo bảng, hoặc khai báo `email TEXT UNIQUE`.
- Ở đâu: `database.js:50-61`.
- Kỳ vọng: `SELECT * FROM users WHERE email = ?` (`server.js:35`, cũng dùng ở `forgot-password` `server.js:70`) tìm theo index thay vì quét bảng, chi phí gần như không đổi khi bảng lớn lên. Ở lần chạy này login không cải thiện đo được (p95 2 ms, không tương quan với cỡ bảng, mục 3.4). Lợi ích ở bảng lớn hơn nhiều, chưa đo được mức.
- Đi kèm: UNIQUE chặn email trùng ở tầng DB, tức một phần của FR-01 mà register hiện không kiểm (`01_workload.md` đặc điểm 3). Mã hiện tại sẽ trả 500 khi INSERT trùng (`server.js:26`); cần xử lý mã trả về theo đặc tả. Mỗi INSERT phải cập nhật thêm index nên register có thể chậm thêm một chút.

### O-03: Bỏ UPDATE không cần thiết khi login đúng

- Làm gì: Chỉ chạy `UPDATE users SET login_attempts = 0, locked_until = NULL` khi `user.login_attempts > 0` hoặc `user.locked_until` khác NULL.
- Ở đâu: `server.js:46-50`.
- Kỳ vọng: Trong workload này mọi lần login đều là lần đầu của tài khoản mới, `login_attempts` = 0, nên 100% UPDATE (3.842 lần, khoảng 18 lần mỗi giây ở pha giữ) không đổi dữ liệu. Bỏ đi thì số lần ghi mỗi vòng giảm từ 2 xuống 1. Thời gian login gần như không đổi vì hiện login không chờ UPDATE (mục 5 giả thuyết 2); có thể giảm hàng đợi ghi mà INSERT của register phải chờ. Mức: Chưa ước lượng được từ log.

### Không đề xuất

- Tăng `keepAliveTimeout` hay đổi cấu hình keep-alive: Mở lại kết nối chỉ ở 2,4% mẫu, tốn avg 1,13 ms (mục 3.5); lợi ích không đáng thay đổi.
- Cache kết quả `GET /api/users/me`: p95 1 ms ở pha giữ, đọc theo khóa chính; không có gì để cải thiện ở tải này.

## 8. Giới hạn của phân tích

- Một lần chạy, pha giữ 180 giây: p99 dựa trên khoảng 3.270 mẫu mỗi label; không đủ để kết luận về rò rỉ bộ nhớ.
- JMeter và backend chạy chung máy (`01_workload.md` mục 10); CPU toàn máy tối đa 12,4% nên ít khả năng tranh CPU, nhưng không loại trừ.
- `elapsed`, `Connect` làm tròn tới ms; phần lớn mẫu login và `me` là 0 đến 2 ms nên p50, p90, p95 của hai label này gần như chỉ cho biết "dưới vài ms".
- `monitor.csv` lấy mẫu 5 giây, giờ chính xác tới giây (GĐ-05); không gióng được từng mẫu chậm với từng điểm CPU.
- Giả thuyết ở mục 3.2 và mục 5 chưa được kiểm bằng thí nghiệm (ví dụ chạy lại có bật WAL, chạy lại không chụp ảnh giữa chừng).

## 9. Ghi chú cho bước sau

- `verify`: Tính lại các số ở mục 2 bằng `summarize_jtl.py`; percentile có thể lệch 1 ms do cách tính khác (mục 1).
- `bugs` (ngoài phạm vi hiệu năng, AI thấy khi đọc mã): `POST /api/login` trả object `user` lấy bằng `SELECT *` (`server.js:35`, `:52`) và `GET /api/users/me` trả `SELECT *` (`server.js:113-115`), nên response có cả cột `password` dạng chữ thường. AI chưa đối chiếu đặc tả và chưa tìm issue cũ; sinh viên quyết định có đưa vào bước `bugs` không.

## 10. Script

Hai script chạy từ thư mục tạm của phiên, không lưu trong dự án. Chép nguyên văn.

`analyze_demoauth.py`:

```python
"""Phân tích .jtl và monitor.csv của lần chạy chính thức DemoAuth.

Cách dùng: python -I analyze_demoauth.py <file.jtl> <monitor.csv>
"""
import math
import sys

import numpy as np
import pandas as pd

RAMP_S, END_S = 60, 240
TX = "TX DemoAuth journey"
LABELS = ["POST /api/register", "POST /api/login", "GET /api/users/me"]


def pct(values, p):
    # Nearest-rank: phần tử thứ ceil(p/100 * n) của dãy đã sắp xếp.
    s = np.sort(np.asarray(values))
    if len(s) == 0:
        return float("nan")
    return float(s[max(1, math.ceil(p / 100 * len(s))) - 1])


def stats(df, span_s):
    e = df["elapsed"]
    return {
        "n": len(df),
        "err": int((~df["success"]).sum()),
        "err_pct": round(100 * (~df["success"]).mean(), 3) if len(df) else float("nan"),
        "avg": round(e.mean(), 2),
        "min": int(e.min()),
        "p50": pct(e, 50),
        "p90": pct(e, 90),
        "p95": pct(e, 95),
        "p99": pct(e, 99),
        "max": int(e.max()),
        "rps": round(len(df) / span_s, 2),
    }


def table(df, span_s, title):
    print(f"\n## {title} (span {span_s:.1f} s)")
    rows = []
    for lb in LABELS + [TX]:
        rows.append({"label": lb, **stats(df[df["label"] == lb], span_s)})
    req = df[df["label"] != TX]
    rows.append({"label": "Total (3 request, không gồm TX)", **stats(req, span_s)})
    print(pd.DataFrame(rows).to_string(index=False))


def main(jtl_path, mon_path):
    df = pd.read_csv(jtl_path, dtype={"responseCode": str, "failureMessage": str})
    df["success"] = df["success"].astype(str).str.lower() == "true"
    t0 = df["timeStamp"].min()
    df["t"] = (df["timeStamp"] - t0) / 1000.0
    df["end_t"] = (df["timeStamp"] + df["elapsed"] - t0) / 1000.0
    print("Số dòng:", len(df), "| label:", df["label"].value_counts().to_dict())
    print("t0 (mẫu đầu):", pd.to_datetime(t0, unit="ms", utc=True).tz_convert("Asia/Bangkok"))
    print("Mẫu cuối kết thúc ở giây:", round(df["end_t"].max(), 3))

    full_span = df["end_t"].max()
    table(df, full_span, "Cả lần chạy")
    hold = df[(df["t"] >= RAMP_S) & (df["t"] < END_S)]
    table(hold, END_S - RAMP_S, f"Pha giữ (mẫu bắt đầu trong [{RAMP_S}, {END_S}) giây)")

    print("\n## Lỗi theo label, mã, message")
    err = df[~df["success"]]
    if err.empty:
        print("Không có dòng success = false")
    else:
        print(err.groupby(["label", "responseCode", "failureMessage"], dropna=False).size().to_string())
    print("Mã trạng thái:", df[df["label"] != TX]["responseCode"].value_counts().to_dict())

    print("\n## Theo khoảng 30 giây (theo giờ bắt đầu mẫu)")
    df["bucket"] = (df["t"] // 30 * 30).astype(int)
    rows = []
    for b, g in df.groupby("bucket"):
        r = {"from_s": b, "threads_max": int(g["allThreads"].max())}
        req = g[g["label"] != TX]
        r["req"] = len(req)
        r["rps"] = round(len(req) / 30, 2)
        r["err"] = int((~req["success"]).sum())
        for lb, short in zip(LABELS, ["reg", "login", "me"]):
            e = g[g["label"] == lb]["elapsed"]
            r[f"{short}_avg"] = round(e.mean(), 2)
            r[f"{short}_p95"] = pct(e, 95)
            r[f"{short}_max"] = int(e.max()) if len(e) else None
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))

    print("\n## Số thread (cột allThreads)")
    at = df.groupby(df["t"].astype(int))["allThreads"].max()
    print("Đạt 100 thread lần đầu ở giây:", int(at[at >= 100].index.min()) if (at >= 100).any() else None)
    full = at[(at.index >= 61) & (at.index < 235)]
    print("Giây 61 tới 234: allThreads min =", int(full.min()), "max =", int(full.max()))
    print("Giây cuối có mẫu:", int(at.index.max()), "allThreads ở 5 giây cuối:", at.tail(5).to_dict())

    print("\n## Register: Số tài khoản tạo được, dòng TX")
    reg_ok = df[(df["label"] == LABELS[0]) & df["success"]]
    print("Register thành công:", len(reg_ok), "| dòng TX:", (df["label"] == TX).sum(),
          "| TX lỗi:", int((~df[df["label"] == TX]["success"]).sum()))
    print("Số thread khác nhau:", df["threadName"].nunique())

    print("\n## Login theo số tài khoản đã có trong bảng users (2 seed + register thành công trước đó)")
    reg_t = np.sort(reg_ok["end_t"].to_numpy())
    login = df[df["label"] == LABELS[1]].copy()
    login["users_in_table"] = 2 + np.searchsorted(reg_t, login["t"].to_numpy(), side="right")
    login["users_bin"] = pd.cut(login["users_in_table"], bins=[0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 5000])
    g = login.groupby("users_bin", observed=True)["elapsed"]
    print(pd.DataFrame({"n": g.size(), "avg": g.mean().round(2),
                        "p50": g.apply(lambda s: pct(s, 50)), "p95": g.apply(lambda s: pct(s, 95)),
                        "max": g.max()}).to_string())
    r = np.corrcoef(login["users_in_table"], login["elapsed"])[0, 1]
    slope = np.polyfit(login["users_in_table"], login["elapsed"], 1)[0]
    print(f"Pearson r (users_in_table, elapsed) = {r:.3f}; hệ số góc = {slope * 1000:.3f} ms mỗi 1.000 tài khoản")

    print("\n## Mẫu chậm nhất (top 10, mọi label trừ TX)")
    req = df[df["label"] != TX]
    print(req.nlargest(10, "elapsed")[["t", "label", "elapsed", "Latency", "Connect", "allThreads", "threadName"]]
          .to_string(index=False))
    print("Mẫu > 50 ms theo label:", req[req["elapsed"] > 50]["label"].value_counts().to_dict())
    print("Connect > 0 theo label:", req[req["Connect"] > 0]["label"].value_counts().to_dict(),
          "| Connect max:", int(req["Connect"].max()))

    print("\n## monitor.csv")
    m = pd.read_csv(mon_path)
    m["time"] = pd.to_datetime(m["time"])
    t0_local = pd.to_datetime(t0, unit="ms", utc=True).tz_convert("Asia/Bangkok").tz_localize(None)
    m["test_s"] = (m["time"] - t0_local).dt.total_seconds()
    for c in ["cpu_pct", "cpu_pct_one_core", "rss_mb", "private_mb", "sys_cpu_pct", "sys_mem_pct", "handles"]:
        print(f"{c}: min {m[c].min()}, max {m[c].max()}, avg {m[c].mean():.2f}")
    print("PID duy nhất:", m["pid"].unique().tolist())
    inrun = m[(m["test_s"] >= 0) & (m["test_s"] <= END_S)]
    print("Mẫu monitor trong lần chạy (test_s 0 tới 240):", len(inrun))
    print("CPU (một lõi) trong lần chạy: avg", round(inrun["cpu_pct_one_core"].mean(), 2), "max", inrun["cpu_pct_one_core"].max())
    mh = m[(m["test_s"] >= RAMP_S) & (m["test_s"] <= END_S)]
    for c in ["rss_mb", "private_mb"]:
        k = np.polyfit(mh["test_s"] / 60.0, mh[c], 1)[0]
        print(f"Xu hướng {c} pha giữ: {k:.2f} MB/phút (bình phương tối thiểu, {len(mh)} điểm)")
    print(m[["time", "test_s", "cpu_pct_one_core", "rss_mb", "private_mb", "handles", "sys_cpu_pct"]].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

`analyze_demoauth_extra.py`:

```python
"""Kiểm thêm: Giờ bắt đầu thread, kết nối mới, cụm mẫu chậm quanh giây 150, cỡ response.

Cách dùng: python -I -X utf8 analyze_demoauth_extra.py <file.jtl>
"""
import sys

import pandas as pd

TX = "TX DemoAuth journey"

df = pd.read_csv(sys.argv[1], dtype={"responseCode": str, "failureMessage": str})
t0 = df["timeStamp"].min()
df["t"] = (df["timeStamp"] - t0) / 1000.0
df["end_t"] = (df["timeStamp"] + df["elapsed"] - t0) / 1000.0
req = df[df["label"] != TX].sort_values(["threadName", "timeStamp"]).copy()

first = req.groupby("threadName")["t"].min().sort_values()
print("Mẫu đầu của 5 thread đầu và 5 thread cuối (giây):")
print(first.head(5).round(3).to_dict(), first.tail(5).round(3).to_dict())
last = req.groupby("threadName")["end_t"].max()
print("Thread kết thúc mẫu cuối trước giây 235:", int((last < 235).sum()))

req["gap_s"] = req["t"] - req.groupby("threadName")["end_t"].shift()
c = req[req["Connect"] > 0]
print("\nConnect > 0 (bỏ mẫu đầu của mỗi thread):")
cc = c[c["gap_s"].notna()]
print("Số mẫu:", len(cc), "| theo label:", cc["label"].value_counts().to_dict())
print("Khoảng nghỉ trước đó (giây): min", round(cc["gap_s"].min(), 3), "p50", round(cc["gap_s"].median(), 3),
      "max", round(cc["gap_s"].max(), 3))
nc = req[(req["Connect"] == 0) & req["gap_s"].notna()]
print("Connect = 0: Khoảng nghỉ max", round(nc["gap_s"].max(), 3), "| số mẫu nghỉ >= 5 s:", int((nc["gap_s"] >= 5).sum()))
print("Mẫu nghỉ >= 5 s có Connect > 0:", int((req["gap_s"] >= 5).sum() and (req[(req["gap_s"] >= 5)]["Connect"] > 0).sum()),
      "trên", int((req["gap_s"] >= 5).sum()))
print("Connect của mẫu có Connect > 0: avg", round(cc["Connect"].mean(), 2), "max", int(cc["Connect"].max()))
for lb in ["POST /api/register", "POST /api/login"]:
    a = req[(req["label"] == lb) & req["gap_s"].notna()]
    print(f"{lb}: elapsed avg khi Connect>0 = {a[a['Connect'] > 0]['elapsed'].mean():.2f}, "
          f"khi Connect=0 = {a[a['Connect'] == 0]['elapsed'].mean():.2f}")

print("\nMẫu trong giây 150 tới 156, elapsed >= 10 ms:")
w = req[(req["t"] >= 150) & (req["t"] < 156) & (req["elapsed"] >= 10)].sort_values("t")
print(w[["t", "label", "elapsed", "Latency", "Connect"]].to_string(index=False))
print("Số mẫu elapsed >= 10 ms theo giây (chỉ giây có >= 3 mẫu):")
s = req[req["elapsed"] >= 10].groupby(req["t"].astype(int)).size()
print(s[s >= 3].to_dict())

print("\nbytes theo label (avg):", req.groupby("label")["bytes"].mean().round(1).to_dict())
```

Xu hướng RAM theo từng khoảng ở mục 4 tính bằng lệnh một dòng:

```python
import pandas as pd, numpy as np
m=pd.read_csv('demo/auth-heavy/results/DemoAuth/monitor.csv'); m['time']=pd.to_datetime(m['time'])
t0=pd.Timestamp('2026-12-01 16:01:06.038'); m['s']=(m['time']-t0).dt.total_seconds()
for a,b in [(60,240),(60,160),(160,240)]:
    h=m[(m.s>=a)&(m.s<=b)]
    print(a,b,len(h),{c: round(np.polyfit(h.s/60,h[c],1)[0],2) for c in ['rss_mb','private_mb']}, 'private min/max', h.private_mb.min(), h.private_mb.max())
```
