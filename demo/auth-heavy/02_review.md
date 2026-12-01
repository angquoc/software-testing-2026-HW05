# Demo nhóm auth-heavy của W3: Review dữ liệu và test plan

- Cập nhật: 2026-12-01 15:41 (UTC+7) (mục Dữ liệu)
- Người chốt: Nguyễn Thị Ánh Ngọc (23120061)
- Mỗi mục có bảng "Thay đổi so với bản AI" riêng.

## Dữ liệu

- Bản AI: `demo/auth-heavy/ai_raw/data.md` (2026-12-01 15:30, commit `b83b2d9`)
- Căn cứ: `demo/auth-heavy/01_workload.md` mục 1, 3, 5, 8, 11; `design/02_review.md` mục Dữ liệu (W3); SRS FR-01; `eshop-sut/backend/database.js:89-93`

### Quyết định đã chốt

Trước khi AI viết: 1A (email tạo sẵn trong CSV), 2B (20.000 dòng), 3A (script riêng `demo/auth-heavy/data/gen_data.py`, email `dau000001@example.test`), 4A (tên tiếng Việt có dấu).

| Mã | Chọn | Nội dung |
|---|---|---|
| CH-data-01 | a | Thêm `demo/auth-heavy/data/*.csv text eol=lf` vào `.gitattributes` (commit `4eb43ee`); `git check-attr eol` cho `users.csv` trả `lf` |

### Schema cuối

`demo/auth-heavy/data/users.csv` (một dòng cho một vòng):

| Cột | Ràng buộc | Dùng ở |
|---|---|---|
| `name` | Họ + đệm + tên tiếng Việt có dấu, bắt buộc (FR-01); không có dấu phẩy, ngoặc kép | Body `POST /api/register`; assertion `GET /api/users/me` (`$.name`) |
| `email` | `dau000001@example.test` tới `dau020000@example.test`, duy nhất, định dạng `user@domain` (FR-01); không trùng `admin@eshop.com`, `test@eshop.com` | Body `POST /api/register`, `POST /api/login`; assertion login (`$.user.email`) và `me` (`$.email`) |
| `password` | 12 ký tự, đạt FR-01, ký tự đặc biệt trong `@$!%*?&`, không chứa `${` | Body `POST /api/register`, `POST /api/login` |

Sinh bằng `python -I demo/auth-heavy/data/gen_data.py`; chạy lại ra cùng MD5 `5d1de266c024822142c9dc06694ed2f7`. 20.000 dòng (không kể tiêu đề), 1.066.595 byte, UTF-8 không BOM, xuống dòng LF.

Mẫu `demo/auth-heavy/data/users.csv` (4 dòng đầu và dòng cuối):

```csv
name,email,password
Huỳnh Anh Giang,dau000001@example.test,RH!8tV9w3KnM
Vũ Hữu Châu,dau000002@example.test,9Q%7X3tpwxmR
Hoàng Thu Dũng,dau000003@example.test,Yng$HNGze589
Lý Đức Uyên,dau020000@example.test,L$rncVL@D5us
```

### Số dòng và CSV Data Set

| File | Đường dẫn trong plan | `variableNames` | `ignoreFirstLine` | `quotedData` | `recycle` | `stopThread` | `shareMode` | Đặt ở |
|---|---|---|---|---|---|---|---|---|
| `users.csv` | `../data/users.csv` | Trống (đọc dòng tiêu đề) | `false` | `true` | `false` | `true` | `shareMode.all` | Cấp Test Plan |

`fileEncoding` UTF-8, `delimiter` `,`. Đường dẫn tương đối tính từ thư mục chứa file `.jmx` (`demo/auth-heavy/test-plans/`).

20.000 dòng đủ cho lần chạy chính thức: Dùng khoảng 3.820 dòng, cận trên khi chạy bình thường khoảng 4.360 (gấp khoảng 4,6 lần). Mỗi lần chạy restart backend và đọc lại từ dòng đầu, nên không cộng dồn. Backend chết giữa chừng thì thread đốt hàng nghìn dòng mỗi giây và số dòng nào cũng hết; lần chạy đó phải chạy lại.

### Dữ liệu cần có trước khi chạy

- Backend vừa restart (cả chạy thử lẫn chạy chính thức, theo CH-data-01 của W3): Bảng `users` chỉ có 2 tài khoản seed, không email nào trùng CSV.
- Không cần đăng ký trước tài khoản nào; không cần setUp Thread Group.
- `users.csv` đã có trong repo (commit `b83b2d9`), không cần chạy script trước khi chạy plan.

### Việc để bước sau

- `plan`: Dựng CSV Data Set theo bảng trên; HTTP Request Defaults `contentEncoding` UTF-8.
- `review`: Chạy thử non-GUI từ thư mục gốc; `jmeter.log` không có `FileNotFoundException`; mẫu đầu dùng email `dau000001`; assertion `name` qua với tên có dấu.

### Thay đổi so với bản AI

Sinh viên đọc bản AI và không sửa nội dung nào; CH-data-01 chọn phương án AI đề xuất. Script và CSV giữ nguyên như bản AI.

Thay đổi hình thức không ghi vào bảng: Gộp bảng cấu hình CSV Data Set của bản AI thành một dòng theo mẫu của W3; không chép lại script (đã có ở `ai_raw/data.md` và `demo/auth-heavy/data/gen_data.py`).

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
