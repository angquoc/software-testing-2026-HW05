# W3 Khách mới đăng ký rồi mua workload: Phạm vi, workflow, tham số, ngưỡng (bản AI)

- Bước: `workload`
- Thời gian tạo: 2026-11-30 12:10 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: Đề `2026.HW05.Performance Testing_En.pdf` (Task 1); `WORKFLOW.md`; `README.md`; README repo nhóm mục 7 (bản local `HW02/HW02_group/README.md`); `eshop-sut/api_specification.md`; `eshop-sut/README.md` (SRS); `eshop-sut/backend/server.js`, `database.js` (commit `85af3ba`); slide `EN.Performance & Stress Testing AI-First (Redesigned).pdf` và `S11.2_Performance Testing.pdf`; cấu hình máy đọc bằng `Get-CimInstance` lúc 11:35; `C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat`
- Đã sửa trước khi giao: Không

## Quyết định sinh viên đã chốt trước khi viết

| Câu | Chọn | Nội dung |
|---|---|---|
| 1 | B | Mỗi vòng xem 2 sản phẩm, thêm 1 sản phẩm vào giỏ. Giữ đúng 7 endpoint của W3, không thêm `GET /api/cart` |
| 2 | A | Mỗi vòng là một khách mới: Đăng ký, đăng nhập, mua |
| 3 | B | Soak (D1) chạy plan Load lâu hơn bằng `-J`, không có plan thứ tư |
| 4 | A | Chỉ đăng nhập đúng mật khẩu; assertion tách 403 (bị khóa) khỏi 401 |
| 5 | | Ngưỡng lấy từ slide của môn (thư mục `CSC13003-CQ-Software Testing-CT4-VN/Slides`) |
| 6 | Đồng ý | Checkout gửi `total_amount` = giá × số lượng, kiểm tổng ở `GET /api/orders/:id`; lấy `orderId` theo hành vi của mã chỉ để nối request; không assert kiểu của `price` |

## Giả định

- GĐ-01: Think-time ngắn hơn người thật (người thật thường xem một trang 10 đến 30 giây). Rút ngắn để đạt mức tải mong muốn với số thread JMeter mà một laptop chạy được. Hệ quả: Một thread ở đây tương đương nhiều hơn một người dùng thật.
- GĐ-02: Thời gian phản hồi mỗi request khi tải thấp khoảng 10 ms (localhost, DB nhỏ). Chưa đo; chỉ dùng để ước tính RPS. Sai số không đáng kể vì think-time chiếm gần hết thời gian một vòng.
- GĐ-03: Chưa biết backend gãy ở mức nào. Số thread của Stress và Spike đặt bằng thuộc tính `__P` để chỉnh sau lần chạy thử ở bước `review` mà không phải sinh lại plan.
- GĐ-04: Trước mỗi lần chạy chính thức sẽ restart backend (WORKFLOW mục 3), nên email chỉ cần duy nhất trong một lần chạy.
- GĐ-05: Cỡ `.jtl` khoảng 250 byte mỗi mẫu (`jmeter-patterns.md` mục 11).
- GĐ-06: Khi thread group hết `duration`, JMeter dừng thread giữa vòng; vòng dở dang thiếu các bước cuối. Chưa chạy thử với workflow này; không tính là lỗi khi phân tích.

## Câu hỏi cho sinh viên

- CH-workload-01: Ngưỡng p95 cho từng request ở Load. Phương án: a. 800 ms (slide AI-First trang 9: Kịch bản Load của eShop "keep p95 < 800 ms"); b. 2000 ms (slide AI-First trang 11: Mục tiêu Load "p95 < 2 s"); c. 300 ms (slide AI-First trang 21 và 23: Ví dụ SLO và cổng CI). Đề xuất: a, vì đúng ví dụ eShop của môn; 2000 ms quá rộng cho API chạy localhost với DB vài nghìn dòng, 300 ms là ngưỡng smoke test trong CI chứ không phải ở tải dự kiến.
- CH-workload-02: Mức "tải dự kiến" của Load (đặc tả không có số người dùng). Phương án: a. 100 thread; b. 50 thread; c. Để trống, chốt sau lần chạy thử. Đề xuất: a, lý do ở mục 5.
- CH-workload-03: Gán listener. Phương án: a. Load: Aggregate Report; Stress: View Results Tree chỉ hiện lỗi; Spike: Response Time Graph; b. Load: Aggregate Report; Stress: Summary Report; Spike: View Results Tree chỉ hiện lỗi. Đề xuất: a, lý do ở mục 7. Lưu ý: Response Time Graph chưa chạy thử trong skill (`jmeter-patterns.md` mục 10 chỉ chạy thử Summary Report), bước `review` phải kiểm.
- CH-workload-04: Hình dạng tải của Stress. Phương án: a. 5 bậc (5 thread group lệch nhau 120 giây) rồi một pha hồi phục; b. 1 thread group ramp-up liên tục từ 0 tới 1000 thread trong 600 giây. Đề xuất: a, vì mỗi bậc giữ 2 phút cho p95 ổn định ở từng mức, đọc điểm gãy theo bậc rõ hơn; dạng b mỗi mức chỉ tồn tại vài giây.
- CH-workload-05: Assertion của `POST /api/cart`. Đặc tả mục 4.2 không có schema response, nên chỉ kiểm được mã 200. Phương án: a. Kiểm 200 và có trường `$.message` (lấy theo hành vi của mã, giống cách lấy `orderId` ở câu 6); b. Thêm `GET /api/cart` sau khi thêm giỏ để kiểm giỏ có sản phẩm vừa thêm (đổi workflow W3). Đề xuất: a, ghi rõ giới hạn trong report; b làm W3 khác bảng phân công.
- CH-workload-06: Tiêu chí hồi phục của Spike. Phương án: a. Sau khi đỉnh kết thúc 60 giây, p95 của mỗi khoảng 30 giây quay về không quá 1,2 lần p95 trước đỉnh; b. Chỉ báo thời gian hồi phục đo được, không đặt ngưỡng. Đề xuất: a, vì slide trang 13 yêu cầu "quick recovery" mà không cho số; 60 giây và 1,2 lần là đề xuất của AI, không có nguồn.
- CH-workload-07: Mức tải của Soak. Phương án: a. 80% số thread của bậc Stress cao nhất còn đạt ngưỡng Load; b. Đúng mức Load (100 thread). Đề xuất: a, vì đề yêu cầu tìm ngưỡng chịu tải của máy (maximum stable RPS); chạy ở mức Load chỉ xác nhận lại Load.
- CH-workload-08: Phần ramp-up có tính vào số so với ngưỡng không. Phương án: a. Không: Chỉ so phần giữ ổn định (bỏ ramp-up, slide AI-First trang 43 "No warm-up"); b. Có: Tính cả lần chạy. Đề xuất: a. Bảng Total của HTML report vẫn tính cả lần chạy, nên `03_results.md` ghi cả hai.
- CH-workload-09: Giới hạn dung lượng nộp bài. Đề không ghi giới hạn của Moodle. Phương án: a. Chỉ theo giới hạn GitHub 100 MB mỗi file; b. Moodle có giới hạn khác (sinh viên cho số). Đề xuất: a nếu sinh viên không biết số khác; ước lượng ở mục 5 đều dưới 50 MB mỗi `.jtl`.

## Nội dung

### 1. Phạm vi

Thứ tự trong một vòng (một khách mới):

| # | Label | Method, đường dẫn | Nhóm endpoint | Dữ liệu vào | Lấy ra | Oracle |
|---|---|---|---|---|---|---|
| 1 | `POST /api/register` | `POST /api/register` | Auth-heavy | CSV: `name`, `email` (duy nhất), `password` | `user_id` = `$.id` | API spec 1.1: 200, `{"message": "User registered successfully", "id": n}`; FR-01 |
| 2 | `POST /api/login` | `POST /api/login` | Auth-heavy | `email`, `password` của bước 1 | `token` = `$.token` | API spec 1.2: 200, có `token` và `user`; FR-02 |
| 3 | `GET /api/users/me` | `GET /api/users/me` | Auth-heavy | Header `Bearer ${token}` | | API spec 2.1 (cần token); FR-04 (chỉ hồ sơ của chính mình) |
| 4 | `GET /api/products/:id` | `GET /api/products/${view_id}` | Read-heavy | CSV: `view_id` | | API spec 3.2; FR-06 (tên, giá, mô tả, danh mục) |
| 5 | `GET /api/products/:id` | `GET /api/products/${buy_id}` | Read-heavy | CSV: `buy_id` | `buy_name` = `$.name`, `buy_price` = `$.price` | Như bước 4 |
| 6 | `POST /api/cart` | `POST /api/cart` | Transactional | `buy_id`, `buy_name`, `buy_price`, CSV: `quantity` | | API spec 4.2 (cần token, body `id`, `name`, `price`, `quantity`); FR-07 |
| 7 | `POST /api/checkout` | `POST /api/checkout` | Transactional | `total_amount` = `buy_price` × `quantity`; CSV: `shipping_address` | `order_id` = `$.orderId` | API spec 4.3 (cần token, body `total_amount`, `shipping_address`); FR-08 |
| 8 | `GET /api/orders/:id` | `GET /api/orders/${order_id}` | Read-heavy | Header `Bearer ${token}` | | API spec 4.5 (mục 4 yêu cầu token); FR-10 (đơn mới ở `pending`); FR-11 (chỉ đơn của mình) |

Assertion đề xuất (bước `plan` chi tiết hóa):

| # | Assertion | Căn cứ |
|---|---|---|
| 1 | Mã 200; `$.message` = `User registered successfully`; có `$.id` | API spec 1.1 |
| 2 | Mã 200; có `$.token`; `$.user.email` = `${email}`; `$.user.id` = `${user_id}` | API spec 1.2. So `user.id` để bắt trường hợp đăng nhập vào tài khoản trùng email của lần chạy trước (đặc điểm 2) |
| 3 | Mã 200; `$.id` = `${user_id}`; `$.email` = `${email}` | FR-04 |
| 4, 5 | Mã 200; `$.id` = id đã gửi; có `$.name`, `$.price` | API spec 3.2, FR-06. Không assert kiểu của `price` (quyết định câu 6) |
| 6 | Mã 200; có `$.message` (CH-workload-05) | API spec 4.2 không có schema response |
| 7 | Mã 200; có `$.orderId` | `orderId` lấy theo hành vi của mã, chỉ để nối sang bước 8 (quyết định câu 6) |
| 8 | Mã 200; `$.id` = `${order_id}`; `$.user_id` = `${user_id}`; `$.total_amount` = tổng đã gửi; `$.status` = `pending` | FR-08 (tổng đúng giỏ), FR-10, FR-11 |

Mọi request kiểm body, không chỉ mã trạng thái, vì nhiều callback của backend bỏ qua lỗi DB và vẫn trả 200 (đặc điểm 10). Không dùng Duration Assertion; ngưỡng thời gian so ở bước phân tích (`rules.md` mục 2).

### 2. Đặc điểm hệ thống ảnh hưởng tải

| # | Hiện tượng | Nguồn | Hệ quả cho thiết kế |
|---|---|---|---|
| 1 | Mỗi lần bật backend, DB bị xóa và seed lại: 2 tài khoản, 3 danh mục, 5 sản phẩm (id 1 đến 5), 4 mã giảm giá, 0 đơn hàng | `database.js:13-21`, `:84-111`, `:117` | Id sản phẩm trong CSV chỉ lấy từ 1 đến 5. Restart trước mỗi lần chạy chính thức để mọi lần chạy bắt đầu cùng trạng thái |
| 2 | Cột `email` không UNIQUE, không có index; đăng nhập chạy `SELECT * FROM users WHERE email = ?` (quét cả bảng) | `database.js:50-61`, `server.js:35` | Mỗi vòng thêm 1 dòng `users`, nên login chậm dần trong lúc chạy; đáng theo dõi ở Stress và Soak. Đăng ký trùng email không báo lỗi, login lấy dòng đầu, nên chạy lại không restart thì token thuộc tài khoản cũ: Assertion bước 2 so `user.id` |
| 3 | Mỗi lần sai mật khẩu bộ đếm tăng 2, khóa khi từ 3 trở lên, khóa 180 giây, trả 403. Đặc tả FR-02: Tăng 1, khóa từ lần sai thứ 3, khóa 30 giây (issue #90, #91) | `server.js:40-44`, `:54-63` | Mỗi vòng một tài khoản riêng, chỉ gửi đúng mật khẩu (quyết định câu 4). Xem mục 8 |
| 4 | Đăng nhập thành công cũng chạy `UPDATE users` | `server.js:47-50` | Login là request ghi. Trong một vòng có 4 thao tác ghi: Đăng ký, đăng nhập, thêm giỏ (RAM), checkout |
| 5 | JWT không có hạn dùng | `server.js:51` | Token dùng được tới hết vòng; không cần đăng nhập lại |
| 6 | Giỏ hàng là object `userCarts` trong RAM; chỉ `push`, không gộp sản phẩm trùng, không xóa sau checkout (FR-07, FR-08 lệch; issue #14) | `server.js:14`, `:290-295` | Mỗi vòng thêm một khóa `userCarts[user_id]` không bao giờ được xóa, nên RAM của backend tăng theo số vòng. Theo dõi ở Soak; restart mới mất |
| 7 | Checkout ghi `total_amount` do client gửi, không đọc giỏ (FR-08 yêu cầu backend tự tính) | `server.js:297-309` | Gửi đúng giá × số lượng (quyết định câu 6). Lệch FR-08 không kiểm dưới tải |
| 8 | `GET /api/orders/:id` không kiểm token (đặc tả mục 4 yêu cầu) | `server.js:344-349` | Plan vẫn gửi token theo đặc tả. Lỗi phân quyền không thuộc phạm vi hiệu năng |
| 9 | `GET /api/products/:id`: Id không có vẫn trả 200 `{}`; id chẵn trả `price` dạng chuỗi | `server.js:159-165` | Assertion kiểm `$.id`, không chỉ mã 200. Tổng tiền tính từ giá trị số của `price`, dù là chuỗi |
| 10 | Nhiều callback bỏ qua `err` và vẫn trả 200 | `server.js:113-115`, `:153-155`, `:345-348` | Dưới tải, lỗi DB có thể thành 200 với body `null` hoặc rỗng; assertion phải kiểm trường trong body |
| 11 | Một tiến trình Node, một kết nối SQLite, không có `PRAGMA journal_mode` (chế độ mặc định của SQLite) | `server.js:570`, `database.js:5` | Ghi DB đi tuần tự; Node xử lý JavaScript trên một nhân. Khi stress, CPU của `node.exe` có thể chạm khoảng 1 nhân (5% trên 20 luồng) trong khi máy còn rảnh. Liên quan đề xuất WAL ở Task 2 |
| 12 | Không có rate limit, không trả 429 hay 503 | `server.js` (không có middleware nào ngoài `cors`, `bodyParser`) | Quá tải sẽ thấy ở thời gian phản hồi tăng, timeout, hoặc mất kết nối, không thấy ở mã 429 |
| 13 | Đặc tả không có yêu cầu hiệu năng | SRS mục 1 đến 9 | Ngưỡng lấy từ slide (mục 6) |

### 3. Workflow của một người dùng ảo

Mỗi vòng lặp là một khách mới, đi trọn 8 request. Không có bước nào chỉ chạy một lần mỗi thread. Lỗi ở một bước thì bỏ phần còn lại của vòng (`on_sample_error` = `startnextloop`), vì các bước sau cần `user_id`, `token`, `order_id` của bước trước.

| # | Request | Think-time sau bước này | Vì sao |
|---|---|---|---|
| 1 | `POST /api/register` | 1 đến 3 giây | Chuyển từ form đăng ký sang form đăng nhập |
| 2 | `POST /api/login` | Không | Ứng dụng tự gọi hồ sơ ngay sau khi đăng nhập |
| 3 | `GET /api/users/me` | 2 đến 5 giây | Xem trang chủ, chọn sản phẩm |
| 4 | `GET /api/products/:id` (xem) | 2 đến 5 giây | Đọc chi tiết sản phẩm thứ nhất |
| 5 | `GET /api/products/:id` (mua) | 2 đến 5 giây | Đọc chi tiết sản phẩm thứ hai, quyết định mua |
| 6 | `POST /api/cart` | 2 đến 5 giây | Mở giỏ, nhập địa chỉ |
| 7 | `POST /api/checkout` | 1 đến 3 giây | Chờ trang xác nhận rồi mở đơn |
| 8 | `GET /api/orders/:id` | Không | Hết vòng; vòng sau là một khách mới |

Think-time đặt bằng Flow Control Action có Uniform Random Timer con, đặt đúng sau từng bước trên (`jmeter-patterns.md` mục 7), không đặt timer ở cấp thread group (sẽ nghỉ trước mọi request). Trung bình mỗi vòng nghỉ 2 + 3,5 × 4 + 2 = 18 giây.

Workflow phủ đủ ba nhóm:

- Auth-heavy (bước 1, 2, 3): Mỗi vòng có một lần đăng ký và một lần đăng nhập thật với tài khoản mới. Login vừa đọc (quét bảng `users`) vừa ghi (đặt lại bộ đếm khóa), và chạy trên bảng `users` lớn dần. Bước 3 kiểm token dùng được.
- Read-heavy (bước 4, 5, 8): Đọc chi tiết sản phẩm theo khóa chính (2 lần mỗi vòng) và đọc đơn vừa tạo.
- Transactional (bước 6, 7): Thêm giỏ (ghi RAM) và tạo đơn (ghi DB). Bước 8 xác nhận giao dịch ghi đúng (tổng tiền, chủ đơn, trạng thái).

### 4. Tỉ lệ request

Một vòng có 8 request:

| Nhóm | Request | Số mỗi vòng | Tỉ lệ |
|---|---|---|---|
| Auth-heavy | Đăng ký, đăng nhập, hồ sơ | 3 | 37,5% |
| Read-heavy | Chi tiết sản phẩm × 2, chi tiết đơn | 3 | 37,5% |
| Transactional | Thêm giỏ, checkout | 2 | 25% |

Đọc / ghi: 4 đọc (`users/me`, sản phẩm × 2, đơn) và 4 ghi (đăng ký, đăng nhập, giỏ, checkout), tức 50 / 50. Thực tế người dùng xem nhiều hơn mua và không phải ai cũng mua, nên tỉ lệ ghi ở đây cao hơn thực tế. Đây là đặc điểm của W3 (mọi khách đều đăng ký và mua); xem 2 sản phẩm mỗi vòng (quyết định câu 1) kéo tỉ lệ về phía đọc một phần. Ghi vào phần giới hạn của report.

### 5. Tham số từng kịch bản

Ước tính chung: Một vòng khoảng 18 giây nghỉ + 8 × 10 ms (GĐ-02), tức khoảng 18,1 giây, nên mỗi thread tạo khoảng 8 / 18,1 = 0,44 request mỗi giây. RPS ước tính = số thread × 0,44 (chỉ đúng khi hệ thống chưa quá tải; quá tải thì thời gian phản hồi tăng và RPS giảm theo, vì đây là mô hình đóng). Số mẫu = tổng (số thread × số giây) × 0,44. Cỡ `.jtl` = số mẫu × 250 byte (GĐ-05). Số dòng `users` mới = số mẫu / 8.

| Kịch bản | Mục đích | Thread | Ramp-up | Giữ | Tổng | Hình dạng | RPS ước tính | Số mẫu | Cỡ `.jtl` | Tài khoản mới |
|---|---|---|---|---|---|---|---|---|---|---|
| Load | Kiểm ngưỡng ở tải dự kiến | 100 | 120 giây | 300 giây | 7 phút | 1 thread group theo thời gian | 44 | khoảng 15.800 | khoảng 4 MB | khoảng 2.000 |
| Stress | Tìm điểm gãy và cách gãy, kiểm hồi phục | 200, 400, 600, 800, 1000 rồi 100 | 30 giây mỗi bậc | 120 giây mỗi bậc | khoảng 12,5 phút | 5 thread group 200 thread, `delay` 0, 120, 240, 360, 480 giây, cùng kết thúc ở giây 600; nhóm hồi phục 100 thread từ giây 615 tới 735 | 88, 176, 264, 352, 440, rồi 44 | khoảng 164.000 | khoảng 41 MB | khoảng 20.000 |
| Spike | Phản ứng khi tải tăng đột ngột và hồi phục | Nền 50; đỉnh thêm 500 | Nền 60 giây; đỉnh 10 giây | Nền 480 giây; đỉnh 60 giây (giây 180 tới 250) | 8 phút | 2 thread group song song, `serialize_threadgroups` = `false` | Nền 22; lúc đỉnh 242 | khoảng 24.000 | khoảng 6 MB | khoảng 3.000 |
| Soak (plan Load) | Ngưỡng chịu tải lâu dài | Theo CH-workload-07 (mặc định 100) | 120 giây | 900 giây | 17 phút | Như Load, đổi `-Jthreads`, `-Jduration` | 44 ở 100 thread | khoảng 42.000 ở 100 thread; khoảng 168.000 ở 400 thread | 10 đến 42 MB | 5.000 đến 21.000 |

Lý do từng con số:

- Load 100 thread: Đặc tả không có số người dùng. 100 người dùng cùng lúc của một shop demo, với think-time đã rút ngắn (GĐ-01), cho khoảng 44 RPS và 5,5 lượt đăng ký mỗi giây. Đủ để các thao tác ghi chồng lên nhau mà chưa phải mức stress. Ramp-up 120 giây và giữ 300 giây theo slide AI-First trang 7 và 8 ("gradual (2m)", "hold 5m"); 100 thread trong 120 giây là gần 1 thread mỗi giây, không thành spike.
- Stress 5 bậc tới 1000 thread (10 lần Load): Slide trang 7 cho stress "past peak ... keep climbing". Bậc 200 thread giữ 2 phút để p95 ở mỗi mức ổn định. Đọc điểm gãy bằng `summarize_jtl.py --timeline 30` (cột thread, p95, error %): Điểm gãy là bậc đầu tiên vượt ngưỡng ở mục 6. Nếu tới 1000 thread vẫn chưa gãy, bước `review` tăng bằng `-J` (GĐ-03). Nhóm hồi phục 100 thread (mức Load) sau 15 giây nghỉ để trả lời câu "Check recovery" của slide trang 12. Giới hạn thread của JMeter: Heap mặc định 1 GB (`jmeter.bat:151`); 1000 thread HTTP không lưu response thường nằm trong giới hạn này (chưa chạy thử).
- Spike nền 50, đỉnh thêm 500 trong 10 giây: Slide trang 7 cho spike "instant (10s)", trang 9 "traffic jumps 20×", trang 8 giữ đỉnh 1 phút. 550 / 50 = 11 lần, thấp hơn 20 lần để đỉnh nằm quanh vùng bậc 400 đến 600 của Stress. Sau khi có kết quả Stress, chỉnh `-Jspike_threads` để đỉnh vượt điểm gãy. Đỉnh bắt đầu ở giây 180 (sau ramp-up nền 60 giây và 120 giây ổn định để có p95 trước đỉnh); sau đỉnh còn 230 giây để đo hồi phục.
- Soak 15 phút: Đề yêu cầu 10 đến 15 phút. Ramp-up 120 giây như Load.

Mọi giá trị thread, ramp-up, thời lượng, thời điểm đỉnh đặt bằng `${__P(tên,mặc định)}` để chạy thử nhỏ và chạy Soak bằng `-J` mà không sửa plan.

Tổng thời gian chạy chính thức: Khoảng 45 phút (7 + 12,5 + 8 + 17), chưa tính restart và chuẩn bị giữa các lần.

### 6. Ngưỡng đạt

Đặc tả không có yêu cầu hiệu năng; mọi ngưỡng dưới đây lấy từ slide hoặc do AI đề xuất (có câu hỏi mở).

| Kịch bản | p95 mỗi label | Error % tối đa | Điều kiện khác | Căn cứ |
|---|---|---|---|---|
| Load | ≤ 800 ms (CH-workload-01) | 1% | Backend không dừng; tính trên phần giữ ổn định (CH-workload-08) | Slide AI-First trang 9 (p95 < 800 ms), trang 11 (error < 1%) |
| Stress | Không đặt đạt / không đạt | | Báo điểm gãy: Bậc đầu tiên có p95 > 800 ms hoặc error > 1%; báo cách gãy (timeout, mất kết nối, 500, backend dừng); nhóm hồi phục đạt ngưỡng Load | Slide trang 12 ("Go past the knee", "failure mode", "recovery") |
| Spike | ≤ 800 ms trước đỉnh | 1% ngoài khoảng đỉnh; trong đỉnh báo số đo | Không có lỗi phía kết nối (`Non HTTP response`) trong đỉnh; hồi phục theo CH-workload-06 | Slide trang 13 ("no dropped requests, quick recovery") |
| Soak | ≤ 800 ms | 1% | p95 của 5 phút cuối không cao hơn 5 phút đầu (sau ramp-up) quá 20%; báo RAM lớn nhất và xu hướng MB/phút của `node.exe` | Slide trang 13 ("metrics flat over time, no creep"); 20% là đề xuất của AI |

Ngưỡng endurance báo bằng số: RPS ổn định lớn nhất (từ bậc Stress cao nhất còn đạt và từ Soak), RAM lớn nhất của `node.exe`, xu hướng RAM MB/phút, CPU trung bình.

Lỗi do khóa tài khoản (403 ở bước 2) đếm riêng khi phân tích, không gộp với lỗi do tải.

### 7. Listener

Mỗi plan một loại khác nhau (đề Task 1). Đề xuất theo CH-workload-03 phương án a:

| Plan | Listener | `guiclass` | Vì sao |
|---|---|---|---|
| Load | Aggregate Report | `StatVisualizer` | Có p90, p95, p99 theo label, so thẳng với ngưỡng p95 |
| Stress | View Results Tree, chỉ hiện lỗi (`error_logging` = `true`) | `ViewResultsFullVisualizer` | Mục đích của Stress là xem cách gãy: Đọc từng request lỗi (mã, thông báo, body). Chỉ giữ lỗi nên không tốn RAM như khi giữ mọi response |
| Spike | Response Time Graph | `RespTimeGraphVisualizer` | Thấy thời gian phản hồi theo thời gian: Đỉnh và đoạn hồi phục |
| Soak | Dùng plan Load (Aggregate Report) | | Quyết định câu 3 |

Chạy non-GUI thì listener không hiện gì; ảnh của listener chụp bằng cách mở plan trong GUI và nạp `.jtl` của lần chạy chính thức (`jmeter-patterns.md` mục 10). Theo dõi theo thời gian của mọi kịch bản có thêm trong HTML report (`-e -o`).

### 8. Khóa tài khoản và reset

Tránh khóa dưới tải:

- Mỗi vòng đăng ký một tài khoản mới và chỉ dùng tài khoản đó; không thread nào dùng chung tài khoản.
- Chỉ gửi đúng mật khẩu đã đăng ký (lấy cùng dòng CSV). Không có bước sai mật khẩu (quyết định câu 4).
- Không dùng 2 tài khoản seed (`admin@eshop.com`, `test@eshop.com`).
- Đăng ký lỗi thì bỏ phần còn lại của vòng (`startnextloop`), không đăng nhập bằng tài khoản chưa tạo.

Khóa vẫn có thể xảy ra nếu: Dữ liệu CSV sai mật khẩu, hoặc email trùng với tài khoản của lần chạy trước có mật khẩu khác (khi quên restart). Theo mã, chỉ 2 lần sai là khóa (đặc điểm 3).

Phát hiện trong `.jtl`: Bước 2 có `responseCode` 403 là bị khóa, 401 là sai thông tin. Assertion mã 200 sẽ ghi mã thực tế vào `failureMessage`; khi tóm tắt lọc label `POST /api/login` theo `responseCode`.

Reset trước mỗi lần chạy chính thức (WORKFLOW mục 3):

1. Tắt backend (Ctrl+C), bật lại `node server.js`. DB seed lại, giỏ hàng trong RAM mất.
2. Kiểm backend sống: `GET http://localhost:3000/api/products` trả danh sách 5 sản phẩm.
3. Ghi giờ restart và cách reset vào `03_results.md`.

Mất khi reset: Mọi tài khoản đã đăng ký, đơn hàng, giỏ hàng. Không ảnh hưởng vì mỗi vòng tự đăng ký tài khoản mới. Nếu giữa chừng thấy 403 mà không muốn restart: Lệnh SQL mở khóa ở WORKFLOW mục 3 (giữ dữ liệu).

Lấy RAM, cỡ bảng sau mỗi lần chạy trước khi restart (nếu cần cho phân tích): Số dòng `users`, `orders` đọc bằng `sqlite3` chỉ đọc.

### 9. Đo tài nguyên

| Theo dõi | Bằng gì | Khi nào |
|---|---|---|
| CPU, RAM của `node.exe` (backend) theo thời gian | `monitor_process.py --port 3000 --interval 5 --out results/<Kịch bản>/monitor.csv`, bật trước JMeter, dừng bằng Ctrl+C sau "end of run" | Mọi lần chạy chính thức |
| CPU toàn máy (JMeter tranh CPU với backend) | Cột `sys_cpu_pct` của `monitor.csv` | Như trên |
| Ảnh JMeter cùng Task Manager (tab Details, cột CPU, Memory của `node.exe` và `java.exe`) | Chụp màn hình | Load: Giữa pha giữ (khoảng phút 4). Stress: Cuối mỗi bậc, nhất là bậc gãy, và pha hồi phục. Spike: Trước đỉnh, giữa đỉnh (khoảng giây 210), sau hồi phục. Soak: Phút 3, 10, 17 |

Ảnh và `monitor.csv` để trong `results/<Kịch bản>/` (WORKFLOW mục 2).

### 10. Rủi ro làm lệch kết quả

- JMeter và backend chạy chung máy (`LAPTOP-HH13KAN9`, i7-12700H 14 nhân 20 luồng, RAM 15,7 GB). Ở Stress, JMeter với 1000 thread có thể dùng nhiều CPU hơn backend; tách bằng `sys_cpu_pct` và CPU của `java.exe`. Ghi vào phần giới hạn của report.
- RAM trống lúc 11:35 chỉ 1,2 GB, trong khi heap JMeter đặt sẵn 1 GB. Tắt trình duyệt và ứng dụng nặng trước lần chạy chính thức; thiếu RAM thì Windows dùng bộ nhớ ảo và số đo lệch.
- Dữ liệu tăng trong lúc chạy: Bảng `users` không có index lớn thêm một dòng mỗi vòng (khoảng 20.000 dòng cuối Stress); `userCarts` trong RAM thêm một khóa mỗi vòng; bảng `orders` lớn dần. Login chậm dần có thể do dữ liệu chứ không chỉ do số thread; khi phân tích Stress so p95 của login với p95 của `GET /api/products/:id` (không phụ thuộc cỡ bảng `users`) để tách hai nguyên nhân.
- Ghi tuần tự trên một kết nối SQLite (đặc điểm 11): Ở tải cao, ghi chờ nhau. Đây là hành vi cần đo, không phải lỗi của plan.
- Cache: Đọc sản phẩm luôn trúng 5 dòng, SQLite và hệ điều hành cache gần hết, nên đọc sản phẩm nhanh hơn thực tế. Bỏ phần ramp-up khi so ngưỡng (CH-workload-08).
- Máy ngủ, đổi chế độ nguồn, Windows Update, phần mềm diệt virus quét `database.sqlite`: Cắm sạc, chọn chế độ hiệu năng cao, tắt sleep trong lúc chạy.
- Hết cổng tạm phía JMeter trên Windows khi stress (`BindException`): Bật `use_keepalive`; nếu vẫn gặp thì tách thành lỗi phía client khi phân tích (`lessons.md`).
- Vòng dở dang khi thread group hết `duration` (GĐ-06).

### 11. Việc để bước sau

- `data`: CSV có các cột `name`, `email`, `password`, `view_id`, `buy_id`, `quantity`, `shipping_address`. Email duy nhất trong một lần chạy, đủ cho kịch bản lớn nhất (khoảng 21.000 vòng ở Soak 400 thread hoặc 20.000 ở Stress), hoặc sinh phần duy nhất lúc chạy. Mật khẩu đạt FR-01 (8 ký tự trở lên, có chữ hoa, chữ thường, số, ký tự đặc biệt). `view_id`, `buy_id` trong 1 đến 5, có cả id chẵn (giá dạng chuỗi) và id lẻ.
- `plan`: Tính `total_amount` từ `buy_price` × `quantity` lúc chạy; HTTP Request Defaults có timeout (`jmeter-patterns.md` mục 2).
- `run` (D2): Chạy GUI hay non-GUI, video quay cửa sổ nào.
