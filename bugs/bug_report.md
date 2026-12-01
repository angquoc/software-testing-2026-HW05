# Bug report: W3 Khách mới đăng ký rồi mua

Trạng thái: AI soạn (bước `bugs` của skill), sinh viên duyệt cả 2 đề xuất (tiếng Việt, FR-01) và cho phép AI chạy lệnh đăng. Đã đăng 2026-12-01: Issue [#120](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120), bình luận vào [#119](https://github.com/angquoc/software-testing-2026-HW02-group/issues/119#issuecomment-7300314551). Ảnh do sinh viên tải lên GitHub; AI đối chiếu MD5 với ảnh trong `results/` rồi gắn vào (#120: 3 ảnh, bình luận #119: 2 ảnh). Nội dung trên GitHub giống `issue_drafts/`. Ảnh trang Issues: `bugs/issues_hw05.png`.

Repo Issues: https://github.com/angquoc/software-testing-2026-HW02-group/issues

Nguồn: `design/02_review.md`, `design/03_results.md` (Load, Stress, Spike, Soak, bản đã chốt); `WORKFLOW.md` mục 6; README repo nhóm mục 7.4 (tiêu đề, label, thang severity). `analysis/04_analysis.md` (Task 2) có sau khi đăng issue; phát hiện S-80 (một phần cơn từ chối kết nối do kết nối của JMeter hết hạn TTL 60 giây cùng lúc) bổ sung bằng bình luận vào [#120](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120#issuecomment-7300783250) (`issue_drafts/03_comment_120_ttl.md`), severity giữ `medium`.

Issue đã có trên repo nhóm, kiểm ngày 2026-12-01 10:56 bằng `gh issue list --state all --label "hw: HW05"` và tìm theo từ khóa (`refused`, `Connection reset`, `spike`, `stress`, `p95`, `latency`, `performance`, `timeout`, `index`): Chỉ có #119 ([23120046][FR-03][API][Soak], chậm dần trên đường ghi SQLite, severity low). Chưa có issue nào về từ chối kết nối dưới tải.

## Đề xuất

| # | Phát hiện | Loại | Severity | Issue | Kịch bản, số thread | Bằng chứng |
|---|---|---|---|---|---|---|
| 1 | Backend từ chối kết nối ("Connection refused") khi tải dồn đột ngột tới 2.000 người dùng; cả người dùng nền cũng lỗi; không trả 429/503 | Hiệu năng | Medium | Tạo mới: [#120](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120) (`issue_drafts/01_spike_connection_refused.md`) | Spike 50 + 1.950 thread; thấy thêm ở Stress bậc 2.000 thread | `results/Spike/23120061_Spike_20261201.jtl`: 31.771 lỗi `HttpHostConnectException` (31.147 nhóm đỉnh, 624 nhóm nền) và 63 `SocketException`, giây 236 đến 251,2, dòng lỗi đầu 57.572; Stress chính thức 173 `SocketException` từ giây 480; Stress hỏng 18.334 `HttpHostConnectException` từ dòng 269.969; ảnh `spike_peak_errors.png`, `spike_response_time_graph.png`, `spike_peak_2000.png` |
| 2 | Thời gian phản hồi gãy ở 1.600 thread (p95 Tổng 125 → 1.850 ms, RPS chỉ tăng 9%) trong khi CPU `node.exe` khoảng 30% một lõi, Disk 69%; Soak 960 thread chậm dần nhẹ | Hiệu năng | Low (giữ của #119) | Bình luận vào [#119](https://github.com/angquoc/software-testing-2026-HW02-group/issues/119#issuecomment-7300314551) (`issue_drafts/02_comment_119.md`) | Stress 1.600 và 2.000 thread; Soak 960 thread | `results/Stress/23120061_Stress_20261130.jtl` bậc 4 và 5; `results/Soak/23120061_Load_20261130.jtl` 5 phút đầu và cuối; ảnh `stress_step4_1600.png`, `stress_step5_2000.png` |

Chọn severity theo thang HW05 (README repo nhóm mục 7.4), đi lần lượt từng câu:

- Phát hiện 1: Câu 1 (backend dừng, mất hay hỏng dữ liệu, ghi sai khi nhiều người dùng): Không, backend chạy tiếp cùng PID, không có lỗi assertion nào về dữ liệu. Câu 2 (lỗi ở mức tải dự kiến, Load 100 thread): Không, Load 0 lỗi. Câu 3 (lỗi chỉ xuất hiện khi vượt tải dự kiến): Có. Chọn `severity: medium`.
- Phát hiện 2: Câu 1 đến 3: Không (bậc 1.600 thread 0 lỗi). Câu 4 (chỉ chậm hơn ngưỡng khi vượt xa tải dự kiến, không có lỗi response): Có, 1.600 thread gấp 16 lần tải dự kiến. Khớp `severity: low` của #119 nên bình luận vào đó thay vì tạo issue mới.

Lý do bình luận thay vì tạo mới ở phát hiện 2: #119 nêu nghẽn ở đường ghi SQLite và đã kiểm bằng WAL; số liệu W3 (CPU của `node.exe` thấp, đĩa bận lúc gãy) khớp với giả thuyết đó nhưng chưa được kiểm riêng. Bình luận cũng ghi điểm khác: Soak của W3 không thấy thông lượng giảm một nửa như #119.

## Phát hiện không báo

| Phát hiện | Lý do không báo |
|---|---|
| Lỗi chức năng dưới tải | Không có: 0 lỗi assertion ở Load, Stress, Spike, Soak (mọi lỗi đều ở mức kết nối). Response sai đặc tả không xuất hiện trong body đã kiểm |
| Các bug cũ #14 (giỏ không xóa sau thanh toán), #90, #91 (khóa tài khoản) | Workflow W3 không kiểm các hành vi này dưới tải (không đọc lại giỏ, không đăng nhập sai), nên không có số liệu mới để bình luận |
| Spike: Hồi phục chậm theo tiêu chí CH-workload-06a (p95 9 ms sau đỉnh so với 5 ms trước đỉnh) | Theo từng label, p95 sau đỉnh không cao hơn trước đỉnh; mức vài mili giây không phải vấn đề với người dùng (`03_results.md` mục Spike) |
| Percentile của HTML report chỉ tính trên 20.000 mẫu cuối mỗi label | Là hành vi của JMeter (`jmeter.reportgenerator.statistic_window`), không phải bug của EShop; đã ghi ở `03_results.md` và chuyển vào skill |
| Soak: RAM của backend | Dao động răng cưa 91,8 đến 219,6 MB, không tăng đều trong 10 phút (`03_results.md` mục Soak) |

## Lệnh đăng (đã chạy 2026-12-01 khi sinh viên cho phép)

Tạo issue mới (phát hiện 1):

```
gh issue create -R angquoc/software-testing-2026-HW02-group --title "[23120061][FR-01][API][Spike] Backend từ chối 31.771 kết nối (Connection refused) khi 1.950 người dùng vào trong 10 giây, cả người dùng nền cũng lỗi" --body-file bugs/issue_drafts/01_spike_connection_refused.md --label "bug" --label "severity: medium" --label "pool: A" --label "platform: api" --label "scenario: spike" --label "scenario: stress" --label "hw: HW05" --label "kind: performance"
```

Bình luận vào #119 (phát hiện 2):

```
gh issue comment 119 -R angquoc/software-testing-2026-HW02-group --body-file bugs/issue_drafts/02_comment_119.md
```

Sau khi đăng: Sinh viên tải ảnh lên GitHub (`gh` không tải ảnh lên được); AI gắn link ảnh vào nội dung bằng `gh issue edit 120 --body-file bugs/issue_drafts/01_spike_connection_refused.md` và `gh api -X PATCH repos/angquoc/software-testing-2026-HW02-group/issues/comments/7300314551 -F body=@bugs/issue_drafts/02_comment_119.md`. Sinh viên chụp trang Issues lọc `label:"hw: HW05"` (`bugs/issues_hw05.png`).

## Ảnh trang Issues

Trang Issues của repo nhóm lọc `is:issue state:open label:"hw: HW05"`, chụp 2026-12-01 11:21: #120 (của 23120061, 8 label) và #119 (của 23120046, 1 bình luận là bình luận của 23120061).

![Issues HW05](issues_hw05.png)
