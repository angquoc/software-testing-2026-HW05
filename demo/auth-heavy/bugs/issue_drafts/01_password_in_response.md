### MSSV người báo

23120061

### Feature (mã FR)

FR-02: Đăng nhập (`POST /api/login`). Cùng lỗi ở FR-04: Xem hồ sơ (`GET /api/users/me`). Trái yêu cầu bảo mật SEC-01.

### Nền tảng

API (backend)

### Test case phát hiện lỗi

HW05, demo skill nhóm auth-heavy của workflow W3: Plan `23120061_DemoAuth_20261201.jmx` kiểu Load, 100 thread, ramp-up 60 giây, `duration` 240 giây; mỗi vòng `POST /api/register`, `POST /api/login`, `GET /api/users/me` ([test-plans](https://github.com/angquoc/software-testing-2026-HW05/tree/main/demo/auth-heavy/test-plans), [results](https://github.com/angquoc/software-testing-2026-HW05/tree/main/demo/auth-heavy/results/DemoAuth)). Lần chạy có 3.842 lần login và 3.841 lần gọi `me`, đều 200.

`.jtl` không lưu body response, nên lỗi được phát hiện khi đọc mã lúc phân tích kết quả, rồi tái hiện bằng request đơn lẻ (các bước bên dưới). Lỗi không phụ thuộc tải.

### Mức độ (Severity)

High

### Điều kiện tiên quyết

- Backend EShop commit `85af3ba`, vừa bật lại (`cd backend && node server.js`: DB seed lại, chỉ có 2 tài khoản seed).
- Chạy lệnh trong Windows PowerShell, từ một thư mục trống.

### Các bước tái hiện

```powershell
Set-Content -Encoding ascii reg.json '{"name":"Bug Demo","email":"bugdemo01@example.test","password":"Bug@Demo2026"}'
Set-Content -Encoding ascii login.json '{"email":"bugdemo01@example.test","password":"Bug@Demo2026"}'

# 1. Đăng ký
curl.exe -sS -i http://localhost:3000/api/register -H "Content-Type: application/json" --data-binary "@reg.json"
# 2. Đăng nhập
curl.exe -sS -i http://localhost:3000/api/login -H "Content-Type: application/json" --data-binary "@login.json"
# 3. Lấy token rồi xem hồ sơ
$token = (curl.exe -sS http://localhost:3000/api/login -H "Content-Type: application/json" --data-binary "@login.json" | ConvertFrom-Json).token
curl.exe -sS -i http://localhost:3000/api/users/me -H "Authorization: Bearer $token"
```

### Dữ liệu test

Tài khoản thử tạo ở bước 1: Họ tên `Bug Demo`, email `bugdemo01@example.test`, mật khẩu `Bug@Demo2026` (đạt FR-01). Lần chạy Load dùng `demo/auth-heavy/data/users.csv` (20.000 tài khoản tự tạo, email `dau...@example.test`) ([data](https://github.com/angquoc/software-testing-2026-HW05/tree/main/demo/auth-heavy/data)).

### Kết quả mong đợi (theo đặc tả)

Response không chứa mật khẩu dưới bất kỳ dạng nào.

- SRS mục 9, SEC-01: "Mật khẩu **không** được lưu dưới dạng plaintext."
- SRS FR-19: Admin xem danh sách người dùng "(không lộ mật khẩu)". Người dùng thường xem thông tin của chính mình cũng không cần nhận lại mật khẩu.
- Đặc tả API mục 1.2: Login trả về "chuỗi JWT `token` và thông tin `user`"; mục 2.1 (`GET /api/users/me`) không mô tả các trường trả về. Đặc tả API không nói rõ trường nào được trả, nên kết quả mong đợi dựa vào SEC-01 và FR-19.

### Kết quả thực tế

Cả hai endpoint trả 200 kèm trường `password` đúng bằng chuỗi đã gửi lúc đăng ký. Vậy mật khẩu được lưu dạng rõ (trái SEC-01) và bị gửi lại qua mạng ở mỗi lần đăng nhập, mỗi lần xem hồ sơ.

Chạy ngày 01/12/2026 lúc 16:50 (UTC+7):

1. `POST /api/register`: `HTTP/1.1 200 OK`, `{"message":"User registered successfully","id":3}`
2. `POST /api/login`: `HTTP/1.1 200 OK`, `Content-Length: 376`

   ```json
   {"message":"Login successful","token":"eyJhbGciOi...(rút gọn)","user":{"id":3,"name":"Bug Demo","email":"bugdemo01@example.test","password":"Bug@Demo2026","role":"user","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":null,"phone":null}}
   ```

3. `GET /api/users/me`: `HTTP/1.1 200 OK`, `Content-Length: 194`

   ```json
   {"id":3,"name":"Bug Demo","email":"bugdemo01@example.test","password":"Bug@Demo2026","role":"user","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":null,"phone":null}
   ```

Response cũng trả các cột nội bộ `login_attempts`, `locked_until`, `reset_token`.

Nguyên nhân theo mã (commit `85af3ba`):
- `server.js:35`: `SELECT * FROM users WHERE email = ?` rồi `server.js:52` trả nguyên object `user`.
- `server.js:113-114`: `SELECT * FROM users WHERE id = ?` rồi `res.json(user)`.
- `server.js:46` so mật khẩu bằng `user.password === password`, tức mật khẩu không được băm.

### Ảnh chụp

Ba lệnh `curl.exe` và response trong PowerShell (`demo/auth-heavy/bugs/screenshots/password_in_response.png`):

<img width="914" height="542" alt="password_in_response" src="https://github.com/user-attachments/assets/45847d01-41dc-4ec1-95de-f47e2bbefcf8" />

### Môi trường

Laptop `LAPTOP-HH13KAN9`, Windows 11 Home Single Language (build 26300); Node.js 24.11.0; `curl.exe` 8.23.0 (Windows); backend chạy ở `localhost:3000`

### Ghi chú

- HW05, tìm thấy khi phân tích kết quả Load của demo skill nhóm auth-heavy (W3); không phải lỗi hiệu năng. Phân tích: [04_analysis.md](https://github.com/angquoc/software-testing-2026-HW05/blob/main/demo/auth-heavy/04_analysis.md).
- Related #92 (ô Mật khẩu trên trang Đăng nhập là `type="text"`): Cũng làm lộ mật khẩu nhưng ở giao diện Web, khác chỗ.
