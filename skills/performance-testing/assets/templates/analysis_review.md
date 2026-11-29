# Kiểm bản phân tích của AI

- Bản AI: `ai_raw/analysis.md` (commit `<hash>`)
- Log dùng để kiểm: <Các file .jtl, monitor.csv>
- Công cụ tính lại: `summarize_jtl.py`, `monitor_process.py --summary` (lệnh ghi ở từng dòng)

## 1. Từng con số của AI

| Mã | Vị trí trong bản AI | AI viết | Giá trị đúng | Lệnh hoặc dòng log | Kết luận | Vì sao AI sai |
|---|---|---|---|---|---|---|
| S-01 | <Mục, câu> | <Số AI ghi> | <Số tính lại> | <Lệnh, bộ lọc, cột> | Đúng / Sai / Không kiểm được | <Bỏ trống nếu Đúng> |

Tổng: <n> số, <a> đúng, <b> sai, <c> không kiểm được.

## 2. Chỗ AI hiểu sai (giải thích)

Mỗi số `Sai` quan trọng một đoạn: AI nói gì, giá trị đúng trong `.jtl` là gì (trích dòng hoặc bảng), AI sai ở bước nào (đọc cột, lọc, công thức, suy luận), hệ quả nếu tin AI.

## 3. Ngưỡng AI đề xuất

| Ngưỡng | AI đề xuất | Nhận xét | Chốt |
|---|---|---|---|

## 4. Đề xuất tối ưu của AI

| Mã | Đề xuất | Kết luận | Lý do và căn cứ |
|---|---|---|---|
| O-01 | <Làm gì, ở đâu> | Feasible / Hallucinated | <Căn cứ kiểm được: file:dòng, tài liệu thư viện, số liệu điểm nghẽn> |
