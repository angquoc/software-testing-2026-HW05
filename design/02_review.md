# W3 Khách mới đăng ký rồi mua: Review dữ liệu và test plan

- Cập nhật: 2026-11-30 (mục Dữ liệu)
- Người chốt: Nguyễn Thị Ánh Ngọc (23120061)
- Mỗi mục có bảng "Thay đổi so với bản AI" riêng.

## Dữ liệu

- Bản AI: `design/ai_raw/data.md` (2026-11-30 13:29)
- Căn cứ: `design/01_workload.md` mục 1, 5, 8, 11; SRS FR-01, FR-06; `eshop-sut/backend/database.js:98-102`

### Quyết định đã chốt

Trước khi AI viết: 1a (hai file), 2a (`users.csv` 50.000 dòng, script có seed cố định), 3b (phân bố sản phẩm lệch 35, 25, 15, 15, 10%), 4a (tiếng Việt có dấu, địa chỉ có dấu phẩy).

| Mã | Chọn | Nội dung |
|---|---|---|
| CH-data-01 | a | Restart backend trước mỗi lần chạy thử, như lần chạy chính thức. Plan không ghép tiền tố vào email |
| CH-data-02 | a | Thêm `.gitattributes` với `data/*.csv text eol=lf` (commit `[setup]` riêng) |
| CH-data-03 | a | Mỗi dòng `products.csv` có `view_id` khác `buy_id` |

### Schema cuối

`data/users.csv` (một dòng cho một vòng):

| Cột | Ràng buộc | Dùng ở |
|---|---|---|
| `name` | Họ + đệm + tên tiếng Việt có dấu, bắt buộc (FR-01) | `POST /api/register` |
| `email` | `w3u000001@example.test` tới `w3u050000@example.test`, duy nhất | `POST /api/register`, `POST /api/login`; assertion bước 2, 3 |
| `password` | 12 ký tự, đạt FR-01, ký tự đặc biệt trong `@$!%*?&`, không chứa `${` | `POST /api/register`, `POST /api/login` |
| `shipping_address` | Có dấu phẩy, bọc ngoặc kép | `POST /api/checkout` |

`data/products.csv` (một dòng cho một vòng, dùng lại khi hết file):

| Cột | Ràng buộc | Dùng ở |
|---|---|---|
| `view_id` | 1 đến 5 (seed), phân bố 35, 25, 15, 15, 10 | `GET /api/products/:id` (xem) |
| `buy_id` | 1 đến 5, khác `view_id`, cùng phân bố; id chẵn 40 trên 100 dòng | `GET /api/products/:id` (mua), `POST /api/cart` |
| `quantity` | 1 đến 3 (30, 29, 41 dòng) | `POST /api/cart`, tính `total_amount` |

Sinh bằng `python -I data/gen_data.py`; chạy lại ra cùng MD5 (`users.csv` `ca2ce007157cf4a666c2d2bbf8db63be`, `products.csv` `be19adb235018160ffa1fda57e62c9ba`). UTF-8 không BOM, xuống dòng LF.

Mẫu `data/users.csv` (3 dòng đầu):

```csv
name,email,password,shipping_address
Huỳnh Anh Giang,w3u000001@example.test,4RKkBzw3*9Hx,"200 Lý Thường Kiệt, Phường 2, Quận 5, TP.HCM"
Đỗ Hữu Sơn,w3u000002@example.test,iZo9kpQ!fN3N,"142 Điện Biên Phủ, Phường 6, Quận Ba Đình, Hà Nội"
Dương Hữu Hiếu,w3u000003@example.test,TFP@s6!X83tY,"193 Hai Bà Trưng, Phường 9, Quận 5, TP.HCM"
```

Mẫu `data/products.csv` (10 dòng đầu):

```csv
view_id,buy_id,quantity
1,4,3
4,2,2
2,1,3
3,1,3
5,1,2
2,1,2
3,1,2
2,1,3
1,2,1
4,1,1
```

### Số dòng và CSV Data Set

| File | Đường dẫn trong plan | `variableNames` | `quotedData` | `recycle` | `stopThread` | `shareMode` | Đặt ở |
|---|---|---|---|---|---|---|---|
| `users.csv` | `../data/users.csv` | Trống (đọc dòng tiêu đề) | `true` | `false` | `true` | `shareMode.all` | Cấp Test Plan |
| `products.csv` | `../data/products.csv` | Trống | `true` | `true` | `false` | `shareMode.all` | Cấp Test Plan |

Cả hai `fileEncoding` UTF-8. Đường dẫn tương đối tính từ thư mục chứa file `.jmx` (`test-plans/`), không phải thư mục đang đứng khi gọi `jmeter`.

50.000 dòng đủ cho mọi kịch bản: Load khoảng 2.000 vòng, Stress khoảng 20.000, Spike khoảng 3.000, Soak ở 800 thread khoảng 42.000 (còn dư khoảng 19%). Mỗi lần chạy restart backend và đọc lại từ dòng đầu, nên không cộng dồn.

### Dữ liệu cần có trước khi chạy

- Backend vừa restart (cả chạy thử lẫn chạy chính thức): 5 sản phẩm id 1 đến 5, bảng `users` chỉ có 2 tài khoản seed.
- Không cần đăng ký trước tài khoản nào; không cần setUp Thread Group.

### Việc để bước sau

- `plan`: Dựng CSV Data Set theo bảng trên; HTTP Request Defaults `contentEncoding` UTF-8.
- `review`: Chạy thử non-GUI từ thư mục gốc dự án (`jmeter -n -t test-plans/<tên>.jmx ...`), kiểm `jmeter.log` không có `FileNotFoundException` và mẫu đầu tiên trong `.jtl` thử dùng email `w3u000001`. Kiểm `name` tiếng Việt và `shipping_address` có dấu phẩy lưu đúng (body của `GET /api/users/me`, `GET /api/orders/:id`). Kiểm cột `allThreads` không tụt do hết dòng.

### Thay đổi so với bản AI

Thay đổi hình thức không ghi vào bảng: Bản chốt chỉ chép 10 dòng đầu của `products.csv` làm mẫu (bản AI chép cả 100 dòng); file thật không đổi.

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
| Việc để bước sau, `review` | Thêm mục kiểm: Chạy non-GUI từ thư mục gốc, `jmeter.log` không có `FileNotFoundException`, mẫu đầu dùng email `w3u000001` | Thiếu | Dữ liệu / CSV | Giới hạn model: AI ghi quy tắc đường dẫn tính từ thư mục plan nhưng không đưa thành mục kiểm lúc chạy thử; `check_jmx.py check` chỉ kiểm tĩnh file có tồn tại | SV phát hiện khi đọc bản AI |
