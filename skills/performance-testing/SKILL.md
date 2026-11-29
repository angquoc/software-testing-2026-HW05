---
name: performance-testing
description: Kiểm thử hiệu năng backend API bằng Apache JMeter và phân tích log, đi từng bước workload (phạm vi, đặc điểm hệ thống ảnh hưởng tải như khóa tài khoản và reset dữ liệu, workflow end-to-end phủ nhóm endpoint auth-heavy, read-heavy, transactional, tham số Load / Stress / Spike / Soak, ngưỡng, listener), data (CSV), plan (sinh .jmx, mỗi lượt một kịch bản, tên {MSSV}_{Kịch bản}_{YYYYMMDD}), review (sinh viên chạy thử và sửa; bảng "Thay đổi so với bản AI" có lý do AI sai), run (sinh viên chạy chính thức, .jtl, HTML report, theo dõi CPU và RAM của backend, ngưỡng endurance), analyze (AI phân tích .jtl, đề xuất ngưỡng và tối ưu), verify (tính lại từng con số từ .jtl thô, chỗ AI đọc sai, đề xuất feasible hay hallucinated), bugs (GitHub Issues có ảnh). Lưu nguyên văn bản AI vào ai_raw/, dừng chờ sinh viên review. Dùng khi người dùng nói "performance test", "kiểm thử hiệu năng", "load test", "stress test", "spike test", "soak test", "endurance", "JMeter", "test plan .jmx", "phân tích .jtl", "p95", "ngưỡng chịu tải", "làm bước tiếp theo" cho thư mục perf test. Không dùng để chạy tải vào môi trường thật (staging, production) hay địa chỉ ngoài localhost; không tạo hay sửa file kết quả chạy.
---

# Kiểm thử hiệu năng với JMeter và phân tích log

Skill này dẫn AI đi qua việc kiểm thử hiệu năng một workflow API **từng bước một**, như một trợ lý có kỷ luật chứ không phải máy sinh test plan một phát. Sinh viên review và quyết định ở mọi bước và chịu trách nhiệm về test plan cuối cùng. Mọi output của AI được giữ nguyên văn để làm bằng chứng cho phần "AI sai / bỏ sót gì và vì sao", phần săn chỗ AI đọc sai số liệu, AI Critique và AI Audit Report.

Skill được viết trước khi làm bài (HW05, EShop) từ đề bài, slide Performance Testing và kinh nghiệm chung về JMeter. Các đoạn XML trong `references/jmeter-patterns.md` đã chạy được trên JMeter 5.6.3. Mục "Rút từ lần làm thật" trong `references/lessons.md` được bổ sung sau mỗi lần dùng. Đọc `references/lessons.md` trước khi giao bất kỳ bước nào.

## Phạm vi

| Bước | Nội dung | Ai làm |
|---|---|---|
| `workload` | Phạm vi và đặc điểm hệ thống ảnh hưởng tải; workflow từng request, mỗi bước thuộc nhóm endpoint nào; tham số từng kịch bản; ngưỡng; listener; khóa tài khoản và reset | AI đề xuất, sinh viên chốt |
| `data` | Schema và file CSV (tài khoản, id, payload), cách giữ dữ liệu duy nhất | AI, sinh viên review |
| `plan` | Sinh `.jmx`, **mỗi lượt một kịch bản** | AI |
| `review` | Chạy thử vài thread, sửa plan; bảng "Thay đổi so với bản AI" | **Sinh viên** quyết; AI chạy thử khi được nhờ, chỉ chỗ nghi ngờ, soạn file |
| `run` | Lần chạy chính thức: `.jtl`, HTML report, ảnh, số liệu CPU và RAM; kết quả so với ngưỡng; ngưỡng endurance | **Sinh viên** chạy; AI tóm tắt bằng script, sinh viên chốt |
| `analyze` | AI phân tích `.jtl`, đề xuất ngưỡng và cách tối ưu | AI |
| `verify` | Tính lại từng con số từ `.jtl` thô; chỗ AI đọc sai; đề xuất tối ưu feasible hay hallucinated | **Sinh viên** chốt; AI tính lại, đối chiếu, soạn file |
| `bugs` | Bình luận issue cũ hoặc tạo issue mới có ảnh; bug report | AI đề xuất và soạn; sinh viên chốt và cho phép đăng |

## Bước 0: Xác định ngữ cảnh (đầu mỗi phiên)

1. **Đọc quy trình của dự án.** Nếu dự án có `WORKFLOW.md`, đọc trước tiên. Quy tắc của dự án **ưu tiên hơn** mặc định của skill; chỗ nào dự án không nói thì dùng `references/rules.md`.
2. **Xác định**, hỏi người dùng nếu chưa rõ:
   - **Thư mục làm việc** `<work>` (một workflow hoặc một nhóm endpoint), thư mục plan, dữ liệu, kết quả (mặc định ở `references/rules.md` mục 4). Làm cho phạm vi khác lần trước (ví dụ để demo skill) thì dùng thư mục do sinh viên chỉ định; **không ghi đè** file của lần làm khác, thấy thư mục đã có file thì hỏi.
   - Hệ thống đang test: Địa chỉ (phải là `localhost`), cách bật, cách reset dữ liệu và khóa tài khoản.
   - Đặc tả (oracle cho assertion): Đặc tả API, SRS. Phạm vi được đọc mã nguồn (dự án quyết).
   - MSSV (cho tên plan), công cụ: JMeter (phiên bản), Java, đường dẫn `jmeter`.
   - Quyết định của dự án còn mở ảnh hưởng tới bước sắp làm. **Không tự chốt**; hỏi khi tới bước đó.
3. **Xác định bước hiện tại** từ các file:

   | Đã có | Bước tiếp theo |
   |---|---|
   | Chưa có `<work>/ai_raw/workload.md` | `workload` |
   | `ai_raw/workload.md`, chưa có `01_workload.md` | Chờ sinh viên chốt (`workload` pha review) |
   | `01_workload.md`, chưa có `ai_raw/data.md` | `data` |
   | `ai_raw/data.md`, CSV vẫn giống hệt bản AI (`check_jmx.py same`) và `02_review.md` chưa có mục dữ liệu | Chờ sinh viên review dữ liệu |
   | Còn kịch bản trong `01_workload.md` chưa có `ai_raw/plan_<kịch bản>.md` | `plan` (kịch bản tiếp theo, theo thứ tự trong `01_workload.md`) |
   | Có `ai_raw/plan_<kịch bản>.md` mà `02_review.md` chưa có mục của kịch bản đó | `review` |
   | Plan đã review, chưa có `<results>/<kịch bản>/` có `.jtl` và `html/` | `run` (chờ sinh viên chạy chính thức) |
   | Có kết quả chạy, `03_results.md` chưa có mục của kịch bản đó | `run` (tóm tắt) |
   | Đủ kết quả các kịch bản, chưa có `ai_raw/analysis.md` (ở thư mục phân tích) | `analyze` |
   | `ai_raw/analysis.md`, chưa có `04_analysis.md` | `verify` |
   | Có bug hoặc vấn đề hiệu năng chưa có issue | `bugs` |

   Plan của kịch bản sau sinh từ plan **đã review** của kịch bản trước, nên thứ tự thường là `plan` rồi `review` cho từng kịch bản; `run` của một kịch bản làm được ngay sau `review` của nó.
4. **Bắt đầu từ giữa chừng**: Rà các file đã có theo mục "Rà bước trước" ở `references/rules.md`, báo những gì thiếu. **Không tự viết lại**; chờ sinh viên quyết định.
5. **Nạp tài liệu:** Luôn đọc `references/rules.md` và `references/lessons.md`; đọc `references/step-<bước>.md` của bước sắp làm; bước `workload`, `data`, `plan`, `review` đọc thêm `references/jmeter-patterns.md`.

## Quy tắc cứng

Chi tiết ở `references/rules.md`. Tóm tắt:

- **Chỉ chạy tải vào `localhost`** (hoặc `127.0.0.1`). Địa chỉ khác, kể cả do người dùng đưa, thì dừng và hỏi lại; không bao giờ chạy vào staging hay production.
- **Kết quả chỉ đến từ lần chạy thật.** `.jtl`, HTML report, ảnh, `monitor.csv` của lần chạy chính thức do sinh viên chạy. AI không tạo, không sửa, không xóa file trong thư mục kết quả; chạy thử để ngoài thư mục đó.
- **Tên plan** `{MSSV}_{Load|Stress|Spike|Soak}_{YYYYMMDD}.jmx`, ngày lấy từ lệnh shell lúc tạo plan.
- **Oracle của assertion là đặc tả**, không phải hành vi hiện tại của hệ thống hay mã nguồn. Request fail vì hệ thống sai đặc tả là kết quả đúng; không nới assertion cho "xanh". Ngưỡng thời gian đo trong bước phân tích, không trộn vào error rate trừ khi sinh viên chốt (xem `jmeter-patterns.md`).
- **Dữ liệu ở CSV**, không viết thẳng trong plan; đường dẫn CSV tương đối; không có token hay mật khẩu thật của môi trường thật.
- **Mỗi lượt một bước** (bước `plan`: Mỗi lượt một kịch bản), xong thì dừng chờ sinh viên.
- **Không bao giờ sửa hay ghi đè file trong `ai_raw/`** sau khi đã giao. AI làm lại thì lưu file mới `_v2`, `_v3`, đầu file ghi lần sửa, thời gian, lý do.
- **Bản AI của plan không được chạy vào hệ thống rồi sửa trước khi giao.** Trước khi giao chỉ kiểm tĩnh (`check_jmx.py check`, đọc XML) và sửa lỗi tĩnh, ghi rõ ở đầu file `ai_raw/`. Chạy thử thuộc bước `review`, để lỗi của AI hiện ra trong bảng thay đổi.
- **Bản phân tích (`analyze`) là của AI:** Mỗi con số ghi rõ lấy từ file nào, cột nào, tính thế nào. Bước `verify` tính lại bằng `scripts/summarize_jtl.py` và không sửa bản AI.
- **Chỗ đặc tả hay dự án không nói:** Ghi thành câu hỏi mở `CH-<bước>-nn` có phương án đánh chữ cái (`references/rules.md` mục 3). AI không tự chọn.
- **Đăng ra ngoài** (tạo issue, bình luận) chỉ làm khi sinh viên đã duyệt nội dung và cho phép rõ ràng; mặc định đưa lệnh để sinh viên chạy.
- **Bản review** có bảng "Thay đổi so với bản AI" (mẫu `assets/templates/changes_table.md`), cột "Vì sao AI sai / bỏ sót" mở đầu bằng `Prompt`, `Giới hạn model` hoặc `Đặc thù endpoint`; ghi rõ ai phát hiện mỗi thay đổi, không đoán.
- **AI không tự commit.** Chỉ đưa commit message và lệnh.
- **Văn bản** tiếng Việt; tên request, tên biến, commit tiếng Anh; không dùng dấu `—`, `–` và `·`; chữ đầu sau dấu `:` viết hoa.

## Vòng lặp cho mỗi bước

**Pha A: Chuẩn bị**

1. Đọc bản review của **tất cả** các bước trước: Quyết định đã chốt, giả định, ghi chú "để bước sau".
2. Xem mục "Hỏi trước khi viết" trong `references/step-<bước>.md`. Quyết định nào ảnh hưởng tới cấu trúc cả bản thì **hỏi trước khi viết** bản AI, vì `ai_raw/` không sửa được sau khi giao.

**Pha B: Viết bản AI**

3. Viết file `ai_raw/` theo mẫu `assets/templates/ai_raw_header.md`. Plan và CSV nằm trong khối code, trước mỗi khối là dòng `File: \`<đường dẫn>\``. Chép đúng nguyên văn các khối đó ra file thật.
4. **Tự kiểm** trước khi giao: `check_jmx.py check` (plan), `check_jmx.py same` (file thật giống khối code), `check_jmx.py format` (file Markdown); sửa hết ERROR tĩnh; đi qua checklist của bước trong `references/lessons.md`.

**Pha C: Dừng**

5. Báo cho sinh viên: Tóm tắt ngắn, các câu hỏi cần quyết định, commit message cho bản AI. Dừng.

**Pha D: Viết bản review** (bước `workload`, `data`; bước `review`, `run`, `verify` có quy trình riêng)

6. Nhận quyết định của sinh viên; kiểm mâu thuẫn với các bước trước; đổi lớn cấu trúc thì trình bày phương án và chờ duyệt.
7. Viết bản review đầy đủ, kết thúc bằng bảng "Thay đổi so với bản AI". Chạy `check_jmx.py changes` và `format`, đưa commit message. Dừng.

## Tóm tắt các bước

| Bước | Việc chính | Đầu ra | Hướng dẫn |
|---|---|---|---|
| `workload` | Phạm vi, đặc điểm hệ thống, workflow, tỉ lệ, tham số, ngưỡng, listener, khóa tài khoản, ước lượng thời gian chạy và cỡ `.jtl` | `ai_raw/workload.md`, `01_workload.md` | `references/step-workload.md` |
| `data` | Schema CSV, số dòng cần, dữ liệu duy nhất, file CSV (hoặc script sinh) | `ai_raw/data.md`, `<data>/*.csv`, mục dữ liệu trong `02_review.md` | `references/step-data.md` |
| `plan` | Sinh plan một kịch bản; kiểm tĩnh | `ai_raw/plan_<kịch bản>.md`, `<plans>/<tên>.jmx` | `references/step-plan.md` |
| `review` | Chạy thử nhỏ, đọc `.jtl` thử và `jmeter.log`, sửa; bảng thay đổi | Plan đã sửa, mục của kịch bản trong `02_review.md` | `references/step-review.md` |
| `run` | Checklist trước khi chạy; sinh viên chạy; tóm tắt bằng `summarize_jtl.py`, `monitor_process.py --summary`; so với ngưỡng; ngưỡng endurance | `<results>/<kịch bản>/`, `03_results.md` | `references/step-run.md` |
| `analyze` | AI đọc `.jtl`, viết phân tích, ngưỡng đề xuất, đề xuất tối ưu, ghi nguồn từng số | `ai_raw/analysis.md` | `references/step-analyze.md` |
| `verify` | Tính lại từng số; bảng chỗ AI đọc sai; bảng đề xuất tối ưu | `04_analysis.md` | `references/step-verify.md` |
| `bugs` | Tìm issue cũ, bình luận hoặc tạo issue, chèn ảnh, bug report | `bugs/bug_report.md`, issue | `references/step-bugs.md` |

## Điểm dừng chờ sinh viên

- Trước khi viết bản AI của một bước, nếu có quyết định ảnh hưởng tới cấu trúc cả bản.
- `workload`: Sau bản AI; sau bản review.
- `data`: Sau bản AI; sau bản review.
- `plan`: Sau **mỗi kịch bản**.
- `review`: Sau mỗi lượt chạy thử và đề xuất sửa; trước mỗi sửa đổi làm đổi ý nghĩa plan (đổi workflow, assertion, tải).
- `run`: Trước lần chạy chính thức (checklist); sau bản tóm tắt nháp (chờ sinh viên chốt kết luận).
- `analyze`: Sau bản AI.
- `verify`: Sau bảng đối chiếu nháp; sau bản chốt.
- `bugs`: Sau bảng đề xuất; sau khi soạn nội dung; trước mỗi lệnh đăng ra ngoài.
- Bất cứ lúc nào thiếu thông tin mà chỉ người dùng cung cấp được.

## Tài nguyên

- `references/rules.md`: Nguồn được đọc, oracle, thư mục và tên file, `ai_raw/`, bản review, chạy thử và chạy chính thức, commit, định dạng, rà bước trước.
- `references/lessons.md`: Checklist tự kiểm theo bước; lỗi JMeter hay gặp; mục "Rút từ lần làm thật".
- `references/jmeter-patterns.md`: XML đã chạy được trên JMeter 5.6.3 cho từng phần tử; cách dựng Load, Stress, Spike, Soak không cần plugin; khóa tài khoản; lệnh chạy; listener.
- `references/step-*.md`: Hướng dẫn chi tiết từng bước, kèm "Hỏi trước khi viết".
- `assets/templates/`: `ai_raw_header.md`, `changes_table.md`, `results.md`, `analysis_review.md`, `bug_report.md`.
- `scripts/check_jmx.py`: Kiểm tra máy móc (không đánh giá thiết kế):

  ```bash
  python -I <skill>/scripts/check_jmx.py check <plans>/*.jmx [--no-name-check]   # nhiều plan: Báo listener trùng loại
  python -I <skill>/scripts/check_jmx.py same <work>/ai_raw/plan_load.md          # file thật còn giống bản AI không
  python -I <skill>/scripts/check_jmx.py changes <work>/01_workload.md <work>/02_review.md
  python -I <skill>/scripts/check_jmx.py format <file.md>...
  ```

- `scripts/summarize_jtl.py`: Tóm tắt `.jtl` theo label, theo thời gian, lỗi; percentile và RPS tính như HTML report của JMeter (đã đối chiếu khớp `statistics.json`). Nguồn giá trị đúng cho `run` và `verify`:

  ```bash
  python -I <skill>/scripts/summarize_jtl.py <results>/Load/<tên>.jtl --compare-stats <results>/Load/html/statistics.json
  python -I <skill>/scripts/summarize_jtl.py <file>.jtl --exclude-thread "^setUp" --timeline 30
  ```

- `scripts/monitor_process.py`: Ghi CPU, RAM của tiến trình backend theo thời gian (theo cổng hoặc PID) ra CSV; `--summary` tóm tắt, có xu hướng MB/phút cho soak. Chạy không có `-I`, vì `psutil` thường cài ở thư mục site-packages của user mà `-I` bỏ qua:

  ```bash
  python <skill>/scripts/monitor_process.py --port 3000 --interval 5 --out <results>/Load/monitor.csv
  python <skill>/scripts/monitor_process.py --summary <results>/Soak/monitor.csv
  ```
