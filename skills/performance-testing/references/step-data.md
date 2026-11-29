# Bước `data`: File CSV

Đầu ra: `<work>/ai_raw/data.md` (bản AI, chứa nguyên văn CSV hoặc script sinh CSV), file thật trong `<data>/`, sau đó mục "Dữ liệu" trong `<work>/02_review.md`.

## Hỏi trước khi viết

1. **Tài khoản:** Dùng tài khoản đã có, hay plan tự đăng ký (mỗi thread, mỗi vòng)? Hệ thống reset dữ liệu khi khởi động thì tài khoản đăng ký trước có còn khi chạy không?
2. **Dữ liệu duy nhất:** Giá trị nào phải khác nhau giữa các lượt (email đăng ký, mã đơn)? Tạo sẵn trong CSV (tính đủ số dòng) hay tạo lúc chạy (`__time`, `__counter`, `__UUID`)?
3. **Số dòng:** Theo `01_workload.md`: Số thread x số vòng tối đa của kịch bản lớn nhất, hay `recycle`?
4. **Một file hay nhiều file:** Ví dụ `users.csv` (tài khoản), `products.csv` (id sản phẩm và số lượng), `orders.csv` (payload đơn hàng).

## Nội dung bản AI

1. **Schema từng file:** Tên file, cột, kiểu, ràng buộc lấy từ đặc tả (độ dài, định dạng email, id hợp lệ), cột nào dùng ở request nào.
2. **Số dòng và cách dùng:** Số dòng, `recycle`, `stopThread`, `shareMode`, tính toán vì sao đủ.
3. **File CSV** (dòng `File:` rồi khối code `csv`), hoặc **script sinh** (Python, chỉ thư viện chuẩn, chạy được bằng `python -I`) kèm lệnh chạy và vài dòng đầu của file sinh ra. File lớn hơn khoảng 200 dòng thì dùng script, không chép cả file vào Markdown.
4. **Dữ liệu cần có trước khi chạy:** Ví dụ sản phẩm id 1 đến 5 có sẵn sau seed, tài khoản phải đăng ký trước bằng setUp.
5. Giả định và câu hỏi `CH-data-nn`.

Quy tắc dữ liệu:

- Không dùng email, mật khẩu, token của người thật hay môi trường thật. Email thử dùng tên miền dành cho thử (`example.test`, `example.com`).
- UTF-8, có dòng tiêu đề (để CSV Data Set đọc tên biến), giá trị có dấu phẩy hoặc ngoặc kép thì bọc ngoặc kép và bật `quotedData`.
- Chuỗi tiếng Việt có dấu giữ đúng, kiểm hệ thống nhận được UTF-8 (`contentEncoding` UTF-8 ở HTTP Request Defaults).

## Kiểm trước khi giao

- Checklist `data` trong `lessons.md`.
- `check_jmx.py same ai_raw/data.md` (CSV trong file thật giống khối code), `format`.

## Bản review

Mục "Dữ liệu" trong `02_review.md`: Schema cuối, số dòng, cách giữ dữ liệu duy nhất, bảng "Thay đổi so với bản AI".

Commit: Bản AI `[<phạm vi>][data] Add CSV test data (AI draft)`; bản review riêng.
