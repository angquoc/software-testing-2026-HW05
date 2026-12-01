> Bản text-based của `[AI-02] - FIT@HCMUS - AI Audit Report_Vn.docx` (bản binary: .docx / .pdf cùng tên).

Khoa Công nghệ Thông tin (FIT) – Trường Đại học Khoa học Tự nhiên (HCMUS)

CS423 / CSC13003 – Kiểm chứng Phần mềm (AI-augmented · 2026)

CHÍNH SÁCH AI · BIỂU MẪU — 2026 v1.0

# AI Audit Report — Mẫu 5 mục cho mỗi Artifact

Phụ lục bắt buộc đính kèm cho mọi bài tập có dùng AI (HW#01–HW#06, Seminar).

Tài liệu được biên soạn lại từ Med Kharbach, PhD (2026) — Mẫu Chính sách Sử dụng AI cho Giáo dục Đại học. Giấy phép CC BY-NC-SA 4.0. Phiên bản này được FIT@HCMUS điều chỉnh cho môn CS423 / CSC15003 Kiểm chứng Phần mềm.

## 1. Thông tin Sinh viên

| Mục | Giá trị |
|---|---|
| Họ tên sinh viên (in hoa): | NGUYỄN THỊ ÁNH NGỌC |
| MSSV: | 23120061 |
| Lớp / Khoá: | Kiểm thử phần mềm - CQ2023/3 |
| Mã bài tập (ví dụ HW#00, HW#02): | HW05-AI |
| Ngày làm bài: | 28/11/2026 đến 02/12/2026 |
| Công cụ AI đã dùng: | Claude Code (Anthropic, claude-opus-5-5) |
| Công cụ AI đã dùng: | [x] Có  [ ] Không |

## 2. Hướng dẫn (đọc trước khi điền)

- Thêm 1 hàng cho mỗi artifact AI sinh (test case, script, checklist, OpenAPI spec, JMeter plan…).

- Dán nguyên văn prompt — KHÔNG paraphrase.

- Dán nguyên văn output AI (hoặc kèm screenshot có chú thích trong báo cáo).

- Gắn nhãn: VALID / INVALID / INCOMPLETE.

- Lý do phải dẫn chiếu slide, mục ISTQB, hoặc RFC kỹ thuật.

- Hiển thị bản sửa với phần thay đổi được tô sáng.

- Hàng mẫu in nghiêng — thay trước khi nộp.

## 3. Bảng Audit — 1 hàng / artifact

| (1) Prompt + Công cụ | (2) Output AI | (3) Verdict | (4) Lý do (ISTQB) | (5) Bản SV sửa |
|---|---|---|---|---|
| B01: Phân tích đề, file phân công nhóm, khung repo, WORKFLOW.md <br> Claude Code, phiên điều phối bcc9276a, C01 đến C08, 28/11 đến 29/11/2026 | Tóm tắt yêu cầu và file nộp; file phân công và mục 7 README repo nhóm; khung repo, .gitignore, tools/; WORKFLOW.md | VALID | Sinh viên duyệt từng phần trước khi commit; các quyết định D1 đến D3 thêm sau theo tiến độ, không phải sửa lỗi | Không sửa nội dung AI; thêm D1, D2, D3 vào WORKFLOW.md mục 9 |
| B02: Agent Skill performance-testing bản đầu <br> Phiên bcc9276a, C09 đến C14, 29/11/2026 (commit f1dcb5d) | SKILL.md, 11 file references/, 5 mẫu, 3 script | INCOMPLETE | Viết trước khi làm thật; 6 lần sửa sau khi dùng (mục 6) | Sinh viên duyệt thiết kế (8 bước, bỏ compare) và duyệt 6 lần sửa: 93d9d85, 7285ce3, 3c52f4d, 599f2d7, 36edfb8, 8b5b436 |
| B03: Workload model W3 <br> Phiên làm bài d7d13177, C18 đến C26, 30/11/2026 | design/ai_raw/workload.md | INCOMPLETE | Bảng thay đổi 10 dòng: 2 Sai (nền Spike lẫn duration với thời gian giữ; cỡ .jtl Soak tính ở 400 thread), còn lại Thiếu hoặc Mơ hồ (Content-Type, header token, kiểu số của price, Stop thread on EOF, thời lượng Stress) | Sinh viên chốt 9 câu hỏi mở và nêu các chỗ sửa (C24, C26); bản chốt design/01_workload.md |
| B04: Dữ liệu CSV và script sinh <br> Phiên d7d13177, C31 đến C33, 30/11/2026 | data/gen_data.py, users.csv 50.000 dòng, products.csv | INCOMPLETE | 1 dòng Thiếu ở bước data; 50.000 dòng không đủ cho Stress khi lỗi kết nối đốt dòng (lộ ở lần Stress đầu) | design/02_review.md mục Dữ liệu; users.csv 200.000 dòng, 50.000 dòng đầu giữ nguyên MD5 (62f1abd) |
| B05: Load: plan, review, tóm tắt run <br> Phiên d7d13177, C34 đến C61, 30/11/2026 | Plan Load, các lần chạy thử, design/03_results.md mục Load | INCOMPLETE | 13 JSON Assertion che mất lý do fail thật, đổi sang mỗi request một JSR223 Assertion; thêm kiểm name | Sinh viên duyệt (9c0ed1e); tự chạy lại lần chính thức để video và ảnh Task Manager đạt yêu cầu |
| B06: Stress: plan, review, tóm tắt run <br> Phiên d7d13177, C64 đến C85, 30/11 đến 01/12/2026 | Plan Stress, chạy thử heap, design/03_results.md mục Stress | INCOMPLETE | CSV dùng chung cấp Test Plan kèm stopThread làm lần chạy đầu hết dữ liệu ở giây 582; cả bản AI lẫn bước review bỏ sót | CSV đặt trong từng thread group, 200.000 dòng (a43681d, ec9b75e); lần hỏng giữ ở results/Stress_failed_run1/ |
| B07: Spike: plan, review, tóm tắt run <br> Phiên d7d13177, C86 đến C96, 01/12/2026 | Plan Spike, chạy thử, design/03_results.md mục Spike | VALID | Bảng thay đổi 0 dòng; số liệu khớp statistics.json | Không sửa |
| B08: Soak và ngưỡng endurance <br> Phiên d7d13177, C98, C102, 01/12/2026 | Checklist, lệnh chạy plan Load bằng -J, design/03_results.md mục Soak và Ngưỡng endurance | VALID | Số liệu khớp .jtl và monitor.csv khi phiên điều phối tính lại | Không sửa |
| B09: Bug report W3 <br> Phiên d7d13177, C109 đến C115; phiên bcc9276a, C117, C118, 01/12/2026 | bugs/bug_report.md, issue #120, bình luận #119, bình luận về TTL kết nối trên #120 | VALID | Chỉ đăng sau khi sinh viên duyệt; nội dung kiểm lại trên GitHub | Sinh viên duyệt nội dung, tải ảnh lên GitHub |
| B10: Hardware report <br> Phiên bcc9276a, C107 đến C110, 01/12/2026 | hardware/hardware_report.md từ ảnh dxdiag sinh viên chụp | VALID | Hostname LAPTOP-HH13KAN9 khớp các bài trước | Không sửa |
| B11: Task 2 analyze <br> Phiên e7329821, C100 đến C105, 01/12/2026 | analysis/ai_raw/analysis.md | INCOMPLETE | 92 dòng số liệu: 75 Đúng, 9 Đúng lệch cách tính, 2 Sai (S-71, S-80), 6 không kiểm được; đề xuất P-02 Hallucinated | analysis/04_analysis.md (22914ef), phân loại đề xuất (a283734) |
| B12: Task 2 verify và phân loại đề xuất <br> Phiên e7329821, C106 đến C116, 01/12/2026 | analysis/04_analysis.md, analysis/verify/*.py | VALID | Phiên điều phối tính lại độc lập; S-80 xác nhận bằng log và mã nguồn JMeter | Sinh viên chốt các câu hỏi CH-verify |
| B13: Task 3 Continuous Performance Testing <br> Phiên bcc9276a, C120 đến C123, 01/12/2026 | ci-proposal/ (đề xuất, decide.py, p95_gate.py, demo_gate.py, perf-ci.yml, flow chart) | INCOMPLETE | Trước khi giao, phiên điều phối tự sửa: perf-ci.yml gọi script chưa có, đổi thành bước ghi rõ "Chưa viết"; tầng 2 từ 1.200 về 960 thread cho khớp NT-01; thêm vế MAD vì Soak vẫn 4/10 báo động giả | Sinh viên duyệt thiết kế, chọn bản chạy được với runner self-hosted (915897e) |
| B14: Ghép giọng vào video Task 1 <br> Phiên 1ec66453, C124 đến C134, 01/12/2026 | _drafts/dub/dub.py, align_words.py, video ghép 34:38 | INCOMPLETE | Cách tách đoạn theo khoảng im không dùng được vì khoảng nghỉ chỉ 1 đến 2 giây; chuyển sang chép lời bằng faster-whisper rồi dò với kịch bản | Sinh viên tự thu âm, xem lại video ghép, tải lên YouTube |
| B15: Demo skill trên nhóm auth-heavy <br> Phiên 3a46db2a, C137 đến C160; phiên 0ec4cb3f, C163 đến C180, 01/12/2026 | demo/auth-heavy/ đủ 8 bước, issue #121 | INCOMPLETE | Bản analyze của demo: 52 mã, 45 Đúng, 6 Sai (S-03, S-22, S-26, S-29, S-37, S-40), 1 không kiểm được; dòng "Đã sửa trước khi giao" ở đầu file ghi thiếu, sửa trước khi commit | demo/auth-heavy/04_analysis.md (8de5ad6); sinh viên tự chạy curl tái hiện bug và chụp ảnh |
| B16: Phiên điều phối: Kiểm từng bước, commit message, sửa skill, xuất prompt log <br> Phiên bcc9276a, từ C15, 29/11 đến 01/12/2026 | Kiểm số liệu từ .jtl thô và monitor.csv, lệnh commit, sửa skill, tools/export_prompt_log.py | INCOMPLETE | Một số câu phiên điều phối viết phải sửa: Stress "tối đa 2.000 thread" thành 1.532 thread chạy cùng lúc, 22 lần GC thành 20, RPS từng bậc chia sai khoảng thời gian | Sửa trong ec9b75e và các commit review Stress |
| B17: Báo cáo, README, các form <br> Phiên bcc9276a, từ C183, 01/12 đến 02/12/2026 | report.md, README, 3 form [AI-02], [AI-03], [AI-05] | VALID | Số liệu lấy từ các file đã kiểm; sinh viên đọc và duyệt | Sinh viên duyệt điểm tự chấm và AI Critique |

## 4. Tổng kết Độ chính xác AI

Tổng hợp verdict từ Mục 3 và điền vào bảng dưới.

| Chỉ số | Số lượng | Tỉ lệ |
|---|---|---|
| Tổng artifact AI sinh đã audit | 17 | 100% |
| VALID (đúng, dùng nguyên) | 7 | 41,2% |
| INVALID (sai; loại bỏ) | 0 | 0,0% |
| INCOMPLETE (chấp nhận sau khi sửa) | 10 | 58,8% |

## 5. Kết luận — Khi nào nên / không nên dùng AI?

Viết 80–150 chữ mô tả pattern quan sát được. AI mạnh ở đâu? AI sai ở đâu? Khuyến nghị của bạn cho việc dùng AI trong loại công việc này?

Nên dùng AI cho phần việc khối lượng lớn mà kiểm được bằng máy: Sinh khung `.jmx` theo mẫu đã chạy được, sinh dữ liệu có script tái lập, tóm tắt `.jtl` bằng script, soạn báo cáo từ số liệu đã kiểm. Không nên để AI tự kết luận về hiệu năng khi chưa có bước tính lại từ log thô, và không nên tin giả định của AI về cấu hình công cụ hay hành vi hệ thống khi nó chưa đọc chính file plan và log. Các quyết định về tham số tải, ngưỡng và việc đăng issue phải do người làm bài chốt.

## 6. Mandatory Disclosure (dán nguyên văn)

"Tôi dùng AI (Claude Code, Anthropic, claude-opus-5-5) cho các việc sau: Phân tích đề và lập kế hoạch; viết Agent Skill `performance-testing` và sửa skill 6 lần theo những gì gặp khi làm thật; dẫn AI qua từng bước của skill để sinh bản gốc workload model, dữ liệu CSV, 3 test plan JMeter, chạy thử vài thread khi tôi nhờ, tóm tắt kết quả từ `.jtl` và `monitor.csv`; cho AI phân tích log ở Task 2 rồi tính lại từng con số của AI; soạn đề xuất Continuous Performance Testing và các script của Task 3; soạn và đăng issue, bình luận sau khi tôi duyệt; ghép giọng thu âm của tôi vào video Task 1; soạn báo cáo, README, các form và script hỗ trợ. Mọi bản gốc của AI giữ nguyên trong các thư mục `ai_raw/`, mọi chỗ sửa ghi trong bảng "Thay đổi so với bản AI". Tôi tự chọn workflow, trả lời mọi câu hỏi mở, tự chạy mọi lần chạy chính thức, tự chụp ảnh, quay video, thu âm lời thuyết minh và tự chấm điểm. Tôi chịu trách nhiệm về toàn bộ nội dung nộp."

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

- Kharbach, M. (2026). AI Use Policy Templates for Higher Education. CC BY-NC-SA 4.0.

- ISTQB Foundation Level Syllabus (latest version).

- Hardman, P. (2025). A Post-AI Learning Taxonomy.

- Fuster Rabella, M. (2025). OECD Education Working Paper No. 338.

- Perkins, M., Roe, J., & Furze, L. (2025). AI Assessment Scale.

- Anthropic (2025). Building reliable AI test agents — engineering blog.

- DeepEval & Promptfoo documentation — testing frameworks for LLM systems.
