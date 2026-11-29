# Quy tắc chung

Đây là mặc định của skill. Nếu dự án có tài liệu quy trình riêng (ví dụ `WORKFLOW.md`), tài liệu đó ưu tiên hơn.

## Mục lục

1. Nguồn được đọc và địa chỉ được chạy
2. Oracle, assertion và ngưỡng
3. Khi thiếu thông tin
4. Thư mục, tên file và mã
5. Bản AI trong `ai_raw/`
6. Bản review và bảng "Thay đổi so với bản AI"
7. Chạy thử và chạy chính thức
8. Commit
9. Định dạng văn bản
10. Rà bước trước

---

## 1. Nguồn được đọc và địa chỉ được chạy

| Được đọc | Không được đọc |
|---|---|
| Đề bài, tài liệu quy trình và README của dự án | Prompt log, ghi chú cá nhân, checklist của sinh viên (nếu dự án nêu tên) |
| Đặc tả của hệ thống (SRS, đặc tả API) | Log phiên AI (ví dụ file `.jsonl`) |
| Mã nguồn backend **khi dự án cho phép** (để biết đặc điểm ảnh hưởng tải, không để lấy kết quả mong đợi) | Bài của thành viên khác trong nhóm |
| Chính skill này; file trong `<work>`, `<plans>`, `<data>` | Mọi file dự án ghi là cấm |
| `review`, `run`, `verify`: `.jtl`, `jmeter.log`, `statistics.json`, `monitor.csv`, ảnh của lần chạy | |
| `analyze`: Chỉ các nguồn dự án cho ở bước này (mặc định: `.jtl` thô và `01_workload.md`; xem `step-analyze.md`) | `analyze`: `03_results.md`, kết quả của `summarize_jtl.py`, `statistics.json` (để bản phân tích là của AI) |
| `bugs`: README và template issue của repo nhóm; issue trên repo nhóm (đọc bằng `gh`) | |

Liệt kê thư mục để biết tên file không phải là đọc nội dung, nhưng không mở file bị cấm dù tên có vẻ hữu ích.

**Địa chỉ được chạy tải:** Chỉ `localhost`, `127.0.0.1`. Plan có địa chỉ khác (kể cả qua biến, thuộc tính `-J`) thì không chạy, báo sinh viên. Không bao giờ dùng tài khoản, khóa hay địa chỉ của môi trường thật.

## 2. Oracle, assertion và ngưỡng

- **Assertion chức năng** (mã trạng thái, trường trong JSON, thông báo) lấy từ đặc tả API hoặc SRS. Mỗi assertion truy được về câu đặc tả. Mã nguồn chỉ cho biết hệ thống **đang** làm gì, không phải **phải** làm gì.
- Request fail vì hệ thống sai đặc tả là kết quả đúng. **Không** nới assertion, không bỏ request khỏi workflow để error rate đẹp. Nếu sinh viên quyết định chấp nhận một lệch đặc tả đã có issue (để đo được phần còn lại), ghi trong plan (comment của assertion) và trong `02_review.md`, kèm số issue.
- **Ngưỡng hiệu năng** (p95, error %, RPS): Lấy từ yêu cầu phi chức năng nếu đặc tả có; không có thì AI đề xuất kèm căn cứ (slide, thông lệ, kết quả chạy thử) và ghi câu hỏi mở để sinh viên chốt. Ngưỡng ghi ở `01_workload.md`, so sánh ở `03_results.md`.
- Ngưỡng thời gian trong plan (Duration Assertion) làm request chậm thành lỗi, trộn lỗi chức năng với vượt ngưỡng. Mặc định **không** dùng; muốn dùng thì là quyết định của sinh viên, và khi phân tích phải tách hai loại lỗi.

## 3. Khi thiếu thông tin

- Đặc tả hoặc dự án không nói: Ghi thành câu hỏi mở `CH-<bước>-nn` có phương án đánh chữ cái, kèm đề xuất của AI và lý do. Không tự chọn.
- Không biết cấu hình máy: Đọc bằng lệnh chỉ đọc (ví dụ `systeminfo`, `Get-CimInstance Win32_Processor`) nếu được phép, hoặc hỏi sinh viên.
- Không biết hệ thống phản ứng thế nào với một request: Hỏi sinh viên có được gọi thử một request đơn lẻ (curl) tới `localhost` không; **không** chạy plan của AI trước khi giao.
- Không bù chỗ thiếu bằng cách đọc file bị cấm, hay đoán rồi viết như thể đã biết.

Mã câu hỏi: `CH-<bước>-nn`, mỗi bước đánh số lại từ `01`; bước `plan` và `review` thêm kịch bản: `CH-plan-load-01`, `CH-review-spike-02`. Giả định của AI: `GĐ-nn`. Nhắc lại câu hỏi của bước khác thì ghi đủ mã.

## 4. Thư mục, tên file và mã

Mặc định (dự án đổi được trong `WORKFLOW.md`):

```
<work>/                      Một workflow hoặc một nhóm endpoint
├── 01_workload.md           workload: Bản chốt + bảng thay đổi
├── 02_review.md             data (mục dữ liệu) và review (mỗi kịch bản một mục): Bảng thay đổi
├── 03_results.md            run: Kết quả chính thức từng kịch bản, so với ngưỡng, ngưỡng endurance
├── 04_analysis.md           verify (có thể đặt ở thư mục phân tích riêng)
└── ai_raw/
    ├── workload.md
    ├── data.md
    ├── plan_load.md, plan_stress.md, plan_spike.md, plan_soak.md
    └── analysis.md
<plans>/{MSSV}_{Load|Stress|Spike|Soak}_{YYYYMMDD}.jmx
<data>/*.csv                 (và script sinh dữ liệu nếu có)
<results>/<Load|Stress|Spike|Soak>/
├── <tên plan>.jtl           .jtl thô của lần chạy chính thức, nộp nguyên
├── html/                    HTML report (jmeter -e -o)
├── monitor.csv              CPU, RAM của backend (monitor_process.py)
└── *.png                    Ảnh JMeter cùng resource monitor
```

- Ngày trong tên plan là ngày **tạo** plan (lệnh shell), giữ nguyên khi sửa plan ở ngày sau.
- Tên request trong plan: `<METHOD> <đường dẫn mẫu>`, ví dụ `POST /api/login`, `GET /api/products/:id` (không đưa id cụ thể vào tên, để `.jtl` gom đúng theo label).
- CSV dùng đường dẫn tương đối tính từ thư mục của plan (JMeter tự tính như vậy), ví dụ `../data/users.csv`.

## 5. Bản AI trong `ai_raw/`

- Đầu file theo `assets/templates/ai_raw_header.md`: Bước, thời gian tạo, công cụ và model, căn cứ (file đã đọc), đã sửa gì trước khi giao.
- Plan, CSV, script sinh dữ liệu nằm trong khối code; ngay trước mỗi khối là dòng `File: \`<đường dẫn trong dự án>\``. Ở commit bản AI, file thật phải **giống hệt** khối code (`check_jmx.py same`).
- Kiểm tĩnh trước khi giao được phép (`check_jmx.py check`, đọc XML); lỗi tĩnh đã sửa ghi ở đầu file ("Đã sửa trước khi giao: ..."). **Không** chạy plan vào hệ thống rồi sửa trước khi giao.
- Không chép prompt vào file (prompt đã có trong prompt log).
- Sau khi giao, không sửa, không ghi đè. Lỡ sửa thì khôi phục bằng `git checkout -- <file>`.
- Bản viết lại `_v2`, `_v3`: Ghi lần sửa, thời gian, lý do, bản trước. File thật lúc đó được thay bằng bản viết lại (commit riêng, đuôi `(AI revision n)`).

## 6. Bản review và bảng "Thay đổi so với bản AI"

- Bản review là bản đầy đủ của bước, không chỉ phần sửa.
- Bảng theo `assets/templates/changes_table.md`, cột: `Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ`.
  - Loại: `Sai`, `Thiếu`, `Thừa`, `Mơ hồ`, `Quyết định của SV`.
  - Nhóm lỗi: `Workload`, `Ramp-up / think-time`, `Thread / thời lượng`, `Ngưỡng`, `Assertion yếu / thiếu`, `Khóa tài khoản`, `Dữ liệu / CSV`, `Tương quan (token, id)`, `Listener / báo cáo`, `Cấu hình JMeter`, `Phân tích số liệu`, `Khác`.
  - Vì sao AI sai / bỏ sót: Mở đầu bằng `Prompt` (prompt thiếu thông tin), `Giới hạn model` (model không biết, suy luận sai) hoặc `Đặc thù endpoint` (hành vi riêng của hệ thống mà không đọc thì không biết), kèm giải thích ngắn. Bỏ trống chỉ khi Loại là `Quyết định của SV`.
- Cột lý do ghi **ai phát hiện** (sinh viên tự thấy khi đọc, sinh viên thấy khi chạy thử, AI chỉ ra khi sinh viên hỏi) và căn cứ, theo thông tin sinh viên cung cấp; không rõ thì hỏi.
- Ghi đủ mọi thay đổi về nội dung; không ghi thay đổi thuần hình thức (đổi tên, thụt lề XML).
- Sửa bản review sau đó: Ghi thời gian cập nhật ở đầu file và thêm dòng vào bảng.
- Kiểm bằng `check_jmx.py changes`.

## 7. Chạy thử và chạy chính thức

| | Chạy thử (gỡ lỗi) | Chạy chính thức |
|---|---|---|
| Ai chạy | Sinh viên, hoặc AI khi sinh viên nhờ | **Sinh viên** |
| Tải | Vài thread, 1 đến 2 vòng (ghi đè bằng `-J` nếu plan dùng `__P`) | Đúng tham số đã chốt |
| Nơi ghi | Thư mục tạm ngoài `<results>` (bị `.gitignore` chặn hoặc ngoài repo) | `<results>/<kịch bản>/` |
| Dùng cho | `review` | Nộp bài, `03_results.md`, `analyze`, `bugs` |

- Trước mỗi lần chạy chính thức: Checklist ở `step-run.md` (reset dữ liệu và khóa, tắt ứng dụng nặng, resource monitor mở sẵn, ghi giờ).
- AI không sửa, không xóa, không tạo file trong `<results>`. Lần chạy hỏng (backend chết giữa chừng, quên reset) thì sinh viên quyết định chạy lại; lần hỏng không xóa mà đổi tên thư mục và ghi lý do, nếu dự án yêu cầu giữ.

## 8. Commit

- Theo quy ước của dự án. Mặc định: `[<phạm vi>][<bước>] <Verb> <nội dung>`, tiếng Anh, động từ mệnh lệnh, không dấu chấm cuối.
- Tách commit để lịch sử cho thấy phần AI viết và phần sinh viên sửa: Bản AI một commit (đuôi `(AI draft)`), bản review / sửa một commit riêng; bước `plan` mỗi kịch bản một commit; mỗi lần chạy chính thức một commit.
- Trước khi sửa bất kỳ file nào của bản AI (file vừa chép từ `ai_raw/`): Kiểm bản AI đã commit chưa (`git status --short <file>`, `git log -1 -- <file>`). Chưa commit thì **dừng**, đưa lệnh commit bản AI, chờ sinh viên commit xong rồi mới sửa.
- AI không tự commit; đưa message và lệnh `git add` / `git commit` cho sinh viên.

## 9. Định dạng văn bản

- Tiếng Việt; tên request, tên biến, commit bằng tiếng Anh.
- Không dùng dấu `—`, `–` và dấu `·`.
- Chữ cái đầu tiên sau dấu ":" viết hoa (trừ code, tên label, đường dẫn, giờ).
- Số thập phân trong văn bản tiếng Việt dùng dấu phẩy (`2,5 giây`); trong bảng sinh từ script giữ dấu chấm như script in ra.

## 10. Rà bước trước

Khi bắt đầu từ giữa chừng hoặc trước bước `run`, kiểm:

- `01_workload.md` có đủ: Workflow từng request và nhóm endpoint, tham số từng kịch bản, ngưỡng, listener mỗi plan, cách xử lý khóa tài khoản và reset.
- Mỗi kịch bản trong `01_workload.md` có plan đúng tên; `check_jmx.py check` không ERROR; listener không lặp giữa các plan.
- Plan dùng CSV (không viết thẳng dữ liệu), CSV có đủ số dòng theo `01_workload.md`.
- `02_review.md` có mục dữ liệu và mục của từng kịch bản, bảng thay đổi đúng cột (`check_jmx.py changes`).
- Báo những gì thiếu, không tự viết lại.
