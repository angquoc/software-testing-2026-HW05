# W3 Khách mới đăng ký rồi mua: Kiểm bản phân tích của AI

- Bước: `verify` (Task 2). AI tính lại và đối chiếu; sinh viên chốt
- Thời gian tạo: 2026-12-01 10:58 (UTC+7); chốt: 2026-12-01 11:08 (UTC+7)
- Người chốt: Nguyễn Thị Ánh Ngọc (23120061)
- Bản AI: `ai_raw/analysis.md` (commit `73405f2`)
- Log dùng để kiểm: Năm file `.jtl` (`results/Load/`, `results/Stress/`, `results/Spike/`, `results/Soak/`, `results/Stress_failed_run1/`), `monitor.csv` và `jmeter.log` của năm thư mục đó
- Công cụ tính lại:
  - `summarize_jtl.py` của skill (percentile cách "weibull", khớp HTML report khi label dưới 20.000 mẫu).
  - `analysis/verify/verify_blocks.py`: Đối chiếu từng ô của mọi bảng theo label trong bản AI, dùng hàm `load`, `row` của `summarize_jtl.py`.
  - `analysis/verify/verify_other.py`: Tính lại các số còn lại (theo thời gian, lỗi, cửa sổ, `monitor.csv`). Code viết mới, không dùng script của AI.
  - Lệnh đọc cấu hình: `javap` trên `ApacheJMeter_http.jar`, `node -p`, `git show`.

Lệnh dùng trong cột "Lệnh":

| Mã lệnh | Lệnh |
|---|---|
| [A] | `python -I -X utf8 .claude/skills/performance-testing/scripts/summarize_jtl.py <file .jtl> --timeline <30, 10, 60> --compare-stats <thư mục>/html/statistics.json` |
| [B] | `python -I -X utf8 analysis/verify/verify_blocks.py .claude/skills/performance-testing/scripts analysis/ai_raw/analysis.md` |
| [C] | `python -I -X utf8 analysis/verify/verify_other.py .claude/skills/performance-testing/scripts` (mục in ra ghi trong ngoặc, ví dụ [C Cửa sổ Spike]) |
| [D] | `javap -c -p -constants -classpath C:\tools\apache-jmeter-5.6.3\lib\ext\ApacheJMeter_http.jar org.apache.jmeter.protocol.http.sampler.HTTPHC4Impl` |

Kết luận dùng bốn loại:

- `Đúng`: Bằng giá trị tính lại sau khi làm tròn tới số chữ số AI in.
- `Đúng, lệch cách tính`: Lệch chỉ do cách tính AI đã ghi rõ trong bản AI (percentile nội suy tuyến tính, GĐ-03; làm tròn mốc thời gian trong script), kết luận rút ra không đổi (CH-verify-01).
- `Sai`: Số hoặc diễn giải không khớp log, cấu hình hay mã.
- `Không kiểm được`: Ước lượng, hoặc không có số đo trong log.

Quyết định đã chốt:

| Câu | Chọn | Nội dung |
|---|---|---|
| CH-verify-01 | c | Lệch do cách tính để thành loại riêng `Đúng, lệch cách tính`, không gộp vào `Đúng` hay `Sai` |
| CH-verify-02 | a | Script kiểm `analysis/verify/verify_blocks.py`, `verify_other.py` commit cùng file này |
| CH-verify-03 | b | Phát hiện TTL 60 giây của JMeter (S-80) chỉ ghi ở file này và ở bước `bugs`; không sửa `03_results.md`, không chạy lại Spike |
| Ngưỡng | Theo nhận xét | Cột "Chốt" ở mục 3 |

Lưu ý về HTML report: `statistics.json` của Stress, Spike, Soak và lần hỏng lệch percentile với `summarize_jtl.py` ở mọi label trên 20.000 mẫu, vì dashboard tính percentile trên 20.000 mẫu cuối (`jmeter.reportgenerator.statistic_window`, `03_results.md` đã ghi). Giá trị đúng dưới đây tính trên mọi mẫu.

## 1. Từng con số của AI

Khối số chép từ script (mục 2 đến 4 của bản AI) đối chiếu theo khối (S-01 đến S-05), số trong câu văn và bảng viết tay mỗi ý một dòng (S-06 trở đi). Một dòng có thể gồm vài số cùng nguồn, cùng cách tính.

| Mã | Vị trí trong bản AI | AI viết | Giá trị đúng | Lệnh hoặc dòng log | Kết luận | Vì sao AI sai |
|---|---|---|---|---|---|---|
| S-01 | Mục 2.1 tới 2.5, mọi khối bảng theo label (104 dòng, 936 ô) | `n`, `err%`, `avg`, `max`, `rps`, `p50` | 520 ô `n`, `err%`, `avg`, `max`, `rps` và 104 ô `p50` khớp hết; 112 / 312 ô `p90`, `p95`, `p99` lệch. Lệch tuyệt đối lớn nhất 48,5 ms (`GET /api/users/me` p95 bậc 5: AI 2755,8, đúng 2804,3); lệch tương đối lớn nhất 25% (`GET /api/orders/:id` p99 pha hồi phục: AI 3, đúng 4 ms) | [B] | Đúng, lệch cách tính | AI dùng `numpy.percentile` mặc định (nội suy tuyến tính, GĐ-03), JMeter và `summarize_jtl.py` dùng cách "weibull". Khác nhau rõ nhất ở đuôi phân bố và khi mẫu ít |
| S-02 | Mục 2.2, 2.3, 2.5, khối "Lỗi theo label" | Số lỗi theo label và thông báo, giây lỗi đầu, cuối | Khớp hết (ví dụ Stress 76, 61, 36; Spike 30.797, 279, 247, 213, 102, 73, 60, 38, 13, 12; lần hỏng 18.177, 195, 103, 76, 46, 40, 32, 20, 12, 7) | [A] mục "Lỗi theo label"; [C Lỗi] | Đúng | |
| S-03 | Mục 3.1 tới 3.4, khối theo thời gian (100 dòng, 800 ô) | `n`, `threads`, `err`, `avg`, `p95`, `maxrt`, `rps` mỗi khoảng | 782 ô khớp; 17 ô `p95` lệch, lớn nhất ở khoảng 0 của Spike (27 mẫu: AI 7,7, đúng 110,6); 1 ô `rps` lệch làm tròn (Soak giây 120: 427,0 so với 426,9) | [C Theo thời gian] | Đúng, lệch cách tính | Như S-01. Với 27 mẫu, p95 kiểu "weibull" rơi vào khoảng giữa hai mẫu lớn nhất (179 ms), kiểu tuyến tính thì không |
| S-04 | Mục 2.5, 3.2, 3.3, 3.4, khối "Cửa sổ" | Thread, RPS, ghi/giây, login/giây, số tài khoản, err, p95 theo nhóm | Số đếm, tỉ lệ, số tài khoản khớp hết; p95 lệch nhỏ, lớn nhất Spike [243, 252): AI 765,6, đúng 813,5; nhóm nền [250, 280): AI 94,8, đúng 99,8 | [C Cửa sổ] | Đúng, lệch cách tính | Như S-01 |
| S-05 | Mục 4, khối `monitor.csv` | CPU, RSS, xu hướng theo cửa sổ | Load, Spike, Soak, lần hỏng khớp. Stress lệch ở hai cửa sổ: [510, 600) CPU trung bình 42,8 (đúng 42,0), xu hướng RSS 1,08 (đúng 2,30) MB/phút; [645, 735) CPU 4,6 (đúng 4,7), xu hướng −118,98 (đúng −106,66) | [C monitor Stress] | Đúng, lệch cách tính | Script AI làm tròn `t` của `monitor.csv` tới giây (`.round()`); mốc 0 của Stress lẻ 0,167 giây nên một mẫu 5 giây bị đẩy qua biên cửa sổ |
| S-06 | GĐ-01 | Mốc 0 muộn hơn "Starting ... threads" khoảng 0,1 giây | 0,08 đến 0,13 giây ở cả năm lần chạy | `jmeter.log` dòng "Starting ... threads"; [A] dòng "Thời gian" | Đúng | |
| S-07 | GĐ-02 | `step_threads=400`; Spike đỉnh 1950; Soak `threads=960`, `rampup=120`, `duration=720` | Như AI | `jmeter.log` "Setting JMeter property", "Starting 1950 threads for group Spike peak" | Đúng | |
| S-08 | Mục 1, bảng | Số dòng 17.984, 298.938, 129.840, 315.609, 318.924; dòng request 16.036, 266.312, 91.348, 281.012, 269.897 | Như AI | [A] "Tổng số dòng trong file", dòng Tổng | Đúng | |
| S-09 | Mục 1, bảng | Mốc 0: 21:43:26,365; 02:15:15,167; 03:11:40,619; 10:03:23,797; 01:39:57,229 | Khớp tới giây (script in tới giây) | [A] "Thời gian (giờ máy)" | Đúng | |
| S-10 | Mục 1 | `wc -l` của Spike ra 320.845 dòng vật lý | 320.845 | `wc -l results/Spike/23120061_Spike_20261201.jtl` | Đúng | |
| S-11 | Mục 1, tự đối chiếu | Khớp `summary =` cuối: Load 16.036; Stress 266.312, avg 405, 173 lỗi; Spike 91.348, 31.834 lỗi; Soak 281.012, 0 lỗi | Như AI | `jmeter.log` dòng `summary =` cuối | Đúng | |
| S-12 | Mục 2.1 | TX 1948, 0 lỗi | 1948, 0 | [A] mục "Transaction Controller" | Đúng | |
| S-13 | Mục 2.1 | Pha giữ: p95 lớn nhất theo label 6 ms (`POST /api/checkout`), TOTAL 4 ms | 6,0; 4,0 | [C Cửa sổ Load] | Đúng | |
| S-14 | Mục 2.1 | RPS pha giữ 44,27; ước tính 44 | 44,27; 0,44 × 100 = 44 | [B] | Đúng | |
| S-15 | Mục 2.1 | Avg `POST /api/checkout` 3,9; `POST /api/register` 3,3; `POST /api/cart` 0,7 ms | 3,9; 3,3; 0,7 | [C Cửa sổ Load] | Đúng | |
| S-16 | Mục 2.2 | TX 32.626, 173 lỗi (0,53%) | 32.626, 173 (0,53%) | [C Lỗi Stress] | Đúng | |
| S-17 | Mục 2.2, bảng các bậc (6 dòng) | Như bảng | Khớp, trừ bậc 5 p99 3837,0 (đúng 3837,5). Cột "RPS ước tính" 176, 352, 528, 704, 880, 44 đúng phép nhân | [C Dòng TOTAL theo cửa sổ Stress] | Đúng, lệch cách tính | Như S-01 |
| S-18 | Mục 2.2 | Điểm gãy bậc 4; p95 bậc 3 125 ms, bậc 4 1850 ms | 125,0; 1850,0 | [B] | Đúng | |
| S-19 | Mục 2.2 | Error % lớn nhất 0,26% (bậc 5) | 0,26% | [B] | Đúng | |
| S-20 | Mục 2.2 | Thông lượng chững ở 570 đến 630 RPS | 570,61 (bậc 4), 629,39 (bậc 5) | [B] | Đúng | |
| S-21 | Mục 2.2 | Từ giây 481 có 173 lỗi `Connection reset` | Lỗi đầu ở giây 481,80; 173 | [C Lỗi Stress] | Đúng | |
| S-22 | Mục 2.2 | Hồi phục p95 5 ms, 0 lỗi | 5,0; 0 | [B] | Đúng | |
| S-23 | Mục 2.3 | TX 38.492, 31.834 lỗi (82,70%); theo nhóm 1825 / 1200 và 36.667 / 5458 | Như AI | [C Lỗi Spike] | Đúng | |
| S-24 | Mục 2.3, bảng theo pha (5 dòng) | Như bảng | Khớp, trừ: Đỉnh p95 1968,0 (đúng 1968,8); [250, 280) p99 913,8 (đúng 941,5); [280, 310) p95 8,3 (đúng 9,0), p99 11,0 (đúng 11,2); trước đỉnh p99 19,0 (đúng 19,2) | [C Dòng TOTAL theo cửa sổ Spike] | Đúng, lệch cách tính | Như S-01 |
| S-25 | Mục 2.3 | 31.771 / 31.834 lỗi (99,8%) là `Connection refused`, 30.797 ở `POST /api/register`; 63 `Connection reset` | Như AI | [C Lỗi Spike]; [A] cột `responseCode` | Đúng | |
| S-26 | Mục 2.3 | Lỗi trong giây 238 tới 251,2 | 237,98 tới 251,20 | [C Lỗi Spike] | Đúng | |
| S-27 | Mục 2.3 | 1351 / 2000 thread gặp lỗi; trung vị 15, nhiều nhất 165 lỗi mỗi thread | 1351; 15; 165 | [C Lỗi Spike] | Đúng | |
| S-28 | Mục 2.3 | Nhóm nền 625 lỗi, 619 ở `POST /api/register` | 625; 619 | [C Lỗi Spike] "Theo nhóm và label" | Đúng | |
| S-29 | Mục 2.4 | 0 lỗi; 281.012 mẫu; 34.597 hành trình | Như AI | [A] | Đúng | |
| S-30 | Mục 2.4 | p95 TOTAL 30 ms (5 phút đầu), 34 ms (5 phút cuối), tăng 13,3% | 30,0; 34,0; 13,3% | [C Cửa sổ Soak] | Đúng | |
| S-31 | Mục 2.4 | `GET /api/products/:id` 30 lên 35 ms (16,7%); `POST /api/login` 32 lên 36 ms (12,5%) | Như AI | [C Cửa sổ Soak] | Đúng | |
| S-32 | Mục 2.4 | RPS 424 đến 426; ước tính 0,44 × 960 = 422 | 424,0 đến 426,1; 422,4 | [C Cửa sổ Soak] | Đúng | |
| S-33 | Mục 2.4 | Giữ 10 phút | `duration` 720 − ramp-up 120 = 600 giây | `jmeter.log` "Setting JMeter property" | Đúng | |
| S-34 | Mục 2.5 | p95 bậc 4 lần hỏng 2031 ms, lần chính thức 1850 ms | 2031,0; 1850,0 | [C Cửa sổ Failed]; [B] | Đúng | |
| S-35 | Mục 2.5 | Giây 574 tới 581: 18.177 lỗi `Connection refused` ở `POST /api/register` | 18.177, sớm nhất giây 574,37; không có lỗi loại này trước giây 574 | [C Lần hỏng] | Đúng | |
| S-36 | Mục 2.5 | `POST /api/register` 50.000 dòng; `Recovery` 0 mẫu; "chưa kiểm số dòng của CSV lúc chạy" | 50.000 dòng; không có nhóm `Recovery`. CSV lúc chạy (01:39) có 50.001 dòng gồm tiêu đề; bản 200.001 dòng commit lúc 02:05 | [C Lỗi Failed] "Nhóm có mẫu"; `git show e176cd9:data/users.csv`, `git log -- data/users.csv` | Đúng | AI để ngỏ, nay kiểm được |
| S-37 | Mục 2.5 | Lần chính thức không có `Connection refused` | Chỉ có `SocketException` | [C responseCode theo lần chạy] | Đúng | |
| S-38 | Mục 3.1 | p95 4 đến 5 ms mỗi khoảng sau ramp-up; RPS 43,7 đến 44,6 | Như AI | [C Theo thời gian Load] | Đúng | |
| S-39 | Mục 3.2 | Bậc 1, 2 (tới giây 210) p95 4 đến 8 ms | Mỗi khoảng 4 đến 5 ms; cửa sổ bậc 2 là 8 ms | [C Theo thời gian Stress]; [C Cửa sổ Stress] | Đúng | |
| S-40 | Mục 3.2 | Giây 210: 15 ms; bậc 3: 88 đến 143 ms | 15,0; 88,0 đến 143,0 | [C Theo thời gian Stress] | Đúng | |
| S-41 | Mục 3.2 | Bậc 4: 658, 1177, 1625, 2212 ms | 658,0; 1177,0; 1625,7; 2212,0 | [C Cửa sổ Stress] | Đúng | |
| S-42 | Mục 3.2 | Bậc 5 p95 2262 đến 3660 ms; RPS 552 đến 706 | 2262,7 đến 3660,0; 552,3 đến 705,7 | [C Theo thời gian Stress] | Đúng | |
| S-43 | Mục 3.2 | p95 của 5 thread group gần bằng nhau ở mọi cửa sổ | Ví dụ [510, 600): 3259,6 đến 3314,0 ms | [C Cửa sổ Stress] | Đúng | |
| S-44 | Mục 3.2 | Giây 630: p95 9 ms, sau đó 4 ms | 9,0; 4,0 | [C Theo thời gian Stress] | Đúng | |
| S-45 | Mục 3.3 | Giây 180 tới 235: RPS mỗi khoảng 10 giây 658 đến 1019, p95 5 đến 27 ms | Các khoảng 10 giây chỉ tới giây 230 (180 tới 220: RPS 657,7 đến 1018,5, p95 5 đến 27); khoảng [230, 240) đã có p95 2922 ms. Cửa sổ [220, 235) p95 17 ms thì đỡ cho mốc 235 | [C Theo thời gian Spike]; [C Cửa sổ Spike] | Đúng | Câu gộp hai nguồn (khoảng 10 giây và cửa sổ [220, 235)) nên mốc 235 không đọc được từ bảng 10 giây |
| S-46 | Mục 3.3 | RPS đỉnh cao hơn trần Stress 630 | 905,4 ([200, 220)) | [C Cửa sổ Spike] | Đúng | |
| S-47 | Mục 3.3 | Giây 235 tới 243: p95 3834 ms; RPS 568 | 3835,6; 567,9 | [C Cửa sổ Spike] | Đúng | |
| S-48 | Mục 3.3 | Giây 243 tới 251: Khoảng 4400 đến 5000 lỗi mỗi giây; RPS biểu kiến 3718; trung vị lỗi 70 ms | Giây 244 tới 249: 4336 đến 5016 lỗi mỗi giây; 3717,6; 70 ms | [C Lỗi Spike]; [C Cửa sổ Spike] | Đúng | |
| S-49 | Mục 3.3 | 3571 ghi/giây ở [243, 252), phần lớn là đăng ký bị từ chối | 3571,1 | [C Cửa sổ Spike] | Đúng | |
| S-50 | Mục 3.3 | Từ giây 252 nhóm nền chạy không lỗi | Lỗi cuối ở giây 251,20 | [C Lỗi Spike] | Đúng | |
| S-51 | Mục 3.3 | p95 8 đến 9 ms từ giây 280 tới khoảng 440, rồi 4 đến 5 ms từ giây 450 | 8,0 đến 9,0; từ giây 450 là 4,0 | [C Theo thời gian Spike] | Đúng | |
| S-52 | Mục 3.4 | p95 mỗi phút 22 đến 41 ms; RPS 422 đến 428 | 22,0 đến 41,0; 421,7 đến 427,8 | [C Theo thời gian Soak] | Đúng | |
| S-53 | Mục 4 | CPU lớn nhất 70,6% (Stress), 73,4% (lần hỏng), 62,2% (Spike) của một nhân | Như AI | [C monitor] | Đúng | |
| S-54 | Mục 4; GT-01 | CPU bậc 5 trung bình 42,8% | 42,0% | [C monitor Stress] | Đúng, lệch cách tính | Như S-05 |
| S-55 | Mục 4; mục 9 | CPU toàn máy lớn nhất 63,5% (Spike, trong đỉnh); các lần khác 12,4% đến 27,3% | 63,5% ở giây 249; Load 14,1, Stress 20,6, Soak 12,4, lần hỏng 27,3 | [C monitor] | Đúng | |
| S-56 | Mục 4 | RSS lớn nhất 224,5; 223,6; 207,2; 180,8; 168,5 MB; sau tải 66 đến 86 MB | Như AI (cuối Spike 66,5, cuối Stress 85,9) | [C monitor] | Đúng | |
| S-57 | Mục 4 | `handles` khoảng 2220 (Stress, Spike), 1177 (Soak) | 2223, 2217, 2219; 1177 | [C monitor] | Đúng | |
| S-58 | Mục 4 | Soak: Xu hướng RSS 0,54 MB/phút; rơi từ 180 về 79 MB ở khoảng giây 438 | 0,54; 78,6 MB ở giây 438 | [C monitor Soak] | Đúng | |
| S-59 | Mục 4; GT-02 | CPU Soak 22,9% lên 29,9% (tăng 30,6%) | 22,92; 29,94; 30,6% | [C monitor Soak] | Đúng | |
| S-60 | Mục 4 | Load: Xu hướng RSS 19,37 MB/phút, 70 lên 168 MB | 19,37; 70,2 lên 168,4 | [C monitor Load] | Đúng | |
| S-61 | Mục 5 | Spike p95 [280, 310) 8,3 ms (> 6 ms, không đạt) | 9,0 ms; vẫn không đạt | [C Cửa sổ Spike] | Đúng, lệch cách tính | Như S-01 |
| S-62 | Mục 5 | Soak 34 / 30 = 1,13 | 1,13 | [C Cửa sổ Soak] | Đúng | |
| S-63 | NT-01 | 525 RPS (1200 thread); 425 RPS (960 thread); bậc 4 571 so với 704 | 524,86; 424,92; 570,61 | [B] | Đúng | |
| S-64 | NT-02 | 6 ms (Load), 40 ms (Soak, label chậm nhất); dư 3,3 và 2,5 lần | 6,0; 40,0 (`POST /api/checkout`, 5 phút cuối); 20 / 6 = 3,3; 100 / 40 = 2,5 | [C Cửa sổ Load, Soak] | Đúng | |
| S-65 | NT-03 | `Connection reset` 0,06% ở Stress | 173 / 266.312 = 0,065% | [A] | Đúng | |
| S-66 | NT-04 | Khoảng 2000 kết nối: Từ chối kết nối ở 2 trong 3 lần chạy | Đúng về số lần; nguyên nhân xem S-80 | [C Lỗi] | Đúng | |
| S-67 | NT-05 | RSS lớn nhất 224,5 MB; xu hướng Soak 0,54 MB/phút | Như AI | [C monitor] | Đúng | |
| S-68 | NT-06 | 29,9 / 22,9 = 1,31 | 1,31 | [C monitor Soak] | Đúng | |
| S-69 | GT-01 | p95 `POST /api/cart` bậc 4 640 ms so với 1655 đến 2108 ms; bậc 5 1119 so với 2664 đến 3624 ms | Bậc 4: 640,0 so với 1657,6 đến 2108,1; bậc 5: 1120,1 so với 2665,4 đến 3624,9 | [C Cửa sổ Stress] (bậc 4 ghép từ 4 cửa sổ 30 giây, xem [B] cho p95 cả bậc) | Đúng, lệch cách tính | Như S-01 |
| S-70 | GT-01 | Một vòng 3 lệnh ghi DB, 5 lệnh đọc | Đăng ký `INSERT` (`server.js:22-29`), đăng nhập `SELECT` + `UPDATE` (`:35`, `:47-50`), hồ sơ, 2 sản phẩm, đơn hàng `SELECT`, checkout `INSERT` (`:301-307`) | Đọc mã | Đúng | |
| S-71 | GT-01 | "197 ghi/giây ở bậc 3 còn ổn, 210 đến 220 ở bậc 4 thì gãy", nên ngưỡng khoảng 200 lệnh ghi mỗi giây | Bậc 4 có 4 cửa sổ: 219,5; 216,8; 210,4 và 203,2 ghi/giây. Cửa sổ [450, 480) chỉ 203,2 ghi/giây (gần bằng 196,8 của bậc 3) nhưng p95 cao nhất bậc (2212 ms). Tốc độ ghi giảm dần trong bậc 4 trong khi p95 tăng | [C Cửa sổ Stress] | Sai | Giới hạn model: AI chọn khoảng "210 đến 220" từ 3 trong 4 cửa sổ, bỏ cửa sổ trái với giả thuyết. Ở mô hình đóng, tốc độ ghi là hệ quả của thời gian phản hồi chứ không độc lập, nên không dùng được làm ngưỡng gây gãy |
| S-72 | GT-01 | Spike 312 đến 352 ghi/giây trong 35 giây, p95 dưới 30 ms; 457 đến 5280 tài khoản so với từ 15.528 | 312,3 đến 352,1; p95 17 đến 25; 457 đến 5280; 15.528 | [C Cửa sổ Spike, Stress] | Đúng | |
| S-73 | GT-02 | Hồi phục (34.007 tài khoản): Login avg 3,5, p95 5 ms; Load: avg 1,1, p95 2 ms; sản phẩm 0,9 so với 0,9, hồ sơ 0,7 so với 0,7 ms | Như AI | [C Cửa sổ Stress, Load] | Đúng | |
| S-74 | GT-02 | Tài khoản Soak 3689 lên 29.188 | 3689; 29.188 | [C Cửa sổ Soak] | Đúng | |
| S-75 | GT-03 | 173 (Stress), 63 (Spike), 374 (lần hỏng) `Connection reset`, chỉ ở sản phẩm, giỏ, checkout | 173; 63; 195 + 103 + 76 = 374; đúng 3 label đó | [C Lỗi] | Đúng | |
| S-76 | GT-03 | Stress: `Connect` = 0 ở mọi dòng lỗi; `elapsed` 1010 đến 1834 ms | Như AI | [C Lỗi Stress] | Đúng | |
| S-77 | GT-03 | Node `keepAliveTimeout` 5000 ms; JMeter `validate_after_inactivity` 4900 ms | 5000 (`node -e`, Node 24.11.0); 4900 (hằng số trong `HTTPHC4Impl`) | `node -e "console.log(require('http').createServer().keepAliveTimeout)"`; [D] | Đúng | |
| S-78 | GT-03 | Độ trễ của server khi tải cao khoảng 1 giây | Không có số đo độ trễ vòng sự kiện trong log | | Không kiểm được | |
| S-79 | GT-04 | Spike: 82,8% dòng `POST /api/register` có `Connect` > 0; label khác 1,5% đến 4,1%; Stress 5,9%; dòng lỗi `Connect` trung bình 78,6 ms | Như AI | [C Lỗi Spike, Stress] | Đúng | |
| S-80 | GT-04; P-02 | "JMeter mặc định đóng kết nối ở đầu mỗi vòng (`jmeter.properties:104`), nên request đầu vòng luôn mở kết nối mới" | Cả 3 plan đặt `ThreadGroup.same_user_on_next_iteration` = `true` ("Same user on each iteration"). Khi đó `HTTPHC4Impl` bỏ qua `httpclient.reset_state_on_thread_group_iteration` (chuỗi log trong class: "Thread Group is configured to simulate a returning visitor on each iteration, ignoring property value"), kết nối được giữ qua các vòng. Trong Spike, 99,8% dòng đăng ký lỗi có `Connect` > 0 nhưng chỉ 22,0% dòng đăng ký thành công; ở Soak `POST /api/register` chỉ 2,0% (thấp hơn `GET /api/products/:id` 4,6%) | `grep same_user_on_next_iteration test-plans/*.jmx`; chuỗi trong `ApacheJMeter_http.jar`; [C Spike: % dòng đăng ký]; [C Lỗi Soak] | Sai | Giới hạn model: AI đọc giá trị mặc định toàn cục trong `jmeter.properties` mà không kiểm thiết lập của Thread Group trong plan, vốn ghi đè thuộc tính đó. Số 82,8% đến từ các lần thử lại bị từ chối chứ không phải từ mỗi vòng; số của Stress và Soak (AI có in) đã trái với kết luận |
| S-81 | GT-04 | 1351 thread, 31.834 lỗi, phần lớn giây 243 tới 251, trung vị 15 | Như AI | [C Lỗi Spike] | Đúng | |
| S-82 | GT-04 | Nhóm nền 86,69% lỗi trong giây 243 tới 252 | 86,69% | [C Cửa sổ Spike] | Đúng | |
| S-83 | GT-04 | Node `backlog` mặc định 511 | `this._handle.listen(backlog \|\| 511)` | `node -p "require('net').Server.prototype._listen2.toString()"` | Đúng | |
| S-84 | GT-04 | RSS cao nhất 207,2 MB ở giây 244 | 207,2 ở giây 244 | [C monitor Spike] | Đúng | |
| S-85 | GT-05 | Không có mẫu 429 hay 503 | `responseCode` chỉ có 200 và `Non HTTP response code` ở cả năm lần | [C responseCode theo lần chạy] | Đúng | |
| S-86 | Mục 8 | Mỗi vòng 8 lệnh SQL (3 ghi, 5 đọc) | Như S-70 | Đọc mã | Đúng | |
| S-87 | O-01 | Login avg ở 34.000 tài khoản về khoảng 1,1 ms | Ước lượng | | Không kiểm được | |
| S-88 | O-03 | 3 xuống 2 lệnh ghi (33%); bậc 4 khoảng 215 xuống 145 ghi/giây, "dưới mức 197 của bậc 3 vốn còn ổn" | Phép tính đúng (203,2 đến 219,5 × 2 / 3 = 135 đến 146); kỳ vọng "vốn còn ổn" dựa trên ngưỡng 200 ghi/giây đã sai ở S-71 | [C Cửa sổ Stress] | Không kiểm được | Kỳ vọng dựa trên S-71 |
| S-89 | O-04 | 8 xuống 6 lệnh SQL (25%); p95 sản phẩm bậc 4 gần 640 ms thay vì 1655 ms | 25% đúng; p95 sau tối ưu là ước lượng | Đọc mã | Không kiểm được | |
| S-90 | O-05 | `Connection reset` 173 và 63 xuống 0 | Ước lượng | | Không kiểm được | |
| S-91 | O-07 | 34.898 lần `POST /api/cart` thành công ở Soak; khoảng 10 đến 20 MB | 34.898 đúng (0 lỗi); 10 đến 20 MB là ước lượng. Xu hướng đo được 0,54 MB/phút, tức khoảng 5 MB trong 10 phút giữ | [A] Soak; [C monitor Soak] | Không kiểm được | |
| S-92 | O-08 | CPU backend chưa tới một nhân | Lớn nhất 73,4% của một nhân | [C monitor] | Đúng | |

Tổng: 92 dòng: 75 Đúng, 9 Đúng lệch cách tính, 2 Sai (S-71, S-80), 6 Không kiểm được. Riêng hai khối lớn: Bảng theo label 936 ô, 824 khớp, 112 lệch do cách tính percentile (S-01); bảng theo thời gian 800 ô, 782 khớp, 18 lệch do cách tính (S-03).

## 2. Chỗ AI hiểu sai (giải thích)

### S-80: Giả thuyết "mỗi vòng mở kết nối mới" sai, nguyên nhân thật của bão từ chối kết nối là TTL của kết nối phía JMeter

AI nói: JMeter mặc định đóng kết nối ở đầu mỗi vòng (`httpclient.reset_state_on_thread_group_iteration=true`), nên `POST /api/register` luôn mở kết nối mới; khi server chậm thì kết nối mới vượt hàng đợi `listen` và bị từ chối.

Giá trị đúng:

- Cả 3 plan bật "Same user on each iteration" (`ThreadGroup.same_user_on_next_iteration` = `true`). Mã của JMeter 5.6.3 (`HTTPHC4Impl.notifyFirstSampleAfterLoopRestart`) khi đó bỏ qua thuộc tính trên: Kết nối không đóng giữa các vòng.
- Kết nối mới (dòng thành công có `Connect` > 0) trong Spike theo giây: 119 đến 170 mỗi giây ở giây 180 tới 189 (nhóm đỉnh vào), không quá 3 mỗi giây ở giây 190 tới 238, rồi tăng lại ở giây 239 tới 249 (0 đến 142 mỗi giây, nhiều nhất 142 ở giây 249) ([C Spike: Dòng thành công có Connect > 0]). Đợt thứ hai cách đợt đầu đúng 60 giây.
- JMeter mặc định không dùng lại kết nối quá 60 giây: `httpclient4.time_to_live` = 60000 ms (lệnh [D]: `ldc_w #1690 // int 60000`; `jmeter.properties` và `user.properties` không ghi đè).

Cách hiểu đúng hơn: Khoảng 1950 kết nối của nhóm đỉnh mở trong 10 giây (giây 180 tới 190) nên cùng hết hạn ở giây 240 tới 250, và phải mở lại cùng lúc, đúng lúc server đang chậm (p95 vài giây từ giây 235). Kết nối mới bị từ chối, thread sang vòng mới ngay (`startnextloop`) và lại mở kết nối, nên lỗi tự khuếch đại như AI mô tả. Phần "tự khuếch đại" của AI vẫn đúng. Phần sai là nguồn của kết nối mới.

Cách hiểu mới vẫn là giả thuyết. Nó giải thích được mốc giây 243 nhưng không giải thích vì sao server chậm từ giây 235, trước khi kết nối hết hạn.

Hệ quả nếu tin AI:

- P-02 ("ghi trong report rằng mỗi khách mới là một kết nối mới") đưa thông tin sai vào report.
- NT-04 (ngưỡng 1200 kết nối đồng thời) gán lỗi cho số kết nối, trong khi lần Stress chính thức giữ 2000 kết nối mà không bị từ chối. Thứ gây lỗi là nhiều kết nối mở lại cùng một lúc.
- Một phần bão lỗi ở Spike do cách JMeter quản lý kết nối (TTL 60 giây, các thread của nhóm đỉnh vào cùng lúc), không chỉ do backend. Cần ghi điều này khi báo bug ở bước `bugs`.

### S-71: Ngưỡng "khoảng 200 lệnh ghi mỗi giây" là chọn số

AI nói: Bậc 3 có 197 ghi/giây còn ổn, bậc 4 có 210 đến 220 ghi/giây thì gãy, nên hàng đợi bắt đầu khi tốc độ ghi vượt khoảng 200.

Giá trị đúng ([C Cửa sổ Stress]):

| Cửa sổ | Thread | Ghi/giây | p95 (ms) |
|---|---|---|---|
| [270, 360) | 1200 | 196,8 | 125,0 |
| [360, 390) | 1600 | 219,5 | 658,0 |
| [390, 420) | 1600 | 216,8 | 1177,0 |
| [420, 450) | 1600 | 210,4 | 1625,7 |
| [450, 480) | 1600 | 203,2 | 2212,0 |

AI bỏ cửa sổ cuối: Tốc độ ghi giảm về 203 (gần bằng bậc 3) mà p95 tệ nhất. Plan là mô hình đóng (mỗi thread chờ response rồi mới gửi tiếp), nên khi thời gian phản hồi tăng thì số request mỗi giây tự giảm: Tốc độ ghi là hệ quả của hàng đợi, không phải nguyên nhân độc lập. AI tự ghi một phản ví dụ (Spike 352 ghi/giây vẫn nhanh) nhưng vẫn giữ con số 200.

Hệ quả nếu tin AI: Kỳ vọng của O-03 ("xuống dưới mức 197 vốn còn ổn") không có căn cứ; dùng 200 ghi/giây làm ngưỡng giám sát sẽ báo sai.

### Lệch do cách tính percentile (S-01, S-03, S-04, S-17, S-24, S-61, S-69)

AI ghi rõ ở GĐ-03 là dùng nội suy tuyến tính. Lệch đa số dưới 1%, lớn nhất 48,5 ms ở p95. Không kết luận nào của AI đổi theo (ví dụ S-61: 8,3 hay 9,0 ms đều vượt ngưỡng 6 ms). Với mẫu ít (khoảng đầu của Spike, 27 mẫu) hai cách khác nhau rất xa (7,7 so với 110,6 ms), nên số của AI không so thẳng được với HTML report hay `03_results.md`.

### Lệch do căn mốc `monitor.csv` (S-05, S-54)

Script AI làm tròn `t` tới giây, đẩy một mẫu qua biên cửa sổ ở Stress. CPU bậc 5 là 42,0% chứ không phải 42,8%; kết luận "chưa tới một nhân" không đổi.

## 3. Ngưỡng AI đề xuất

| Ngưỡng | AI đề xuất | Nhận xét | Chốt |
|---|---|---|---|
| NT-01 | RPS ổn định tối đa 525 (1200 thread); mức vận hành 425 (960 thread) | Khớp số liệu (S-63) và cách chọn Soak ở `01_workload.md` (CH-workload-07: 80% bậc cao nhất còn đạt, 0,8 × 1200 = 960). Chỉ đúng cho workload W3 trên máy này, JMeter chạy chung máy | Giữ: 525 RPS (1200 thread), mức vận hành 425 RPS (960 thread), ghi rõ chỉ cho workload W3 trên máy `LAPTOP-HH13KAN9`, JMeter chạy chung máy |
| NT-02 | p95 mỗi label ≤ 20 ms ở 100 thread, ≤ 100 ms ở 960 thread (kiểm hồi quy) | Có căn cứ số đo (S-64). Lý do "800 ms quá lỏng" hợp lý: p95 từ 125 lên 1850 ms trong một bậc. Biên ở 960 thread chỉ 2,5 lần, trong khi p95 mỗi phút của Soak dao động 22 đến 41 ms; một lần chạy CI ngắn có thể chạm 100 ms do dao động | Giữ: p95 mỗi label ≤ 20 ms ở 100 thread, ≤ 100 ms ở 960 thread; ở 960 thread tính trên cả pha giữ, không trên từng phút |
| NT-03 | 0% lỗi phía kết nối tới 1200 thread; error tổng ≤ 0,1% | Khớp số liệu: Bậc 1 tới 3 và Soak không có lỗi. Lưu ý lỗi kết nối một phần do JMeter (S-80) | Giữ, kèm ghi chú: Lỗi kết nối có thể một phần do JMeter mở lại kết nối khi hết TTL (S-80), cần xem thời điểm lỗi trước khi kết luận |
| NT-04 | ≤ 1200 kết nối đồng thời | Căn cứ sai (S-80): Stress chính thức giữ 2000 kết nối không bị từ chối; lỗi đến khi nhiều kết nối mở lại cùng lúc. Nếu giữ ngưỡng này cần đổi lý do, hoặc thay bằng ngưỡng về tốc độ mở kết nối mới | Bỏ: Căn cứ sai (S-80), và chưa có số đo để đặt ngưỡng về tốc độ mở kết nối mới. Hiện tượng từ chối kết nối chuyển sang bước `bugs` |
| NT-05 | RSS ≤ 250 MB; xu hướng Soak ≤ 5 MB/phút | Khớp số liệu (S-67). RSS lớn nhất 224,5 MB nên chỉ dư 11%; `private_mb` lớn nhất 243,0 MB (lần hỏng) đã gần 250. Cần nói rõ đo cột nào | Giữ: `rss_mb` (working set) ≤ 250 MB; xu hướng trong pha giữ Soak ≤ 5 MB/phút |
| NT-06 | CPU 5 phút cuối Soak ≤ 1,2 × 5 phút đầu | Khớp số liệu (S-68: 1,31, không đạt). Mẫu 5 giây và 10 phút giữ còn ngắn; nên coi là cảnh báo, không phải đạt / không đạt | Giữ làm cảnh báo, không dùng để đạt / không đạt |

## 4. Đề xuất tối ưu của AI

| Mã | Đề xuất | Kết luận | Lý do và căn cứ |
|---|---|---|---|
| O-01 | `CREATE UNIQUE INDEX` trên `users(email)` (`database.js`, sau lệnh tạo bảng dòng 50-61) | Feasible | SQLite hỗ trợ; bảng tạo lại mỗi lần bật nên đặt index ngay sau `CREATE TABLE users` trong `db.serialize`. Nhắm đúng điểm có số liệu: Login chậm theo số tài khoản (S-73: 3,5 so với 1,1 ms; các label khác không đổi). Mức lợi ở điểm gãy chưa có căn cứ (2,4 ms mỗi lần đăng nhập so với p95 hàng giây ở bậc 4). `UNIQUE` làm đăng ký trùng email trả 500 (`server.js:26`), cần đối chiếu FR-01 |
| O-02 | `PRAGMA journal_mode=WAL`, `synchronous=NORMAL` (`database.js:5`) | Feasible | `sqlite3` 6.0.1 chạy PRAGMA qua `db.run` / `db.exec`; WAL là tính năng của SQLite. Nhắm GT-01: Một kết nối duy nhất, `node-sqlite3` mặc định mở với `OPEN_FULLMUTEX` ([API wiki](https://github.com/TryGhost/node-sqlite3/wiki/API)), nên lệnh đi tuần tự; `POST /api/cart` (không chạm DB) chậm ít hơn hẳn (S-69). AI không đưa mức cải thiện bằng số, đúng mức hiểu biết hiện có |
| O-03 | Chỉ `UPDATE` khi `login_attempts` > 0 hoặc `locked_until` khác `NULL` (`server.js:47-50`) | Feasible | Dòng `user` đã có sẵn từ `SELECT *` ở `server.js:35`, không cần truy vấn thêm; giữ đúng hành vi mở khóa. Bớt 1 trong 3 lệnh ghi mỗi vòng. Kỳ vọng "dưới mức 197 vốn còn ổn" không có căn cứ (S-71) |
| O-04 | Cache sản phẩm theo id trong RAM (`server.js:159-165`) | Feasible | Chỉ có 5 sản phẩm; cần xóa cache ở các route sửa sản phẩm (`POST`, `PUT`, `DELETE /api/products`, `POST /api/admin/import-products`, `server.js:167-199`). Bớt 2 trong 8 lệnh SQL mỗi vòng. Mức p95 sau tối ưu là ước lượng (S-89) |
| O-05 | Tăng `server.keepAliveTimeout`, `headersTimeout` (`server.js:570`) | Feasible | Express 5.2.1 `app.listen` trả `http.Server` (`node_modules/express/lib/application.js:598`); Node 24.11.0 mặc định 5000 ms (S-77). Nhắm đúng lỗi có số liệu: `Connection reset` chỉ ở request sau think-time 2 đến 5 giây, trên kết nối dùng lại (S-75, S-76). Có thể sửa phía client thay thế (giảm `httpclient4.validate_after_inactivity`) |
| O-06 | Giới hạn request đang xử lý, trả 503 kèm `Retry-After`; truyền `backlog` lớn hơn cho `app.listen` | Feasible (một phần chưa kiểm) | Middleware đếm request không cần thư viện mới. `app.listen` chuyển tham số cho `server.listen(port, host, backlog)`. Hiệu quả của `backlog` trên Windows 11 Home chưa kiểm: Tài liệu Winsock chỉ nói provider chọn "giá trị tối đa hợp lý" ([listen function](https://learn.microsoft.com/en-us/windows/win32/api/winsock2/nf-winsock2-listen)). Điểm nghẽn nó nhắm (bão từ chối kết nối) một phần do JMeter mở lại kết nối cùng lúc (S-80) |
| O-07 | Xóa giỏ sau checkout thành công (`server.js:297-309`) | Feasible | Đúng FR-08 (issue #14). Mức 10 đến 20 MB không kiểm được; xu hướng RAM Soak đo được chỉ 0,54 MB/phút (S-91) |
| O-08 | Nhiều tiến trình Node (`cluster`, PM2) | Feasible, không giúp workflow này | `cluster` chạy được trên Windows. CPU backend chưa tới một nhân (S-92), và nhiều tiến trình cùng ghi một file SQLite sẽ tranh khóa. AI đã tự ghi là không khuyến nghị |
| P-01 | Plan: Nghỉ một think-time sau request lỗi (If Controller theo `${JMeterThread.last_sample_ok}`) | Feasible | Biến `JMeterThread.last_sample_ok` có sẵn trong JMeter. Nhắm đúng cơ chế tự khuếch đại có số liệu (S-27: trung vị 15 lỗi mỗi thread) |
| P-02 | Plan: Ghi trong report rằng mỗi vòng mở kết nối mới | Hallucinated | Dựa trên hành vi JMeter không áp dụng cho plan này (S-80). Plan giữ kết nối qua các vòng; kết nối chỉ mở lại khi hết TTL 60 giây hoặc khi lỗi |
