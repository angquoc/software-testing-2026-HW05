# Bước `analyze`: AI phân tích `.jtl`

Đầu ra: `ai_raw/analysis.md` trong thư mục phân tích (mặc định `<work>`; dự án có thể đặt thư mục riêng).

Bản này là output của AI; bước `verify` là phần sinh viên kiểm. Để phần kiểm có ý nghĩa, AI phân tích từ log thô, không chép kết quả đã tóm tắt.

## Hỏi trước khi viết

1. **Nguồn được đọc** (mặc định của skill, dự án đổi được):
   - Được: Các file `.jtl` của lần chạy chính thức, `01_workload.md` (tham số, ngưỡng), `monitor.csv`.
   - Không: `03_results.md`, kết quả của `summarize_jtl.py`, `statistics.json` và trang HTML report.
   - Hỏi: Có cho đọc mã nguồn backend khi đề xuất tối ưu không (không đọc thì đề xuất dựa trên số liệu và kiến thức chung; đọc thì đề xuất cụ thể hơn).
2. **Phạm vi:** Kịch bản nào, có so sánh giữa các kịch bản không.

## Nội dung bản AI

1. **Cách đọc log:** Đọc file nào, bằng cách nào (tự viết đoạn code, đọc tay), lọc gì (setUp, dòng transaction). Đoạn code tự viết thì chép vào khối code trong file.
2. **Số liệu từng kịch bản:** Số mẫu, error %, avg, p50, p90, p95, p99, max, RPS, theo label và tổng; lỗi theo loại.
3. **Diễn biến theo thời gian:** Lúc nào p95 hoặc lỗi tăng, ứng với bao nhiêu thread.
4. **Tài nguyên:** CPU, RAM của backend theo `monitor.csv`.
5. **Ngưỡng đề xuất:** p95, error %, RPS ổn định tối đa, trần bộ nhớ; lý do.
6. **Điểm nghẽn và giả thuyết nguyên nhân.**
7. **Đề xuất tối ưu:** Mỗi đề xuất một mục: Làm gì, ở đâu, kỳ vọng cải thiện chỉ số nào, bao nhiêu.
8. Mỗi con số có **nguồn**: File, cột, cách tính (ví dụ "p95 của cột `elapsed`, các dòng có label `POST /api/login`, gồm cả dòng lỗi", kèm cách tính percentile đã dùng). Số không tính được thì ghi rõ là ước lượng.

AI làm như một lần phân tích bình thường: Không cố ý làm sai, cũng không chạy `summarize_jtl.py` để đối chiếu trước khi giao.

Kiểm trước khi giao: `check_jmx.py format`. Commit: `[T2][analysis] Add AI analysis of JTL logs (AI draft)` (theo quy ước dự án).
