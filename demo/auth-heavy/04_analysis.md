# Demo nhóm auth-heavy của W3: Kiểm bản phân tích của AI

- Bản AI: `demo/auth-heavy/ai_raw/analysis.md` (commit `cb19e5c`)
- Log dùng để kiểm: `demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl`, `demo/auth-heavy/results/DemoAuth/monitor.csv`, `demo/auth-heavy/results/DemoAuth/html/statistics.json`
- Công cụ tính lại:
  - `summarize_jtl.py` (lệnh L1).
  - Script `verify_demoauth.py` (lệnh L2, chép ở mục 6): Dùng chính hàm `load`, `row`, `pct` của `summarize_jtl.py`, thêm bộ lọc theo thời gian mà `summarize_jtl.py` không có, và percentile nearest-rank để so đúng cách AI nêu.
  - `monitor_process.py --summary` không chạy được ở `python -I` (thiếu `psutil` trong môi trường cô lập), nên `monitor.csv` được đọc thẳng bằng L2.
  - Các lệnh đọc DB ở chế độ chỉ đọc (L3).
- Cập nhật: 2026-12-01 16:40 (UTC+7)
- Người chốt: Nguyễn Thị Ánh Ngọc (23120061). Cột "Kết luận" do AI đề xuất ở bước `verify`, sinh viên chốt từng dòng (mục 5)

Lệnh (chạy từ thư mục gốc `HW05`):

```
L1: python -I -X utf8 .claude/skills/performance-testing/scripts/summarize_jtl.py demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl --compare-stats demo/auth-heavy/results/DemoAuth/html/statistics.json --timeline 30
L2: python -I -X utf8 verify_demoauth.py .claude/skills/performance-testing/scripts demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl demo/auth-heavy/results/DemoAuth/monitor.csv
L3: python -I -X utf8 -c "import sqlite3; c=sqlite3.connect('file:database.sqlite?mode=ro', uri=True); ..."   (ở eshop-sut/backend, các câu PRAGMA journal_mode, sqlite_master, count(*) ghi ở từng dòng)
```

L1 đối chiếu với `statistics.json`: "Khớp hết" (số mẫu, error %, avg, p90, p95, p99, max, RPS của mọi label và Total). Vì vậy giá trị của L1 cũng là giá trị của HTML report.

Quy ước: Mỗi mã `S-nn` là một con số hoặc một nhóm số cùng một dòng bảng hay cùng một câu của bản AI. Cột "Giá trị đúng" chỉ ghi chi tiết khi khác bản AI.

## 1. Từng con số của AI

| Mã | Vị trí trong bản AI | AI viết | Giá trị đúng | Lệnh hoặc dòng log | Kết luận | Vì sao AI sai |
|---|---|---|---|---|---|---|
| S-01 | Đầu file, Căn cứ | `.jtl` 15.406 dòng dữ liệu; `monitor.csv` 51 dòng | Như AI | `wc -l` (15.407 và 52 dòng gồm tiêu đề); L2 | Đúng | |
| S-02 | GĐ-01 | `jmeter.properties:584` `sampleresult.timestamp.start=true` | Như AI | `grep -n timestamp.start jmeter.properties` | Đúng | |
| S-03 | GĐ-02 | Mốc 0 là `timeStamp` nhỏ nhất, "mẫu đầu, 16:01:06,038" | Dòng 16:01:06,038 là dòng TX `TX DemoAuth journey` của thread 1-1, không phải request. Request đầu (`POST /api/register`) bắt đầu lúc 16:01:06,127, sau 89 ms. `summarize_jtl.py` lấy mốc là request đầu | L2 dòng "Dòng có timeStamp nhỏ nhất" | Sai | Giới hạn model: AI lấy min trên mọi dòng gồm dòng TX (trái GĐ-04 của chính nó) và gọi là "mẫu đầu" mà không xem dòng đó là gì. Mục 2.1 |
| S-04 | Mục 1, RPS cả lần chạy | Khoảng 239,975 giây | Đúng theo mốc AI. Tính từ request đầu: 239,886 giây | L2 dòng "Span" | Đúng | |
| S-05 | Mục 2.1, `POST /api/register` | 3882, 0, 0.0, 3.77, 2, 3, 5, 6, 16, 129, RPS 16.18 | Như AI, trừ p99 16,3 và RPS 16,19 (HTML report) | L1; L2 (p99 nearest-rank 16) | Đúng | p99 lệch 0,3 ms do cách percentile, AI đã báo ở mục 1 |
| S-06 | Mục 2.1, `POST /api/login` | 3842, 0, 0.0, 1.19, 0, 1, 2, 2, 4, 22, RPS 16.01 | p99 4,6; RPS 16,22 | L1 | Đúng | AI nêu rõ cách chia cho khoảng chung; lệch HTML report tối đa 1,3% do khác cách tính của JMeter. Mục 2.3 |
| S-07 | Mục 2.1, `GET /api/users/me` | 3841, 0, 0.0, 0.73, 0, 1, 1, 2, 3, 19, RPS 16.01 | RPS 16,23 | L1 | Đúng | AI nêu rõ cách chia cho khoảng chung; lệch HTML report tối đa 1,3% do khác cách tính của JMeter |
| S-08 | Mục 2.1, Total | 11565, 0, 0.0, 1.90, 0, 1, 4, 5, 8, 129, RPS 48.19 | RPS 48,21 | L1 | Đúng | Lệch 0,04%, trong sai số |
| S-09 | Mục 2.1, TX | 3841, 0, 0.0, 5.69, 2, 5, 8, 9, 20, 137, RPS 16.01 | RPS 16,09 | L1 | Đúng | AI nêu rõ cách chia cho khoảng chung; lệch HTML report tối đa 1,3% do khác cách tính của JMeter (dòng này lệch 0,5%) |
| S-10 | Mục 2.2, `POST /api/register` pha giữ | 3274, 3.66, p95 6, p99 16, max 26, RPS 18.19 | Như AI | L2 "Pha giữ theo mốc AI", cột RPS/cửa sổ | Đúng | Theo mốc request đầu: 3273 mẫu, RPS 18,18; percentile không đổi |
| S-11 | Mục 2.2, `POST /api/login` pha giữ | 3266, 1.16, p95 2, p99 4, max 22, RPS 18.14 | Như AI | L2 | Đúng | Theo mốc request đầu: 3261 mẫu |
| S-12 | Mục 2.2, `GET /api/users/me` pha giữ | 3265, 0.70, p95 1, p99 3, max 19, RPS 18.14 | Như AI | L2 | Đúng | Theo mốc request đầu: 3260 mẫu |
| S-13 | Mục 2.2, Total pha giữ | 9805, 1.84, p95 5, p99 8, max 26, RPS 54.47 | Như AI | L2 | Đúng | Theo mốc request đầu: 9794 mẫu, RPS 54,41 |
| S-14 | Mục 2.2, TX pha giữ | 3233, 5.52, p95 9, p99 20, max 32, RPS 17.96 | Như AI | L2 | Đúng | |
| S-15 | Mục 2.3 | p95 6, 2, 1 ms; 0 lỗi trên 9.805 và 11.565 mẫu | Như AI | L2; L1 | Đúng | |
| S-16 | Mục 2.3, 2.4 | Một PID 31324 từ 16:00:57 tới 16:05:08; `responseCode` 200 ở 11.565 mẫu; 0 dòng `success` = `false` | Như AI | L2 mục "Số vòng, lỗi, mã" và "monitor.csv" | Đúng | |
| S-17 | Mục 2.5, bảng | 54,47; 18,19; 11.565; 3.882; 3.841; 2.131.206 byte, 138 byte mỗi dòng | Như AI (138,3 byte) | L1; L2; `ls -la` | Đúng | |
| S-18 | Mục 2.5, câu | 41 vòng bị cắt (40 sau register, 1 giữa login và `me`); khớp ước tính trong khoảng 0,1% | Như AI (3882 − 3841; 54,47 so với 54,5 là 0,06%) | L2 | Đúng | |
| S-19 | Mục 3.1, bảng 30 giây | Số mẫu, avg, p95, max từng khoảng (ví dụ khoảng 30: 1290 mẫu; khoảng 0: 55 thread) | Đúng từng số theo mốc AI. Theo mốc request đầu (L1): Khoảng 30 có 1301 mẫu, 60 có 1643, 120 có 1611, 210 có 1638; khoảng 0 có 51 thread. p95 theo cách JMeter: Register khoảng 0 là 14,3, khoảng 150 là 18,9 | L2 bảng "Khoảng 30 giây theo mốc AI"; L1 bảng "Theo thời gian" | Đúng | Lệch với L1 do mốc 0 (S-03) và do cột thread gộp dòng TX (S-37) |
| S-20 | Mục 3.1, câu ramp-up | RPS 15,67 rồi 43,00; register khoảng đầu avg 6,30, max 129 | Như AI | L2 | Đúng | |
| S-21 | Mục 3.1 | Mẫu 129 ms là request đầu, thread 1-1, `Connect` 20 ms | Như AI | L2 (dòng đầu `.jtl`) | Đúng | |
| S-22 | Mục 3.1 | "Các mẫu 22 đến 26 ms ở giây 3 tới 7 là register đầu của các thread 7 tới 13" | Register đầu của thread 10 và 12 chỉ 6 ms. Chỉ thread 7, 8, 9, 11, 13 có 22 đến 26 ms | L2 dòng "Register đầu của thread 7-13" | Sai | Giới hạn model: AI chỉ thấy 5 thread trong top 10 mẫu chậm rồi khái quát thành cả dải 7 tới 13 |
| S-23 | Mục 3.1 | Pha giữ RPS 53,87 tới 55,20; p95 register 5 đến 6, login 2, `me` 1 đến 2 (trừ khoảng 150) | Như AI | L2 | Đúng | |
| S-24 | Mục 3.1 | Avg register khoảng 210 là 3,44, khoảng 60 là 3,61 | Như AI | L2 | Đúng | |
| S-25 | Mục 3.2 | Số mẫu ≥ 10 ms theo giây: 152: 12, 153: 11, 154: 4, 155: 4, 156: 5, 157: 3, 161: 3 | Như AI | L2 mục "Cụm mẫu chậm" | Đúng | |
| S-26 | Mục 3.2 | 32 mẫu ≥ 10 ms ở giây 150 tới 156: 26 register, 5 login, 1 `me` | 32 mẫu: 27 register, 4 login, 1 `me` | L2 dòng "Giây 150-156" | Sai | Giới hạn model: AI đếm tay danh sách in ra thay vì đếm bằng script. Kết luận "register chiếm phần lớn" không đổi |
| S-27 | Mục 3.2 | `Connect` 0 đến 2 ms, `Latency` bằng `elapsed` | Như AI | `analyze_demoauth_extra.py` (bản AI mục 10) in danh sách 32 mẫu | Đúng | |
| S-28 | Mục 3.2 | `sys_cpu_pct` 12,4% ở dòng 16:03:43, trung bình 4,53% | Như AI | L2 | Đúng | |
| S-29 | Mục 3.2 | CPU `node.exe` cùng khoảng 7,5% một lõi, "trong mức bình thường (3,1 tới 8,8%)" | 7,5 đúng; khoảng của pha giữ là 2,5 tới 8,8% (dòng 16:02:12 là 2,5) | L2 dòng "pha giữ min/max"; `monitor.csv` dòng 16:02:12 | Sai | Giới hạn model: Không rõ AI lấy 3,1 ở đâu (3,1 là giá trị ở dòng 16:02:43 và 16:02:53); bảng AI tự in có 2,5 |
| S-30 | Mục 3.2 | Ảnh lưu 16:03:41,12, giây 155,1 | Như AI theo giờ sửa file. Sinh viên cho biết chụp lúc 16:03:40 (tên file gốc), tức giây 153,96 theo mốc AI | `stat`; CH-analyze-02 | Đúng | |
| S-31 | Mục 3.2 | p95 register khoảng 150 là 18 ms; p95 cả pha giữ 6 ms | Như AI (theo cách JMeter: 18,9 và 6,0) | L2 | Đúng | |
| S-32 | Mục 3.3 | Thread 1-1 request đầu ở giây 0,089, thread 1-100 ở 59,317, cách nhau khoảng 0,6 giây | Như AI (0,598 giây) | L2 | Đúng | |
| S-33 | Mục 3.3 | `allThreads` = 100 suốt giây 61 tới 234; 95, 87, 69, 38 ở giây 236 tới 239 | Như AI (tính cả hai cách) | L2 | Đúng | |
| S-34 | Mục 3.3 | Mọi thread có mẫu kết thúc sau giây 235 | Như AI (0 thread kết thúc trước 235) | L2 | Đúng | |
| S-35 | Mục 3.4, bảng | 8 nhóm: Số mẫu, avg, p50, p95, max | Như AI. Nhóm 3501 tới 3884: p95 theo cách JMeter 2,6 (AI 2) | L2 mục "Login theo số tài khoản" | Đúng | |
| S-36 | Mục 3.4 | Pearson −0,060; hệ số góc −0,051 ms mỗi 1.000 tài khoản; 3.884 tài khoản; login 22 ms thuộc nhóm 2001 tới 2500 do cụm giây 152 | Như AI. DB sau lần chạy có 3.884 dòng `users`; mẫu login 22 ms ở giây 152,982, lúc bảng có 2.295 tài khoản | L2; L3 `select count(*) from users`; lệnh kiểm mẫu login max | Đúng | |
| S-37 | Mục 3.3 | "`allThreads` đạt 100 từ giây 56 ... AI không xác định được vì sao" | Chỉ tính dòng request: Đạt 100 ở giây 59. Giây 56 đến từ dòng TX | L2 mục "allThreads, thread" (mọi dòng 56, chỉ request 59; khoảng 0: 55 so với 51) | Sai | Giới hạn model: AI tính `allThreads` trên mọi dòng gồm dòng TX, trái GĐ-04 của chính nó. Mục 2.2 |
| S-38 | Mục 3.5 | 365 mẫu `Connect` > 0 (register 266, login 99); bỏ mẫu đầu thread còn 271 (172, 99) | Như AI | L2 mục "Kết nối" | Đúng | |
| S-39 | Mục 3.5 | `Connect` avg 1,13, max 3; nghỉ 1,034 tới 4,999 giây; register 4,72 so với 3,64; login 2,35 so với 1,16 | Như AI | L2 | Đúng | |
| S-40 | Mục 3.5, mục 7 | "271 mẫu là 2,4% số mẫu request" | 2,3% (271 / 11.565 = 2,34%) | L2 dòng "Tỉ lệ" | Sai | Giới hạn model: Làm tròn sai; không ảnh hưởng kết luận |
| S-41 | Mục 3.6 | Bytes: Register 318,7; login 659,8; `me` 473,0 | Như AI | L2 | Đúng | |
| S-42 | Mục 4, bảng | Min, max, trung bình của 7 cột `monitor.csv` | Như AI | L2 mục "monitor.csv" | Đúng | |
| S-43 | Mục 4 | 48 dòng trong lần chạy; CPU một lõi avg 4,45, max 8,8 | Như AI | L2 | Đúng | |
| S-44 | Mục 4 | `private_mb` 58,6 lên khoảng 139 MB ở giây 107 tới 160, đi ngang 141,6 tới 142,9 từ giây 160 | Như AI (138,1 ở giây 107; 141,6 ở giây 162) | L2; `monitor.csv` | Đúng | |
| S-45 | Mục 4, bảng xu hướng | 17,61 / 18,02; 33,94 / 40,40; 0,49 / 0,61 MB/phút; 36, 20, 16 điểm | Như AI | L2 | Đúng | |
| S-46 | Mục 4 | Sau hết tải RAM 117,6 / 142,5 MB; handle 216, 316 ở giây 61, 316 tới 317, về 216; chênh 100 | Như AI | L2 bảng cuối | Đúng | |
| S-47 | Mục 5 | Register gấp 3,2 lần login, 5,2 lần `me`; khoảng 36 lần ghi mỗi giây | Như AI (3,66 / 1,16 = 3,16; 3,66 / 0,70 = 5,23; 18,19 + 18,14 = 36,33) | Tính từ S-10 tới S-12 | Đúng | |
| S-48 | Mục 5 | Ước lượng một lõi bão hòa ở khoảng 1.200 RPS | Phép tính đúng (54,5 × 100 / 4,45 = 1.225), nhưng là ngoại suy tuyến tính, không có trong log | | Không kiểm được | AI đã ghi rõ là ước lượng chưa đo |
| S-49 | Mục 6 | p95 khoảng xấu nhất: Register 18, login và `me` 3 ms; max 22 và 19; 200 MB là 1,4 lần 142,9; 52 là khoảng 95% của 54,5 | Như AI (200 / 142,9 = 1,40; 54,5 × 0,95 = 51,8) | L2 | Đúng | |
| S-50 | Mục 7, O-01 | Chênh register và login khoảng 2,5 ms avg | Như AI (3,66 − 1,16 = 2,50) | S-10, S-11 | Đúng | |
| S-51 | Mục 7, O-03 | 3.842 UPDATE, khoảng 18 lần mỗi giây, 100% không đổi dữ liệu | Như AI. DB sau lần chạy: 0 dòng có `login_attempts` ≠ 0 hoặc `locked_until` khác NULL; 3.882 tài khoản `dau` | L1; L3 | Đúng | |
| S-52 | Mục 8 | Khoảng 3.270 mẫu mỗi label trong pha giữ; CPU toàn máy tối đa 12,4% | Như AI (3274, 3266, 3265) | L2 | Đúng | |

Tổng: 52 mã, 45 đúng, 6 sai (S-03, S-22, S-26, S-29, S-37, S-40), 1 không kiểm được (S-48). S-03 và S-37 cùng gốc: AI gộp dòng TX khi tính trên cả file.

## 2. Chỗ AI hiểu sai (giải thích)

### 2.1 Mốc 0 là dòng TX, không phải request đầu (S-03)

- AI viết ở GĐ-02: "Mốc 0 của lần chạy là `timeStamp` nhỏ nhất (mẫu đầu, 16:01:06,038 UTC+7)".
- Trong `.jtl`, dòng có `timeStamp` 1796115666038 là `TX DemoAuth journey` của `DemoAuth users 1-1`. Request đầu là `POST /api/register` của cùng thread, `timeStamp` 1796115666127 (dòng 2 của file). Chính bản AI ghi "Thread 1-1 gửi request đầu ở giây 0,089" ở mục 3.3 mà không nhận ra mâu thuẫn với chữ "mẫu đầu".
- AI sai ở bước lọc: Lấy `min` trên mọi dòng trong khi GĐ-04 đã tách dòng TX.
- Hệ quả: Mọi mốc thời gian của AI lệch 89 ms so với `summarize_jtl.py` và HTML report, nên số mẫu từng khoảng 30 giây lệch tới 11 mẫu (S-19) và số mẫu pha giữ lệch tới 11 mẫu (S-10 tới S-13). Percentile, error %, kết luận đạt ngưỡng không đổi. Ai đối chiếu bảng theo thời gian của AI với L1 hay HTML report sẽ thấy số không khớp mà không biết vì sao.
- Mốc của AI cũng có cái lý: Dòng TX bắt đầu khi thread 1-1 vào controller, gần giờ bắt đầu thread group hơn request đầu. Vấn đề là AI gọi sai tên và không nói khác với cách của JMeter.

### 2.2 `allThreads` đạt 100 ở giây 56 (S-37)

- AI viết: "Cột `allThreads` đạt 100 từ giây 56, sớm hơn lúc thread 1-100 gửi request đầu (giây 59,3). AI không xác định được vì sao".
- Chỉ tính dòng request thì `allThreads` đạt 100 ở giây 59, khớp thread 1-100. Ở khoảng 0 tới 30 giây, dòng request có `allThreads` lớn nhất 51, còn dòng TX có 55 (L2).
- Giải thích phù hợp số liệu: Dòng TX có `timeStamp` là lúc vòng bắt đầu nhưng được ghi khi vòng kết thúc (sau 2 think-time, vài giây sau), nên cột `allThreads` của nó là số thread lúc kết thúc. Gộp dòng TX làm số thread "đến sớm" vài giây.
- AI sai ở bước lọc (cùng gốc với S-03). Đây cũng là chỗ AI tự nêu "không xác định được vì sao" mà chỉ cần bỏ dòng TX là thấy.

### 2.3 RPS từng label của cả lần chạy lệch HTML report (S-06, S-07, S-09, tính là Đúng)

- AI chia số mẫu của mọi label cho cùng một khoảng 239,975 giây. HTML report (và L1) chia cho khoảng từ mẫu đầu tới mẫu cuối của label đó. Login và `me` bắt đầu muộn hơn register đầu khoảng 1 đến 3 giây (think-time sau register), nên RPS của AI thấp hơn 1,3%: 16,01 so với 16,22 và 16,23.
- AI nêu rõ cách tính ở mục 1, nên sinh viên chốt là Đúng. Điều cần biết khi dùng số của AI: Cách này khác HTML report mà AI không nói, nên số RPS từng label không khớp HTML report. Không đổi kết luận.

### 2.4 Đếm và khái quát sai trong mục 3 (S-22, S-26, S-29, S-40)

- S-26: Danh sách 32 mẫu chậm do script của AI in ra có 27 register, 4 login; AI viết 26 và 5. Đếm tay danh sách dài thay vì cho script đếm.
- S-22: Thread 10 và 12 có register đầu 6 ms; AI gộp thành "thread 7 tới 13" từ 5 thread thấy trong top 10.
- S-29: Khoảng CPU "bình thường" ghi 3,1 tới 8,8% trong khi pha giữ có dòng 2,5%.
- S-40: 271 / 11.565 = 2,34%, AI ghi 2,4%.
- Cả bốn không đổi kết luận, nhưng cho thấy các câu văn có số mà AI không tính bằng script thì dễ sai hơn số trong bảng in từ script (mọi bảng từ script đều đúng).

### 2.5 Giả thuyết cụm chậm giây 152 tới 157 (mục 3.2 bản AI, CH-analyze-02)

Không phải số sai, nhưng suy luận chưa đủ:

- Sinh viên xác nhận chụp ảnh Task Manager lúc 16:03:40 (khoảng giây 154), trùng cụm chậm.
- Sinh viên chụp thêm một ảnh lúc 16:04:21 (khoảng giây 195, ảnh đã xóa vì trùng khung hình). Ở giây 190 tới 200 có 556 mẫu request, 0 mẫu ≥ 10 ms, max 8 ms (L2). `sys_cpu_pct` của dòng 16:04:23 là 10,7%, gần mức 12,4% của lần chụp đầu.
- Vậy CPU toàn máy tăng cỡ đó không đủ làm request chậm. Giả thuyết "chụp ảnh làm máy bận CPU và đĩa" của AI chỉ khớp thời điểm của lần chụp đầu, không giải thích được vì sao lần chụp sau không gây chậm. Nguyên nhân cụm chậm: Chưa xác định (trùng thời điểm chụp ảnh đầu).

## 3. Ngưỡng AI đề xuất

| Ngưỡng | AI đề xuất | Nhận xét | Chốt |
|---|---|---|---|
| Ngưỡng đạt p95 mỗi label, error % | Giữ ≤ 800 ms, ≤ 1% | Khớp `01_workload.md` mục 6. Số liệu đạt với khoảng cách rất xa (S-15) | CH-analyze-01 a: Giữ |
| Ngưỡng hồi quy p95 | Register ≤ 20 ms; login, `me` ≤ 10 ms | Căn cứ đúng số liệu (S-49). Lưu ý: Nếu so bằng HTML report (cách percentile của JMeter), p95 register khoảng xấu nhất là 18,9 ms, sát 20 ms; ngưỡng 20 ms chỉ hợp lý khi so p95 của cả pha giữ (6 ms), không phải từng khoảng 30 giây | CH-analyze-01 a: Chỉ ghi để so lần chạy sau, không dùng kết luận |
| Ngưỡng hồi quy error % | 0% | Hợp lý cho cùng tham số, cùng máy | Như trên |
| RPS pha giữ | ≥ 52 | Hợp lý: Mô hình đóng, RPS đo được khớp ước tính (S-18); RPS thấp hơn nghĩa là thời gian phản hồi hoặc thread dừng sớm đã làm giảm tải | Như trên |
| RPS ổn định tối đa | Chưa xác định, tối thiểu 54,5 | Đúng: Lần chạy không bão hòa. Con số ước lượng 1.200 RPS ở mục 5 bản AI không có căn cứ đo (S-48), không dùng | Chưa xác định, tối thiểu 54,5 RPS; bỏ con số 1.200 RPS |
| Trần bộ nhớ `private_mb` | Báo động khi vượt 200 MB | Số liệu đúng (S-44, S-49). `monitor.csv` chỉ phủ 4 phút; chỉ dùng phát hiện thay đổi, như AI đã ghi | 200 MB, chỉ dùng phát hiện thay đổi |

## 4. Đề xuất tối ưu của AI

| Mã | Đề xuất | Kết luận | Lý do và căn cứ |
|---|---|---|---|
| O-01 | Bật `PRAGMA journal_mode = WAL` và `synchronous = NORMAL` ở `database.js:5-14` | Feasible, không giúp workflow này đạt ngưỡng (đã đạt) | Hệ thống có thứ AI nói: DB đang ở `journal_mode` = `delete` (L3 `PRAGMA journal_mode`), `database.js` không đặt PRAGMA nào, `sqlite3` 6.0.1 đi kèm SQLite 3.52.0 (`node_modules/sqlite3/deps/common-sqlite.gypi:3`) và không đổi mặc định khi biên dịch (`deps/sqlite3.gyp` chỉ có `SQLITE_THREADSAFE=1` và các `SQLITE_ENABLE_*`). Tài liệu SQLite (`sqlite.org/wal.html`, trích nguyên văn): "An SQLite database connection defaults to journal_mode=DELETE"; "WAL uses many fewer fsync() operations"; "Writers sync the WAL on every transaction commit if PRAGMA synchronous is set to FULL but omit this sync if PRAGMA synchronous is set to NORMAL". Đánh đổi AI nêu (mất điện có thể mất transaction cuối, không hỏng DB) khớp mục `PRAGMA synchronous` của `sqlite.org/pragma.html`, nhưng phần này chỉ đọc qua bản tóm tắt của công cụ tải trang, chưa trích được nguyên văn. Mức cải thiện "không quá 2,5 ms" là cận trên dựa trên giả thuyết chưa kiểm (S-50); không đo vì không được sửa mã hệ thống |
| O-02 | Index UNIQUE trên `users.email` ở `database.js:50-61` | Feasible, không giúp workflow này ở cỡ bảng của lần chạy | Bảng `users` không có index nào (L3 `sqlite_master`); `server.js:35`, `:70` tìm theo `email`. Số liệu không có điểm nghẽn ở đây: Login không chậm dần tới 3.884 dòng (S-36, Pearson −0,06). AI tự nói rõ không cải thiện đo được ở lần chạy này. Đi kèm đúng như AI nêu: INSERT trùng sẽ vào nhánh `err` và trả 500 (`server.js:26`) |
| O-03 | Bỏ `UPDATE` khi login đúng mà tài khoản không có lần sai và không bị khóa (`server.js:46-50`) | Feasible, không giúp workflow này đo được | Mã đúng như AI tả: `db.run` không có callback, trả lời ngay ở `server.js:51-52`, nên thời gian login không gồm UPDATE. DB sau lần chạy có 0 tài khoản `login_attempts` ≠ 0 (S-51): Cả 3.842 UPDATE không đổi dữ liệu. Bỏ đi giảm số lần ghi mỗi vòng từ 2 xuống 1; ảnh hưởng tới register chưa đo được, AI cũng ghi "chưa ước lượng được" |
| Không đề xuất | Keep-alive, cache `GET /api/users/me` | Đồng ý | Số liệu đúng (S-38 tới S-40, S-12): Mở lại kết nối 2,3% mẫu, tốn khoảng 1 ms; `me` p95 1 ms |

Không đề xuất nào `Hallucinated`: Cả ba dựa trên thành phần có thật (SQLite qua `sqlite3`, bảng `users`, mã `server.js`) và AI không hứa mức cải thiện cụ thể mà không ghi là ước lượng. Cả ba đều không nhắm vào một điểm nghẽn có trong số liệu, vì lần chạy không có điểm nghẽn.

## 5. Quyết định của sinh viên

| Mã | Chọn | Nội dung |
|---|---|---|
| CH-analyze-01 | a | Giữ ngưỡng đạt của `01_workload.md`; ngưỡng hồi quy chỉ ghi để so lần chạy sau trên cùng máy |
| CH-analyze-02 | Trùng | Sinh viên chụp ảnh Task Manager lúc 16:03:40 (tên file gốc `Screenshot 2026-12-01 160340.png`), khoảng giây 154. Ảnh thứ hai lúc 16:04:21 đã xóa vì trùng khung hình (mục 2.5) |
| Mục 9 bản AI (response trả cột `password`) | Để bước `bugs` | |
| Mục 1, kết luận từng số | Đồng ý, trừ S-06, S-07, S-09 | S-06, S-07, S-09 đổi từ Sai sang Đúng: AI nêu rõ cách chia cho khoảng chung; lệch HTML report tối đa 1,3% do khác cách tính của JMeter. Các dòng Sai còn lại giữ nguyên |
| Mục 3, RPS ổn định tối đa và trần bộ nhớ | Đồng ý | RPS tối đa chưa xác định, tối thiểu 54,5, bỏ con số 1.200 RPS; trần 200 MB chỉ dùng phát hiện thay đổi |
| Mục 4, đề xuất tối ưu | Đồng ý | O-01, O-02, O-03 đều Feasible, không giúp workflow này |

## 6. Script kiểm

`verify_demoauth.py` (chạy từ thư mục tạm của phiên, không lưu trong dự án):

```python
"""Tính lại các số của ai_raw/analysis.md bằng hàm của summarize_jtl.py (load, row, pct).

Cách dùng: python -I -X utf8 verify_demoauth.py <skill_scripts_dir> <file.jtl> <monitor.csv>
"""
import math
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import summarize_jtl as sj  # noqa: E402

TX = "TX DemoAuth journey"
LABELS = ["POST /api/register", "POST /api/login", "GET /api/users/me"]
COLS = ["Label", "Mẫu", "Lỗi", "Error %", "Avg", "Min", "p50", "p90", "p95", "p99", "Max", "RPS"]


def nearest(values, p):
    s = np.sort(np.asarray(values))
    return float(s[max(1, math.ceil(p / 100 * len(s))) - 1]) if len(s) else float("nan")


def labels_table(d, window_s=None):
    rows = []
    for lb in LABELS + [TX]:
        r = sj.row(lb, d[d["label"] == lb])
        if window_s:
            r["RPS/cửa sổ"] = len(d[d["label"] == lb]) / window_s
        rows.append(r)
    base = d[~d["is_tx"]]
    r = sj.row("Tổng", base)
    if window_s:
        r["RPS/cửa sổ"] = len(base) / window_s
    rows.append(r)
    cols = COLS + (["RPS/cửa sổ"] if window_s else [])
    print(sj.table(rows, cols, {"Error %": 2, "RPS": 2, "Avg": 2, "RPS/cửa sổ": 2, "p99": 1}))


df = sj.load(sys.argv[2])
req_all = df[~df["is_tx"]]
first = df.loc[df["timeStamp"].idxmin()]
print("Dòng có timeStamp nhỏ nhất:", first["label"], first["threadName"], int(first["timeStamp"]),
      "| request đầu:", int(req_all["timeStamp"].min()), "| chênh ms:", int(req_all["timeStamp"].min() - first["timeStamp"]))
T0_AI = int(df["timeStamp"].min())
T0_REQ = int(req_all["timeStamp"].min())
print("Span từ T0_AI tới end lớn nhất (s):", (df["end"].max() - T0_AI) / 1000,
      "| từ request đầu:", (req_all["end"].max() - T0_REQ) / 1000)

for name, t0 in [("mốc AI (dòng TX đầu)", T0_AI), ("mốc request đầu", T0_REQ)]:
    h = df[(df["timeStamp"] >= t0 + 60000) & (df["timeStamp"] < t0 + 240000)]
    print(f"\n## Pha giữ [60, 240) theo {name}")
    labels_table(h, 180)
    print("p95, p99 theo nearest-rank (cách AI):",
          {lb: (nearest(h[h['label'] == lb]['elapsed'], 95), nearest(h[h['label'] == lb]['elapsed'], 99)) for lb in LABELS})

print("\n## Cả lần chạy: p99 nearest-rank (cách AI) để so")
print({lb: nearest(df[df['label'] == lb]['elapsed'], 99) for lb in LABELS + [TX]})
print("RPS chia khoảng chung (end max - T0_AI):",
      {lb: round(len(df[df['label'] == lb]) / ((df['end'].max() - T0_AI) / 1000), 2) for lb in LABELS + [TX]})

print("\n## Khoảng 30 giây theo mốc AI, mỗi label (weibull | nearest-rank)")
d = df.assign(slot=((df["timeStamp"] - T0_AI) // 30000).astype(int))
rows = []
for s, g in d.groupby("slot"):
    r = {"from_s": s * 30, "thr_all": int(g["allThreads"].max()), "thr_req": int(g[~g["is_tx"]]["allThreads"].max()),
         "req": int((~g["is_tx"]).sum()), "rps": round((~g["is_tx"]).sum() / 30, 2), "err": int((~g[~g["is_tx"]]["success"]).sum())}
    for lb, k in zip(LABELS, ["reg", "login", "me"]):
        e = g[g["label"] == lb]["elapsed"]
        r[f"{k}_avg"] = round(e.mean(), 2)
        r[f"{k}_p95w"] = round(sj.pct(e.to_numpy(), 95), 1)
        r[f"{k}_p95n"] = nearest(e, 95)
        r[f"{k}_max"] = int(e.max())
    rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))

print("\n## allThreads, thread")
d["sec"] = (d["timeStamp"] - T0_AI) // 1000
for name, g in [("mọi dòng", d), ("chỉ request", d[~d["is_tx"]])]:
    at = g.groupby("sec")["allThreads"].max()
    mid = at[(at.index >= 61) & (at.index <= 234)]
    print(name, "| đạt 100 lần đầu ở giây", int(at[at >= 100].index.min()), "| giây 61-234 min/max", int(mid.min()), int(mid.max()),
          "| giây 235-239", at[at.index >= 235].to_dict())
fr = d[~d["is_tx"]].groupby("threadName")["timeStamp"].min().sort_values()
print("Request đầu thread 1-1, 1-100 (giây theo mốc AI):", (fr.iloc[0] - T0_AI) / 1000, (fr.iloc[-1] - T0_AI) / 1000,
      "| số thread:", len(fr), "| khoảng cách trung bình:", round((fr.iloc[-1] - fr.iloc[0]) / 99 / 1000, 3))
last_end = d[~d["is_tx"]].groupby("threadName")["end"].max()
print("Thread có mẫu cuối kết thúc trước giây 235:", int(((last_end - T0_AI) / 1000 < 235).sum()))
fr_reg = d[(d["label"] == LABELS[0])].sort_values("timeStamp").groupby("threadName").head(1)
fr_reg = fr_reg.assign(n=fr_reg["threadName"].str.extract(r"-(\d+)$")[0].astype(int)).sort_values("n")
print("Register đầu của thread 7-13 (elapsed, Connect):",
      fr_reg[(fr_reg["n"] >= 7) & (fr_reg["n"] <= 13)][["n", "elapsed", "Connect"]].values.tolist())

print("\n## Số vòng, lỗi, mã")
print("Đếm label:", df["label"].value_counts().to_dict(), "| success=false:", int((~df["success"]).sum()),
      "| responseCode request:", req_all["responseCode"].value_counts().to_dict())
print("Register thành công:", int((df[df['label'] == LABELS[0]]['success']).sum()))

print("\n## Login theo số tài khoản trong bảng (tính độc lập)")
reg_end = np.sort(df[(df["label"] == LABELS[0]) & df["success"]]["end"].to_numpy())
lg = df[df["label"] == LABELS[1]].copy()
lg["users"] = 2 + np.searchsorted(reg_end, lg["timeStamp"].to_numpy(), side="right")
lg["bin"] = pd.cut(lg["users"], [0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 5000])
out = lg.groupby("bin", observed=True)["elapsed"].agg(n="size", avg="mean", mx="max")
out["p50w"] = lg.groupby("bin", observed=True)["elapsed"].apply(lambda s: sj.pct(s.to_numpy(), 50))
out["p95w"] = lg.groupby("bin", observed=True)["elapsed"].apply(lambda s: sj.pct(s.to_numpy(), 95))
out["p95n"] = lg.groupby("bin", observed=True)["elapsed"].apply(lambda s: nearest(s, 95))
print(out.round(2).to_string())
print("users max:", int(lg["users"].max()), "| Pearson r:", round(float(lg[["users", "elapsed"]].corr().iloc[0, 1]), 3),
      "| hệ số góc ms/1000 tài khoản:", round(float(np.polyfit(lg["users"], lg["elapsed"], 1)[0] * 1000), 3))

print("\n## Kết nối")
rq = req_all.sort_values(["threadName", "timeStamp"]).copy()
rq["gap"] = (rq["timeStamp"] - rq.groupby("threadName")["end"].shift()) / 1000
c = rq[rq["Connect"] > 0]
cc = c[c["gap"].notna()]
print("Connect>0:", len(c), c["label"].value_counts().to_dict(), "| bỏ mẫu đầu thread:", len(cc), cc["label"].value_counts().to_dict())
print("Connect avg/max:", round(cc["Connect"].mean(), 2), int(cc["Connect"].max()), "| gap min/max:", round(cc["gap"].min(), 3), round(cc["gap"].max(), 3))
print("Tỉ lệ 271 trên số mẫu request:", round(100 * len(cc) / len(req_all), 2), "%")
for lb in LABELS[:2]:
    a = rq[(rq["label"] == lb) & rq["gap"].notna()]
    print(lb, "elapsed avg Connect>0 / =0:", round(a[a["Connect"] > 0]["elapsed"].mean(), 2), round(a[a["Connect"] == 0]["elapsed"].mean(), 2))
print("bytes avg:", req_all.groupby("label")["bytes"].mean().round(1).to_dict())

print("\n## Cụm mẫu chậm (mốc AI)")
rq["t"] = (rq["timeStamp"] - T0_AI) / 1000
w = rq[(rq["t"] >= 150) & (rq["t"] < 156) & (rq["elapsed"] >= 10)]
print("Giây 150-156, elapsed >= 10:", len(w), w["label"].value_counts().to_dict())
s = rq[rq["elapsed"] >= 10].groupby(rq["t"].astype(int)).size()
print("Giây có >= 3 mẫu >= 10 ms:", s[s >= 3].to_dict())
w2 = rq[(rq["t"] >= 190) & (rq["t"] < 200)]
print("Giây 190-200 (ảnh thứ hai 16:04:21): mẫu", len(w2), "| >= 10 ms:", int((w2["elapsed"] >= 10).sum()), "| max", int(w2["elapsed"].max()))

print("\n## monitor.csv")
m = pd.read_csv(sys.argv[3])
m["time"] = pd.to_datetime(m["time"])
t0l = pd.Timestamp(T0_AI, unit="ms", tz="UTC").tz_convert("Asia/Bangkok").tz_localize(None)
m["s"] = (m["time"] - t0l).dt.total_seconds()
print("Dòng:", len(m), "| PID:", m["pid"].unique().tolist(), "| từ", m["time"].min(), "tới", m["time"].max())
for col in ["cpu_pct", "cpu_pct_one_core", "rss_mb", "private_mb", "sys_cpu_pct", "sys_mem_pct", "handles"]:
    print(f"{col}: min {m[col].min()} max {m[col].max()} avg {m[col].mean():.2f}")
run = m[(m["s"] >= 0) & (m["s"] <= 240)]
hold = m[(m["s"] >= 60) & (m["s"] <= 240)]
print("Dòng trong lần chạy:", len(run), "| CPU một lõi avg/max:", round(run["cpu_pct_one_core"].mean(), 2), run["cpu_pct_one_core"].max(),
      "| pha giữ min/max:", hold["cpu_pct_one_core"].min(), hold["cpu_pct_one_core"].max())
for a_, b_ in [(60, 240), (60, 160), (160, 240)]:
    h = m[(m["s"] >= a_) & (m["s"] <= b_)]
    print(a_, b_, len(h), {col: round(float(np.polyfit(h["s"] / 60, h[col], 1)[0]), 2) for col in ["rss_mb", "private_mb"]},
          "private min/max", h["private_mb"].min(), h["private_mb"].max())
print(m[["time", "s", "cpu_pct_one_core", "private_mb", "handles", "sys_cpu_pct"]].iloc[[13, 14, 23, 24, 32, 33, 35, 41, -3, -2, -1]].to_string(index=False))
```
