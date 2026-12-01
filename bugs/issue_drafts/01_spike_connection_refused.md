### MSSV người báo

23120061

### Feature (mã FR)

FR-01: Đăng ký tài khoản (`POST /api/register`, request đầu vòng, chịu nhiều lỗi nhất). Lỗi ở mức kết nối nên gặp ở mọi endpoint của workflow W3: FR-02 `POST /api/login`, FR-04 `GET /api/users/me`, FR-06 `GET /api/products/:id`, FR-07 `POST /api/cart`, FR-08 `POST /api/checkout`, FR-11 `GET /api/orders/:id`.

### Nền tảng

API (backend)

### Test case phát hiện lỗi

HW05 Spike plan `23120061_Spike_20261201.jmx`: Nhóm nền 50 thread suốt 480 giây, nhóm đỉnh 1.950 thread (ramp-up 10 giây, chạy 70 giây từ giây 180), tổng 2.000 thread ở đỉnh; `results/Spike/23120061_Spike_20261201.jtl`. Thấy thêm ở Stress plan `23120061_Stress_20261130.jmx` bậc 2.000 thread (`-Jstep_threads=400`): `results/Stress/23120061_Stress_20261130.jtl` và lần chạy hỏng `results/Stress_failed_run1/23120061_Stress_20261130.jtl` ([test-plans](https://github.com/angquoc/software-testing-2026-HW05/tree/main/test-plans), [results](https://github.com/angquoc/software-testing-2026-HW05/tree/main/results))

### Mức độ (Severity)

Medium

### Điều kiện tiên quyết

- Backend EShop commit `85af3ba`, vừa bật lại (`cd backend && node server.js`: DB seed lại), không có tiến trình nào khác ở cổng 3000.
- JMeter 5.6.3 chạy non-GUI trên cùng máy với backend.

### Các bước tái hiện

1. `cd backend && node server.js`
2. Từ thư mục gốc repo HW05: `jmeter -n -t test-plans/23120061_Spike_20261201.jmx -l spike.jtl -e -o spike_html -j spike.log` (tham số mặc định của plan là giá trị chính thức, workflow W3: Đăng ký, đăng nhập, xem hồ sơ, xem 2 sản phẩm, thêm giỏ, thanh toán, xem đơn; think-time 1 đến 5 giây giữa các bước)
3. Tóm tắt theo khoảng 10 giây: `python -I skills/performance-testing/scripts/summarize_jtl.py spike.jtl --timeline 10`
4. Khoảng 50 đến 60 giây sau khi nhóm đỉnh bắt đầu (giây 230 đến 250 tính từ mẫu đầu), thời gian phản hồi lên khoảng 3 giây rồi backend từ chối kết nối hàng loạt cho tới khi nhóm đỉnh dừng.

Không tái hiện được bằng một request đơn lẻ: Lỗi chỉ xuất hiện khi có khoảng 2.000 người dùng đồng thời.

### Dữ liệu test

`data/users.csv` (nhóm nền), `data/users_spike.csv` (nhóm đỉnh, 150.000 tài khoản tự tạo, email `w3s...@example.test`), `data/products.csv` ([data](https://github.com/angquoc/software-testing-2026-HW05/tree/main/data))

### Kết quả mong đợi (theo đặc tả)

SRS (`README.md` của EShop) không có yêu cầu hiệu năng. Ngưỡng đặt ở bước thiết kế trước khi chạy ([01_workload.md mục 6](https://github.com/angquoc/software-testing-2026-HW05/blob/main/design/01_workload.md)): Trong đỉnh không có lỗi phía kết nối (`Non HTTP response`), ngoài khoảng đỉnh error ≤ 1%, theo slide Performance & Stress Testing của môn: Spike "no dropped requests, quick recovery"; khi quá tải thì "fail gracefully (429/503), not crash". Người dùng nền (50 thread, đã chạy ổn định trước đỉnh) không bị ảnh hưởng.

### Kết quả thực tế

Backend không trả 429 hay 503 mà từ chối kết nối TCP: JMeter ghi `Non HTTP response code: org.apache.http.conn.HttpHostConnectException`, thông báo `Connect to localhost:3000 [localhost/127.0.0.1, localhost/0:0:0:0:0:0:0:1] failed: Connection refused`. Backend không dừng (cùng PID trước và sau), không có lỗi assertion hay mã 5xx.

- **Spike** (01/12/2026, mẫu đầu 03:11:40, `results/Spike/23120061_Spike_20261201.jtl`):
  - Giây 180 đến 230 (đỉnh, 50 giây đầu): 41.195 request, 0 lỗi, p95 18 ms, khoảng 824 request mỗi giây.
  - Giây 230 đến 240: Thời gian phản hồi p95 khoảng 3 giây, lỗi 0,13%. Từ giây 242 có 31.771 request lỗi "Connection refused" (dòng đầu tiên: Dòng 57.572, `POST /api/register`, 03:15:44,223, thread `Spike peak 2-180`) và 63 lỗi "Connection reset". Mọi lỗi nằm trong giây 236 đến 251,2; hết 1,2 giây sau khi nhóm đỉnh dừng.
  - Người dùng nền cũng lỗi: 624 lỗi "Connection refused" ở nhóm nền 50 thread; p95 của nhóm nền 3,5 giây trong 20 giây cuối của đỉnh (trước đỉnh 5 ms).
  - Lúc lỗi, thread bị từ chối sang vòng mới ngay (không qua think-time) nên số request vọt lên: Giây 240 đến 250 là 3.237,9 request mỗi giây, 91,29% lỗi.
  - `monitor.csv` của backend (PID 31608): Số handle 2.216 suốt đỉnh, rồi 2.077 (giây 244), 952 (giây 249), 266 (giây 254); CPU của `node.exe` chỉ 23 đến 30% một lõi lúc lỗi; CPU toàn máy 63,5% ở giây 249.
- **Stress, lần chạy chính thức** (02:15:15, bậc tăng dần 400 → 2.000 thread, mỗi bậc ramp-up 30 giây): Không có "Connection refused"; 173 lỗi "Connection reset" (`SocketException`), tất cả từ giây 480 (bậc 2.000 thread) trở đi, trên `POST /api/checkout`, `GET /api/products/:id`, `POST /api/cart`.
- **Stress, lần chạy hỏng** (01:39:57, cùng plan): 18.334 lỗi "Connection refused" từ 01:49:31 (dòng đầu tiên: Dòng 269.969, bậc 2.000 thread) và 374 lỗi "Connection reset" từ 01:47:40; lần này `users.csv` hết dòng nên kết quả không dùng làm số chính thức, chỉ để cho thấy lỗi lặp lại.
- Cùng 2.000 thread: Tăng dần trong 2 phút mỗi bậc thì chỉ có 173 lỗi; dồn 1.950 thread trong 10 giây thì có hơn 31.000 lỗi.

### Ảnh chụp

Dòng `summary` của JMeter cho 30 giây có cơn lỗi (31.834 lỗi, 75,23%), cạnh Task Manager (`results/Spike/spike_peak_errors.png`):

<img width="2558" height="1364" alt="spike_peak_errors" src="https://github.com/user-attachments/assets/02550b89-2695-4903-96c2-9d72078e0732" />

Response Time Graph nạp `.jtl` của lần chạy: Đỉnh khoảng 03:15:20 đến 03:15:50 (`results/Spike/spike_response_time_graph.png`):

<img width="1280" height="685" alt="spike_response_time_graph" src="https://github.com/user-attachments/assets/98f3f78d-bf68-4af7-9817-8ffc0733f6a2" />

Lúc đỉnh chưa lỗi: `Active: 2000`, 920,6 request mỗi giây, `Err: 0`; Task Manager có `node` PID 31608 và Java (`results/Spike/spike_peak_2000.png`):

<img width="2558" height="1364" alt="spike_peak_2000" src="https://github.com/user-attachments/assets/3061d6a0-a30e-4fec-b41b-f08048b230fb" />

### Môi trường

Laptop `LAPTOP-HH13KAN9`, Windows 11 Home Single Language (build 26300), Intel Core i7-12700H (14 nhân, 20 luồng), RAM 15,7 GB; Node.js 24.11.0; JMeter 5.6.3, Java 21.0.10, chạy cùng máy với backend

### Ghi chú

- HW05, kind: performance. Số liệu đầy đủ: [03_results.md mục Spike và Stress](https://github.com/angquoc/software-testing-2026-HW05/blob/main/design/03_results.md).
- Giả thuyết, chưa kiểm phía backend: Khi response chậm (khoảng 3 giây), nhiều kết nối keep-alive bị đóng cùng lúc (số handle của `node.exe` giảm từ 2.211 xuống 952), JMeter mở lại kết nối ồ ạt, hàng đợi kết nối đang chờ của backend đầy nên hệ điều hành từ chối; thread bị từ chối lặp lại ngay nên thành cơn thử lại liên tục. Backend không có giới hạn tải hay trả 429/503 (`server.js` chỉ có `cors` và `bodyParser`).
- JMeter và backend chạy chung máy; CPU toàn máy chỉ vượt 20% trong lúc cơn lỗi đã xảy ra (giây 244 trở đi), nên máy chạy JMeter không phải nguyên nhân ban đầu. Chạy JMeter trên máy khác sẽ xác nhận chắc hơn.
- Related #119 (chậm dần trên đường ghi SQLite): Khác triệu chứng (#119 không có lỗi nào), có thể cùng gốc là backend xử lý chậm dưới tải.
