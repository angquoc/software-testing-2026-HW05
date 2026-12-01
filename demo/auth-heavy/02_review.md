# Demo nhóm auth-heavy của W3: Review dữ liệu và test plan

- Cập nhật: 2026-12-01 15:41 (UTC+7) (mục Dữ liệu); 2026-12-01 15:51 (UTC+7) (mục DemoAuth)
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

## DemoAuth

- Bản AI: `demo/auth-heavy/ai_raw/plan_demoauth.md` (2026-12-01 15:44), commit `de7f9e7`
- Plan sau review: `demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx` (giữ nguyên bản AI)
- Cập nhật: 2026-12-01 15:51 (UTC+7)
- Chạy thử: AI chạy theo yêu cầu của SV, non-GUI từ thư mục gốc `HW05`, ghi vào `_try/demoauth/` (bị `.gitignore` chặn); backend `localhost:3000`

### Quyết định đã chốt

| Mã | Chọn | Nội dung |
|---|---|---|
| Plan sau chạy thử 1 | Giữ nguyên | Không có lỗi nào do plan; không sửa phần tử nào |
| Chạy thử lần 2 (không restart, kiểm `failureMessage`) | Không chạy | Ba JSR223 Assertion giống hệt plan Load W3 từng dòng; plan đó đã kiểm tình huống này ở lần 4 (`design/02_review.md` mục Load) |

### Các lần chạy thử

| Lần | Backend trước khi chạy | Tham số | Kết quả | Dùng để |
|---|---|---|---|---|
| 1 | SV restart; AI kiểm: PID 29852, `GET /api/products` trả 5 sản phẩm, DB chỉ có 2 tài khoản seed (đọc chế độ chỉ đọc) | `-Jthreads=2 -Jrampup=2 -Jduration=30`, 15:47:45 đến 15:48:14 | 34 request, 0 lỗi; 11 dòng TX, 0 lỗi; `jmeter.log` không có ERROR, WARN, Exception | Plan bản AI chạy được; kiểm CSV, tương quan, UTF-8, ước tính RPS |

Lệnh: `jmeter -n -t demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx -Jthreads=2 -Jrampup=2 -Jduration=30 -l _try/demoauth/try1.jtl -j _try/demoauth/try1.log`; tóm tắt bằng `python -I .claude/skills/performance-testing/scripts/summarize_jtl.py _try/demoauth/try1.jtl --timeline 10`.

| Label | Mẫu | Lỗi | Avg | p95 | Max |
|---|---|---|---|---|---|
| POST /api/register | 12 | 0 | 20.9 | 189.0 | 189 |
| POST /api/login | 11 | 0 | 3.7 | 12.0 | 12 |
| GET /api/users/me | 11 | 0 | 1.8 | 4.0 | 4 |
| TX DemoAuth journey | 11 | 0 | 27.8 | 205.0 | 205 |

Kiểm thêm ở lần 1:

- `jmeter.log` có `Stored: ../data/users.csv`, không có `FileNotFoundException`; mẫu đầu dùng `dau000001@example.test`.
- DB (đọc chế độ chỉ đọc sau khi chạy): 12 tài khoản `dau`, tên tiếng Việt khớp CSV cả 12; `login_attempts` = 0, `locked_until` trống ở cả 12, không tài khoản nào bị khóa.
- Think-time đúng chỗ: Từ register tới login cách 1 đến 2 giây; `me` chạy ngay sau login.
- RPS 1,18 với 2 thread (ước tính ở `01_workload.md` mục 5: 2 × 0,545 = 1,09); 12 vòng bắt đầu (ước tính 2 × 30 / 5,5 ≈ 10,9).
- Mẫu 189 ms là lần register đầu tiên ngay sau khi backend khởi động; từ giây 10, Max mỗi khoảng chỉ 6 đến 8 ms.

### Kiểm giả định của bản AI

| Giả định | Kết quả | Bằng chứng |
|---|---|---|
| GĐ-01: Aggregate Graph chỉ cần `saveConfig`, `filename`; mở được trong GUI và nạp được `.jtl` | Đúng | SV mở plan trong GUI, nạp `_try/demoauth/try1.jtl` vào Aggregate Graph: Có cột 95% Line, vẽ được biểu đồ; TOTAL 45 mẫu (34 request + 11 dòng TX) |
| GĐ-02: `../data/users.csv` tính từ thư mục plan dù gọi `jmeter` từ thư mục gốc | Đúng | Lần 1: `jmeter.log` `Stored: ../data/users.csv`, mẫu đầu dùng `dau000001` |
| GĐ-03: Ba JSR223 Assertion giữ nguyên văn plan nền | Đúng | `diff` với plan Load W3: Chỉ khác tên plan, comment, `products.csv`, tên thread group, ramp-up, `duration`, tên TX, các bước 4 đến 8, listener |

### Ghi chú cho bước `run` và phân tích

- Số dòng CSV dùng nhiều hơn số lần register: Lần 1 có 12 tài khoản nhưng email lên tới `dau000013`, thiếu `dau000012`. Thread 1-2 dừng lúc 15:48:12,580, ngay sau `GET /api/users/me` cuối, không chờ think-time 2 đến 5 giây. Giả thuyết (chưa có bằng chứng trực tiếp): JMeter đọc dòng CSV của vòng mới rồi mới dừng thread vì think-time vượt hết `duration`. Ở 100 thread bỏ phí khoảng 100 dòng, nhỏ so với 20.000 dòng; không phải lỗi của plan.
- Số dòng TX ít hơn số lần register (lần 1: 11 so với 12): Vòng bị cắt khi hết `duration` không sinh dòng TX, như Load W3.
- Dòng TOTAL của Aggregate Graph cộng cả dòng TX (lần 1: 45 mẫu, trong khi `summarize_jtl.py` và HTML report tính Tổng 34 mẫu), như Aggregate Report ở Load W3. Số trong báo cáo lấy từ HTML report hoặc `summarize_jtl.py`; ảnh listener ghi chú chỗ khác này.
- Trước mỗi lần chạy (thử hay chính thức) phải restart backend: Sau lần 1, DB đã có `dau000001` tới `dau000013`.

### Thay đổi so với bản AI

Sinh viên giữ nguyên plan bản AI; chạy thử không có lỗi do plan.

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
