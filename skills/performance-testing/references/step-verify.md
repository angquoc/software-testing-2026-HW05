# Bước `verify`: Kiểm bản phân tích của AI

Đầu ra: `04_analysis.md` trong thư mục phân tích (mẫu `assets/templates/analysis_review.md`).

## Tính lại

1. Liệt kê **mọi con số** trong `ai_raw/analysis.md` (kể cả số trong câu văn), mỗi số một mã `S-nn`, kèm vị trí trong bản AI.
2. Tính lại từng số từ `.jtl` thô bằng `summarize_jtl.py` với đúng bộ lọc AI nói đã dùng; nếu AI dùng bộ lọc sai thì tính cả theo bộ lọc đúng. Số của `monitor.csv` tính bằng `monitor_process.py --summary` hoặc đọc thẳng file.
3. So sánh: `Đúng` (lệch trong sai số làm tròn), `Sai`, `Không kiểm được` (AI không nói cách tính, số không có trong log). Ghi lệnh đã chạy cho từng số.
4. Mỗi số `Sai`: Giá trị đúng trích từ `.jtl` (bảng từ script hoặc các dòng log cụ thể), và **vì sao AI sai**. Các kiểu hay gặp:
   - Nhầm avg với p95, hay median với p50 của một label khác.
   - Cộng dòng mẫu cha của Transaction Controller vào tổng (đếm trùng).
   - Tính RPS trên cả thời gian ramp-up, hoặc chia cho thời lượng plan thay vì thời gian thật.
   - Tính error % trên một label nhưng gọi là tổng, hoặc gộp lỗi assertion thời gian với lỗi HTTP.
   - Lấy `Latency` thay cho `elapsed`.
   - Gộp mẫu của setUp vào tải chính.
   - Nhận xét ngược với số liệu (nói ổn định khi p95 tăng đều).
5. **Ngưỡng đề xuất:** Có khớp số liệu và `01_workload.md` không; ngưỡng nào hợp lý, ngưỡng nào không, vì sao.
6. Dừng: Đưa bảng nháp cho sinh viên chốt từng dòng.

## Đề xuất tối ưu

Mỗi đề xuất của AI một dòng: Kết luận `Feasible` hoặc `Hallucinated`, lý do có căn cứ:

- `Feasible`: Làm được với hệ thống này (thư viện, CSDL, kiến trúc thật), nhắm đúng điểm nghẽn có số liệu; nêu chỗ trong mã (nếu dự án cho đọc) hoặc tài liệu của thư viện.
- `Hallucinated`: Dựa trên thứ hệ thống không có hoặc không làm được (tính năng không tồn tại trong thư viện, thành phần không có trong kiến trúc), hoặc nhắm vào điểm nghẽn không có trong số liệu.
- Đề xuất làm được nhưng không giúp workflow đang test thì vẫn ghi `Feasible`, thêm "không giúp workflow này" và lý do.

Kiểm khi cần bằng tài liệu chính thức của thư viện, không đoán. Không sửa mã của hệ thống để thử, trừ khi dự án cho phép.

Kiểm: `check_jmx.py format`. Commit: Chỗ AI đọc sai `[T2][review] Correct misread metrics with raw JTL values`; đề xuất tối ưu `[T2][optimize] Classify AI optimization proposals` (theo quy ước dự án).
