# Bước `plan`: Sinh test plan, mỗi lượt một kịch bản

Đầu ra: `<work>/ai_raw/plan_<kịch bản>.md` (bản AI, chứa nguyên văn `.jmx`), file thật `<plans>/{MSSV}_{Kịch bản}_{YYYYMMDD}.jmx`.

## Thứ tự

1. Kịch bản đầu tiên (thường là Load) sinh từ `01_workload.md` và dữ liệu đã review.
2. Kịch bản sau sinh từ plan **đã review** của kịch bản trước (giữ workflow, CSV, assertion đã sửa), chỉ đổi phần riêng của kịch bản: Thread group, hình dạng tải, listener, ngưỡng nếu có trong plan. Ghi rõ ở đầu file `ai_raw` plan nào làm nền.
3. Đề yêu cầu cả ba plan cùng một workflow: Không thêm, bớt request giữa các kịch bản.

## Hỏi trước khi viết

- Quyết định trong `01_workload.md` còn mở mà ảnh hưởng tới plan (đăng nhập mỗi vòng hay một lần, có Transaction Controller không, dùng `__P` cho tham số không).
- Kịch bản sau: Có sửa nào ở plan trước mà sinh viên muốn **không** mang sang không.

## Nội dung bản AI

1. **Tóm tắt plan:** Cây phần tử (thread group, controller, request, assertion, extractor, timer, listener) dạng danh sách lồng, khớp với XML.
2. **Ánh xạ với `01_workload.md`:** Mỗi bước workflow, tham số, ngưỡng, listener nằm ở phần tử nào.
3. **Lệnh chạy thử** (vài thread, ghi ra thư mục tạm) và **lệnh chạy chính thức** (`jmeter-patterns.md` mục 11).
4. **Plan** (dòng `File:` rồi khối code `xml`), nguyên văn.
5. Giả định và câu hỏi `CH-plan-<kịch bản>-nn`.

Quy tắc viết plan:

- Tên file theo quy ước, ngày lấy bằng lệnh shell (`date +%Y%m%d` hoặc `Get-Date -Format yyyyMMdd`). `testname` của TestPlan trùng tên file (không đuôi).
- Địa chỉ qua biến `${__P(host,localhost)}`, `${__P(port,...)}`; tham số tải qua `__P` có mặc định là giá trị chính thức.
- Mỗi request có ít nhất một assertion theo đặc tả (`rules.md` mục 2); request ghi dữ liệu kiểm cả dữ liệu trả về, không chỉ mã trạng thái.
- Token, id lấy bằng extractor; extractor có giá trị mặc định dễ nhận ra (`TOKEN_NOT_FOUND`) để request sau fail rõ ràng.
- Think-time đặt đúng chỗ (`jmeter-patterns.md` mục 7).
- Timeout kết nối và phản hồi ở HTTP Request Defaults.
- Không plugin ngoài JMeter chuẩn, trừ khi sinh viên đồng ý và máy đã cài.
- Đúng một loại listener theo `01_workload.md`.
- `serialize_threadgroups` = `false` khi có nhiều thread group chạy song song.

## Kiểm trước khi giao

- `check_jmx.py check <plans>/<tên>.jmx`, và `check` cùng các plan đã có để bắt listener trùng loại. Sửa hết ERROR; WARN nào để lại thì giải thích ở đầu file `ai_raw`.
- `check_jmx.py same ai_raw/plan_<kịch bản>.md`.
- Checklist `plan` trong `lessons.md`.
- **Không** chạy plan vào hệ thống trước khi giao.

Commit: `[<Kịch bản>][plan] Add AI-generated <kịch bản> test plan (AI draft)` (theo quy ước dự án).
