# Bước `workload`: Phạm vi, workflow, tham số, ngưỡng

Đầu ra: `<work>/ai_raw/workload.md` (bản AI), sau đó `<work>/01_workload.md` (bản chốt).

## Hỏi trước khi viết

Hỏi gộp một lượt, mỗi câu có phương án và đề xuất:

1. **Workflow và endpoint:** Đưa danh sách request theo thứ tự (method, đường dẫn, nhóm endpoint) lấy từ dự án (README, bảng phân công) và đặc tả, để sinh viên xác nhận. Không thêm, bớt request khi chưa hỏi.
2. **Đặc điểm hệ thống ảnh hưởng tải:** Liệt kê những gì đọc được (khóa tài khoản, dữ liệu reset khi khởi động, dữ liệu trong RAM, token có hạn không, endpoint tin dữ liệu client gửi), mỗi điểm kèm nguồn (file:dòng, mục đặc tả). Hỏi sinh viên có điểm nào cần thêm hay sai không.
3. **Kịch bản cần làm:** Load, Stress, Spike; Soak có plan riêng không (hay dùng Load chạy lâu hơn).
4. **Máy chạy:** Cấu hình (CPU, số luồng, RAM) đọc bằng lệnh chỉ đọc hoặc hỏi; JMeter và hệ thống có chạy chung máy không.
5. **Ngưỡng:** Đặc tả có yêu cầu phi chức năng về thời gian phản hồi, số người dùng không. Không có thì đề xuất và hỏi.

## Nội dung bản AI

Theo thứ tự:

1. **Phạm vi:** Bảng request: Thứ tự, tên request (label), method, đường dẫn, nhóm endpoint (auth-heavy, read-heavy, transactional), dữ liệu vào (từ CSV hay từ request trước), dữ liệu lấy ra (token, id), câu đặc tả làm oracle.
2. **Đặc điểm hệ thống ảnh hưởng tải:** Mỗi điểm: Hiện tượng, nguồn, hệ quả cho thiết kế (ví dụ "khóa sau 2 lần sai: Mỗi thread một tài khoản, không có bước sai mật khẩu trong vòng lặp").
3. **Workflow của một người dùng ảo:** Từng bước, think-time sau bước nào và bao lâu, bước nào chỉ làm một lần (đăng ký, đăng nhập) và bước nào lặp. Giải thích ngắn mỗi bước phủ nhóm endpoint nào, và vì sao workflow phủ đủ ba nhóm.
4. **Tỉ lệ request:** Số request mỗi loại trong một vòng; tỉ lệ đọc / ghi; so với thực tế (người dùng xem nhiều hơn mua) và lý do.
5. **Tham số từng kịch bản:** Bảng: Kịch bản, mục đích, số thread, ramp-up, thời gian giữ, tổng thời gian, hình dạng tải (xem `jmeter-patterns.md` mục 3), think-time, RPS ước tính, số mẫu và cỡ `.jtl` ước tính. Lý do cho từng con số (máy, mục đích kịch bản, kết quả chạy thử nếu có). Stress nêu cách tìm điểm gãy; Spike nêu tải nền, đỉnh, thời điểm; Soak nêu tải giữ và thời lượng.
6. **Ngưỡng đạt:** Bảng: Kịch bản, p95 (ms), error % tối đa, điều kiện khác (RPS tối thiểu, không crash). Căn cứ từng ngưỡng; ngưỡng tự đề xuất thì có câu hỏi mở.
7. **Listener:** Mỗi plan một loại khác nhau (`jmeter-patterns.md` mục 10), lý do chọn loại nào cho kịch bản nào.
8. **Khóa tài khoản và reset:** Cách tránh khóa dưới tải; cách phát hiện khóa trong `.jtl`; các bước reset giữa hai lần chạy (theo dự án); dữ liệu nào mất khi reset.
9. **Đo tài nguyên:** Theo dõi tiến trình nào, bằng gì (Task Manager cho ảnh, `monitor_process.py` cho số liệu), chụp lúc nào.
10. **Rủi ro làm lệch kết quả:** Chạy chung máy, dữ liệu tăng dần trong lúc chạy (giỏ hàng trong RAM, bảng không có index), cache, máy ngủ.
11. **Giả định** `GĐ-nn` và **câu hỏi** `CH-workload-nn`.

## Kiểm trước khi giao

- Checklist `workload` trong `lessons.md`.
- `check_jmx.py format ai_raw/workload.md`.

## Bản chốt `01_workload.md`

Bản đầy đủ theo cùng thứ tự mục, đã áp quyết định của sinh viên, cuối file có bảng "Thay đổi so với bản AI" (`assets/templates/changes_table.md`). Câu hỏi mở đã trả lời ghi rõ phương án chọn. Kiểm `check_jmx.py changes` và `format`.

Commit: Bản AI `[<phạm vi>][design] Add AI workload model (AI draft)`; bản chốt `[<phạm vi>][design] Review workload model and scenario parameters` (theo quy ước dự án nếu khác).
