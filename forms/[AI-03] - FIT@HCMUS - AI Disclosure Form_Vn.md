> Bản text-based của `[AI-03] - FIT@HCMUS - AI Disclosure Form_Vn.docx` (bản binary: .docx / .pdf cùng tên).

Khoa Công nghệ Thông tin (FIT) – Trường Đại học Khoa học Tự nhiên (HCMUS)

CS423 / CSC15003 – Kiểm chứng Phần mềm (AI-augmented · 2026)

CHÍNH SÁCH AI · BIỂU MẪU — 2026 v1.0

# Biểu mẫu Khai báo Sử dụng AI

Đính kèm cho mọi bài tập có dùng AI ở bất kỳ mức nào.

Tài liệu được biên soạn lại từ Med Kharbach, PhD (2026) — Mẫu Chính sách Sử dụng AI cho Giáo dục Đại học. Giấy phép CC BY-NC-SA 4.0. Phiên bản này được FIT@HCMUS điều chỉnh cho môn CS423 / CSC15003 Kiểm chứng Phần mềm.

## 1. Thông tin Môn học & Sinh viên

| Mục | Giá trị |
|---|---|
| Môn học: | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Mã bài tập: | HW05-AI |
| Tên bài tập: | Performance Testing on EShop (JMeter: Load, Stress, Spike, Soak trên workflow W3 Khách mới đăng ký rồi mua; AI phân tích log và săn chỗ hiểu sai; đề xuất Continuous Performance Testing; Agent Skill performance-testing) |
| Cấp độ AI (1–5): | Cấp 4 – AI hỗ trợ sản xuất |
| Ngày: | 02/12/2026 |
| Họ tên sinh viên: | Nguyễn Thị Ánh Ngọc |
|  |  |
| MSSV: | 23120061 |

## 2. Câu hỏi Khai báo

### 1. Công cụ AI đã dùng:

Liệt kê mọi công cụ AI dùng cho bài tập này (ví dụ AI Tool (e.g., ChatGPT, Claude, Gemini), ChatGPT, GitHub Copilot, Cursor, Gemini).

Claude Code (Anthropic, claude-opus-5-5), chạy trong VS Code: 1 phiên điều phối (bcc9276a); 1 phiên làm Task 1 W3 (d7d13177); 1 phiên làm Soak và Task 2 (e7329821); 1 phiên ghép giọng thu âm vào video Task 1 (1ec66453); 2 phiên quay video demo Agent Skill (3a46db2a từ workload tới run, 0ec4cb3f từ analyze tới bugs); 2 phiên mở rồi dừng sau vài phút (97036731, 100db8e8). Không dùng công cụ AI nào khác. Công cụ kiểm thử: Apache JMeter 5.6.3 (non-GUI, HTML report), Task Manager của Windows làm resource monitor, script monitor_process.py ghi CPU và RAM của node.exe.

### 2. Giai đoạn nào của bài tập có dùng AI:

Tick tất cả: [x] brainstorm  [x] outline  [x] viết nháp  [x] phản hồi  [x] sửa chữa  [x] code  [x] phân tích dữ liệu  [x] thiết kế đồ hoạ  [x] khác (ghi rõ).

Khác: Dẫn AI qua từng bước của Agent Skill performance-testing (workload, data, plan, review, run, analyze, verify, bugs; bản gốc của AI lưu trong design/ai_raw/, analysis/ai_raw/, demo/auth-heavy/ai_raw/); chạy thử plan vài thread khi tôi nhờ; soạn và đăng issue, bình luận lên GitHub sau khi tôi duyệt; ghép giọng thu âm của tôi vào video Task 1 theo mốc; một phiên riêng điều phối, kiểm từng bước và sửa skill theo đề xuất tôi duyệt. Code: 3 test plan .jmx, script sinh CSV, Agent Skill và 3 script (check_jmx.py, summarize_jtl.py, monitor_process.py), script Task 3 (decide.py, p95_gate.py, demo_gate.py, perf-ci.yml), script xuất prompt log, PDF, đóng gói. Phân tích dữ liệu: Tóm tắt và tính lại số liệu từ .jtl và monitor.csv. Thiết kế đồ hoạ: Flow chart Task 3 (Graphviz).

### 3. Prompt / nhiệm vụ chính cho AI:

Dán nguyên văn 2–3 prompt quan trọng nhất. Để xem đầy đủ, đính kèm Phụ lục A (prompt_log.md).

(1) C01, Claude Code, 19:33 28/11/2026 (phân tích đề): "Đọc kỹ đề bài của HW05, cùng với các nội dung liên quan (yêu cầu, template, slide,...) rồi tổng hợp cho tôi đề bài yêu cầu những gì, cần chuẩn bị những gì, sẽ nộp những gì thật chi tiết. [...]"

(2) C24, Claude Code, 12:33 30/11/2026 (review workload model): "Chốt câu hỏi: 01a 02a 03a 04a 05a 06a 07a 08a 09a. Ngoài ra cần xem xét và sửa, bổ sung vài chỗ trước khi sang bước plan: 1. Ghi rõ Header Authorization: Bearer ${token} cho cả bước 6 (POST /api/cart) và bước 7 (POST /api/checkout), kèm Content-Type: application/json cho tất cả request POST (bước 1, 2, 6, 7). 2. Xử lý kiểu số của price và total_amount [...] 4. Đổi 'đỉnh 60 giây (giây 180 tới 250)' thành 'đỉnh ramp-up 10 giây + giữ 60 giây (giây 180 tới 250)' [...]"

(3) C99, Claude Code, 09:35 01/12/2026 (Task 2): "Bắt đầu Task 2 (analyze và verify): hiện repo đã có đủ dữ liệu và kết quả chạy chính thức của Load, Stress, Spike trong design/03_results.md và thư mục results/ [...]"

Toàn bộ prompt có timestamp, nguyên văn: Phụ lục A (prompt_log.md).

### 4. Phần cụ thể AI đóng góp:

Càng cụ thể càng tốt. Ví dụ: 'AI sinh TC01–TC15 ở Mục 3.2; tôi viết lại TC04 và TC11; AI KHÔNG đóng góp vào Mục 1, 2, 4, hoặc AI Critique.'

Task 1: AI viết bản gốc workload model, dữ liệu CSV và script sinh CSV, 3 test plan (lưu nguyên văn trong design/ai_raw/), các bản review soạn theo quyết định của tôi (01_workload.md, 02_review.md), phần chạy thử vài thread khi tôi nhờ, 03_results.md tóm tắt từ .jtl và monitor.csv, bugs/bug_report.md, nội dung issue #120 và bình luận #119 cùng việc đăng bằng gh sau khi tôi duyệt, hardware_report.md từ ảnh dxdiag tôi chụp, ghép giọng thu âm vào video. Task 2: Bản phân tích .jtl của AI (analysis/ai_raw/analysis.md) và phần tính lại, đối chiếu (analysis/04_analysis.md, analysis/verify/). Task 3: Toàn bộ ci-proposal/. Agent Skill: Toàn bộ skills/performance-testing/, các lần sửa theo đề xuất tôi duyệt, các file trong demo/auth-heavy/ và issue #121. Chung: WORKFLOW.md, README, report.md, các form, Appendix B, tools/.

AI KHÔNG đóng góp vào: Chọn workflow W3; câu trả lời cho mọi câu hỏi mở (CH-...) và việc giữ, sửa, bỏ từng chỗ trong bản AI; mọi lần chạy chính thức sinh .jtl, HTML report và monitor.csv (tôi tự gõ lệnh trên máy mình); ảnh Task Manager, ảnh dxdiag, ảnh lỗi; quay video và thu âm lời thuyết minh; việc tải ảnh lên GitHub; điểm tự chấm. Chi tiết từng artifact: AI Audit Report (Appendix B của report.md).

### 5. Cách tôi rà soát / chỉnh sửa / xác minh đầu ra AI:

Mô tả phương pháp xác minh (chạy test, kiểm tra spec, hỏi TA, tra RFC, đối chiếu ISTQB syllabus, v.v.).

Mỗi bước, bản AI được commit riêng trước khi tôi sửa; mọi chỗ sửa ghi vào bảng "Thay đổi so với bản AI" (Loại: Sai, Thiếu, Thừa, Mơ hồ, Quyết định của SV; vì sao AI sai: Prompt, Giới hạn model, Đặc thù endpoint). Đối chiếu assertion với api_specification.md và SRS của EShop; kiểm tĩnh plan bằng check_jmx.py; chạy thử vài thread trước lần chính thức; tự chạy lần chính thức và đối chiếu summarize_jtl.py với statistics.json của HTML report; ở Task 2 tính lại từng con số của AI từ .jtl thô (92 dòng ở W3, 52 dòng ở demo) và đối chiếu đề xuất tối ưu với mã backend; duyệt nội dung issue, bình luận trước khi AI đăng và kiểm lại trên GitHub. Một phiên Claude riêng điều phối, kiểm từng bước của phiên làm bài (file đã đọc, commit, số liệu tính lại). Kết quả rà soát: Appendix B (VALID, INCOMPLETE, INVALID).

### 6. Trích dẫn (nếu môn yêu cầu):

Môn Kiểm chứng Phần mềm dùng phong cách IEEE. Ví dụ: Anthropic. (2026). AI Tool (e.g., ChatGPT, Claude, Gemini) [Large language model]. https://claude.ai

[1] Anthropic, "Claude Code (claude-opus-5-5)," [Large language model], 2026. [Online]. Available: https://claude.ai

## 3. Cam đoan Trung thực

Bằng việc ký tên dưới đây, tôi cam đoan thông tin khai báo ở trên là chính xác và đầy đủ. Tôi hiểu rằng việc không khai báo hoặc khai báo sai lệch về việc dùng AI sẽ bị coi là vi phạm liêm chính học thuật và có thể dẫn đến điểm 0 cho bài tập cùng việc bị chuyển lên hội đồng kỷ luật.

## Chữ ký

| Họ tên sinh viên (in hoa): | NGUYỄN THỊ ÁNH NGỌC |
|---|---|
| MSSV: | 23120061 |
| Lớp / Khoá: | Kiểm thử phần mềm - CQ2023/3 |
| Môn học: | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Giảng viên: | Lâm Quang Vũ <br> Hồ Tuấn Thanh <br> Trương Phước Lộc |
| Ngày: | 02/12/2026 |
| Chữ ký: | *(Ảnh chữ ký: Xem bản PDF)* |

## Tham khảo

Kharbach, M. (2026). AI Use Policy Templates for Higher Education. CC BY-NC-SA 4.0.

ISTQB Foundation Level Syllabus (latest version).

Hardman, P. (2025). A Post-AI Learning Taxonomy.

Fuster Rabella, M. (2025). OECD Education Working Paper No. 338.

Perkins, M., Roe, J., & Furze, L. (2025). AI Assessment Scale.

Anthropic (2025). Building reliable AI test agents — engineering blog.

DeepEval & Promptfoo documentation — testing frameworks for LLM systems.
