# Bước `review`: Chạy thử và sửa plan

Đầu ra: Plan đã sửa, mục của kịch bản trong `<work>/02_review.md` (bảng "Thay đổi so với bản AI").

Sinh viên quyết định mọi sửa đổi và chịu trách nhiệm về plan cuối. AI chạy thử khi được nhờ, đọc kết quả, chỉ chỗ nghi ngờ, đề xuất sửa nhỏ nhất, soạn file.

## Trước khi sửa

- Bản AI của plan đã được commit chưa (`git log -1 -- <plan>`). Chưa thì dừng, đưa lệnh commit bản AI.

## Chạy thử

1. Hệ thống đang chạy ở `localhost`; dữ liệu và khóa tài khoản đã reset theo dự án.
2. Chạy nhỏ, ghi ra thư mục tạm ngoài `<results>`:

   ```
   jmeter -n -t <plans>/<tên>.jmx -Jthreads=2 -Jduration=30 -l <tmp>/try.jtl -j <tmp>/jmeter.log
   ```

   (Tên thuộc tính theo `__P` trong plan.)
3. Đọc kết quả: `summarize_jtl.py <tmp>/try.jtl --timeline 10`, phần "Lỗi theo label"; `jmeter.log` (lỗi đọc CSV, lỗi biến); vài response lỗi (gọi lại request đó bằng curl tới `localhost` nếu cần xem body).
4. Mỗi chỗ sai: Nêu hiện tượng (số liệu, dòng log), nguyên nhân, đề xuất sửa nhỏ nhất. Chờ sinh viên quyết rồi mới sửa.
5. Lặp tới khi chạy thử không còn lỗi do plan. Lỗi do hệ thống sai đặc tả thì **giữ** (đó là phát hiện, chuyển sang `bugs`), ghi rõ trong bảng.

## Rà theo danh sách lỗi hay gặp của AI

Đề bài nêu sẵn: Ramp-up hoặc think-time không thực tế; số thread sai; assertion yếu; quên xử lý khóa tài khoản. Rà thêm:

- Think-time đặt sai cấp (nghỉ trước mọi request).
- CSV: Thiếu dòng, dòng tiêu đề thành dữ liệu, đường dẫn sai, biến CSV lệch với token (đăng nhập một lần rồi lặp).
- Tương quan: Token hoặc id không lấy được mà request sau vẫn chạy với giá trị mặc định.
- Spike không thành spike (ramp-up dài, thread group chạy lần lượt).
- Listener trùng loại với plan khác; View Results Tree bật khi chạy tải.
- Tên label chứa giá trị biến.

## Bảng thay đổi

Mỗi thay đổi một dòng (`rules.md` mục 6). Cột "Vì sao AI sai / bỏ sót" đúng như đề yêu cầu: Do `Prompt` (prompt không nói), `Giới hạn model` (model không biết, suy luận sai) hay `Đặc thù endpoint` (hành vi riêng của hệ thống). Cột lý do ghi ai phát hiện và bằng chứng (số liệu chạy thử, dòng log, câu đặc tả).

Kiểm: `check_jmx.py check` (plan sau sửa), `changes`, `format`.

Commit: `[<Kịch bản>][review] <Verb> <nội dung sửa chính>`, ví dụ `[Load][review] Fix think time and add response assertions`.
