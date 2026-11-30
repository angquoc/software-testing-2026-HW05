# W3 Khách mới đăng ký rồi mua: Workload, tham số, ngưỡng (bản chốt)

- Bước: `workload`, bản review
- Cập nhật: 2026-11-30 12:35 (UTC+7)
- Bản AI: `design/ai_raw/workload.md` (2026-11-30 12:10)
- Người chốt: Nguyễn Thị Ánh Ngọc (23120061)
- Căn cứ: Đề `2026.HW05.Performance Testing_En.pdf` (Task 1); `WORKFLOW.md`; README repo nhóm mục 7; `eshop-sut/api_specification.md`; `eshop-sut/README.md` (SRS); `eshop-sut/backend/server.js`, `database.js` (commit `85af3ba`); slide `EN.Performance & Stress Testing AI-First (Redesigned).pdf`; cấu hình máy đọc bằng `Get-CimInstance`

## Quyết định đã chốt

Trước khi AI viết:

| Câu | Chọn | Nội dung |
|---|---|---|
| 1 | B | Mỗi vòng xem 2 sản phẩm, thêm 1 sản phẩm vào giỏ. Giữ đúng 7 endpoint của W3 |
| 2 | A | Mỗi vòng là một khách mới: Đăng ký, đăng nhập, mua |
| 3 | B | Soak (D1) chạy plan Load lâu hơn bằng `-J`, không có plan thứ tư |
| 4 | A | Chỉ đăng nhập đúng mật khẩu; assertion tách 403 (bị khóa) khỏi 401 |
| 5 | | Ngưỡng lấy từ slide của môn |
| 6 | Đồng ý | Checkout gửi `total_amount` = giá × số lượng, kiểm tổng ở `GET /api/orders/:id`; `orderId` lấy theo hành vi của mã chỉ để nối request; không assert kiểu của `price` |

Câu hỏi mở của bản AI:

| Mã | Chọn | Nội dung |
|---|---|---|
| CH-workload-01 | a | p95 mỗi label ở Load ≤ 800 ms |
| CH-workload-02 | a | Tải dự kiến 100 thread |
| CH-workload-03 | a | Load: Aggregate Report; Stress: View Results Tree chỉ hiện lỗi; Spike: Response Time Graph |
| CH-workload-04 | a | Stress 5 bậc rồi pha hồi phục |
| CH-workload-05 | a | `POST /api/cart` kiểm mã 200 và có `$.message`; ghi giới hạn trong report |
| CH-workload-06 | a | Spike hồi phục: Trong 60 giây sau đỉnh, p95 mỗi khoảng 30 giây ≤ 1,2 lần p95 trước đỉnh |
| CH-workload-07 | a | Soak ở 80% số thread của bậc Stress cao nhất còn đạt ngưỡng Load |
| CH-workload-08 | a | So ngưỡng trên phần giữ ổn định, bỏ ramp-up; `03_results.md` ghi cả số của cả lần chạy |
| CH-workload-09 | a | Giới hạn dung lượng theo GitHub: 100 MB mỗi file |

## Giả định

- GĐ-01: Think-time ngắn hơn người thật (người thật thường xem một trang 10 đến 30 giây), để đạt mức tải mong muốn với số thread JMeter mà một laptop chạy được. Một thread ở đây tương đương nhiều hơn một người dùng thật.
- GĐ-02: Thời gian phản hồi mỗi request khi tải thấp khoảng 10 ms (chưa đo), chỉ dùng để ước tính RPS.
- GĐ-03: Chưa biết backend gãy ở mức nào. Số thread của Stress và Spike đặt bằng `__P` để chỉnh sau lần chạy thử ở bước `review`.
- GĐ-04: Trước mỗi lần chạy chính thức restart backend, nên email chỉ cần duy nhất trong một lần chạy.
- GĐ-05: Cỡ `.jtl` khoảng 250 byte mỗi mẫu (CSV mặc định 17 cột, không lưu response).
- GĐ-06: Khi thread group hết `duration`, JMeter dừng thread giữa vòng; vòng dở dang thiếu các bước cuối (chưa chạy thử), không tính là lỗi.

## 1. Phạm vi

Thứ tự trong một vòng (một khách mới). Mọi request `POST` (bước 1, 2, 6, 7) gửi `Content-Type: application/json`, vì backend chỉ đọc body qua `bodyParser.json()` (`server.js:12`).

| # | Label | Method, đường dẫn | Nhóm endpoint | Header | Dữ liệu vào | Lấy ra | Oracle |
|---|---|---|---|---|---|---|---|
| 1 | `POST /api/register` | `POST /api/register` | Auth-heavy | `Content-Type: application/json` | CSV: `name`, `email` (duy nhất), `password` | `user_id` = `$.id` | API spec 1.1: 200, `{"message": "User registered successfully", "id": n}`; FR-01 |
| 2 | `POST /api/login` | `POST /api/login` | Auth-heavy | `Content-Type: application/json` | `email`, `password` của bước 1 | `token` = `$.token` | API spec 1.2: 200, có `token` và `user`; FR-02 |
| 3 | `GET /api/users/me` | `GET /api/users/me` | Auth-heavy | `Authorization: Bearer ${token}` | | | API spec 2.1; FR-04 (chỉ hồ sơ của chính mình) |
| 4 | `GET /api/products/:id` | `GET /api/products/${view_id}` | Read-heavy | | CSV: `view_id` | | API spec 3.2; FR-06 |
| 5 | `GET /api/products/:id` | `GET /api/products/${buy_id}` | Read-heavy | | CSV: `buy_id` | `buy_name` = `$.name`, `buy_price` = `$.price` | Như bước 4 |
| 6 | `POST /api/cart` | `POST /api/cart` | Transactional | `Authorization: Bearer ${token}`, `Content-Type: application/json` | `buy_id`, `buy_name`, `buy_price`, CSV: `quantity` | | API spec 4.2 (body `id`, `name`, `price`, `quantity`); FR-07 |
| 7 | `POST /api/checkout` | `POST /api/checkout` | Transactional | `Authorization: Bearer ${token}`, `Content-Type: application/json` | `total_amount` = `buy_price` × `quantity`; CSV: `shipping_address` | `order_id` = `$.orderId` | API spec 4.3; FR-08 |
| 8 | `GET /api/orders/:id` | `GET /api/orders/${order_id}` | Read-heavy | `Authorization: Bearer ${token}` | | | API spec 4.5 (mục 4 yêu cầu token); FR-10 (đơn mới ở `pending`); FR-11 |

Kiểu số của `price` và `total_amount` (id chẵn trả `price` dạng chuỗi, `server.js:162`):

- JSON Extractor trả giá trị chuỗi không kèm ngoặc kép, nên `buy_price` luôn là chữ số trơn (`28000000`) dù response là số hay chuỗi. Không cần bước ép kiểu riêng.
- Body bước 6 viết `"price": ${buy_price}` và bước 7 viết `"total_amount": ${total_amount}`, **không** đặt trong ngoặc kép, để luôn gửi kiểu số đúng API spec 4.2, 4.3.
- `total_amount` tính bằng phép nhân số nguyên lúc chạy (ví dụ `__jexl3`), không qua số thực, để không ra dạng `5.6E7`. Lớn nhất 45.000.000 × 3 = 135.000.000, còn trong giới hạn số nguyên 32 bit.
- Assertion bước 8 so `$.total_amount` với `${total_amount}` dạng chuỗi số nguyên; không cần JSR223 Assertion.
- Các ý trên theo cách JSON Extractor và hàm `__jexl3` của JMeter hoạt động, chưa chạy thử. Bước `review` kiểm với sản phẩm id chẵn (2, 4) và id lẻ.

Assertion (bước `plan` chi tiết hóa):

| # | Assertion | Căn cứ |
|---|---|---|
| 1 | Mã 200; `$.message` = `User registered successfully`; có `$.id` | API spec 1.1 |
| 2 | Mã 200; có `$.token`; `$.user.email` = `${email}`; `$.user.id` = `${user_id}` | API spec 1.2. So `user.id` để bắt trường hợp đăng nhập vào tài khoản trùng email cũ (đặc điểm 2) |
| 3 | Mã 200; `$.id` = `${user_id}`; `$.email` = `${email}` | FR-04 |
| 4, 5 | Mã 200; `$.id` = id đã gửi; có `$.name`, `$.price` | API spec 3.2, FR-06. Không assert kiểu của `price` |
| 6 | Mã 200; có `$.message` | API spec 4.2 không có schema response (CH-workload-05) |
| 7 | Mã 200; có `$.orderId` | `orderId` lấy theo hành vi của mã, chỉ để nối sang bước 8 |
| 8 | Mã 200; `$.id` = `${order_id}`; `$.user_id` = `${user_id}`; `$.total_amount` = `${total_amount}`; `$.status` = `pending` | FR-08, FR-10, FR-11 |

Mọi request kiểm body, không chỉ mã trạng thái, vì nhiều callback của backend bỏ qua lỗi DB và vẫn trả 200 (đặc điểm 10). Không dùng Duration Assertion; ngưỡng thời gian so ở bước phân tích.

## 2. Đặc điểm hệ thống ảnh hưởng tải

| # | Hiện tượng | Nguồn | Hệ quả cho thiết kế |
|---|---|---|---|
| 1 | Mỗi lần bật backend, DB bị xóa và seed lại: 2 tài khoản, 3 danh mục, 5 sản phẩm (id 1 đến 5), 4 mã giảm giá, 0 đơn hàng | `database.js:13-21`, `:84-111`, `:117` | Id sản phẩm trong CSV chỉ lấy từ 1 đến 5. Restart trước mỗi lần chạy chính thức |
| 2 | Cột `email` không UNIQUE, không có index; đăng nhập chạy `SELECT * FROM users WHERE email = ?` (quét cả bảng) | `database.js:50-61`, `server.js:35` | Mỗi vòng thêm 1 dòng `users`, login chậm dần trong lúc chạy. Đăng ký trùng email không báo lỗi, login lấy dòng đầu: Email không được lặp trong một lần chạy (mục 8), assertion bước 2 so `user.id` |
| 3 | Khóa tài khoản trong mã khác FR-02 (issue #90, #91) | `server.js:40-44`, `:54-63` | Chi tiết và cách xử lý ở mục 8 |
| 4 | Đăng nhập thành công cũng chạy `UPDATE users` | `server.js:47-50` | Login là request ghi. Một vòng có 4 thao tác ghi: Đăng ký, đăng nhập, thêm giỏ (RAM), checkout |
| 5 | JWT không có hạn dùng | `server.js:51` | Token dùng được tới hết vòng |
| 6 | Giỏ hàng là object `userCarts` trong RAM; chỉ `push`, không gộp, không xóa sau checkout (FR-07, FR-08 lệch; issue #14) | `server.js:14`, `:290-295` | Mỗi vòng thêm một khóa không bao giờ được xóa, RAM của backend tăng theo số vòng. Theo dõi ở Soak |
| 7 | Checkout ghi `total_amount` do client gửi, không đọc giỏ (FR-08 yêu cầu backend tự tính) | `server.js:297-309` | Gửi đúng giá × số lượng. Lệch FR-08 không kiểm dưới tải |
| 8 | `GET /api/orders/:id` không kiểm token (đặc tả mục 4 yêu cầu) | `server.js:344-349` | Plan vẫn gửi token theo đặc tả |
| 9 | `GET /api/products/:id`: Id không có vẫn trả 200 `{}`; id chẵn trả `price` dạng chuỗi | `server.js:159-165` | Assertion kiểm `$.id`. Cách gửi và so `price`, `total_amount` ở mục 1 |
| 10 | Nhiều callback bỏ qua `err` và vẫn trả 200 | `server.js:113-115`, `:153-155`, `:345-348` | Assertion phải kiểm trường trong body |
| 11 | Một tiến trình Node, một kết nối SQLite, không có `PRAGMA journal_mode` | `server.js:570`, `database.js:5` | Ghi DB đi tuần tự; JavaScript chạy trên một nhân. Khi stress, CPU của `node.exe` có thể chạm khoảng 1 nhân (5% trên 20 luồng) trong khi máy còn rảnh. Liên quan đề xuất WAL ở Task 2 |
| 12 | Không có rate limit, không trả 429 hay 503 | `server.js` (chỉ có middleware `cors`, `bodyParser`) | Quá tải thấy ở thời gian phản hồi, timeout, mất kết nối, không thấy ở mã 429 |
| 13 | `bodyParser.json()` chỉ đọc body có `Content-Type: application/json` | `server.js:12` | Mọi `POST` phải gửi header này (mục 1) |
| 14 | Đặc tả không có yêu cầu hiệu năng | SRS mục 1 đến 9 | Ngưỡng lấy từ slide (mục 6) |

## 3. Workflow của một người dùng ảo

Mỗi vòng lặp là một khách mới, đi trọn 8 request. Lỗi ở một bước thì bỏ phần còn lại của vòng (`on_sample_error` = `startnextloop`), vì các bước sau cần `user_id`, `token`, `order_id` của bước trước.

| # | Request | Think-time sau bước này | Vì sao |
|---|---|---|---|
| 1 | `POST /api/register` | 1 đến 3 giây | Chuyển từ form đăng ký sang form đăng nhập |
| 2 | `POST /api/login` | Không | Ứng dụng tự gọi hồ sơ ngay sau khi đăng nhập |
| 3 | `GET /api/users/me` | 2 đến 5 giây | Xem trang chủ, chọn sản phẩm |
| 4 | `GET /api/products/:id` (xem) | 2 đến 5 giây | Đọc chi tiết sản phẩm thứ nhất |
| 5 | `GET /api/products/:id` (mua) | 2 đến 5 giây | Đọc sản phẩm thứ hai, quyết định mua |
| 6 | `POST /api/cart` | 2 đến 5 giây | Mở giỏ, nhập địa chỉ |
| 7 | `POST /api/checkout` | 1 đến 3 giây | Chờ trang xác nhận rồi mở đơn |
| 8 | `GET /api/orders/:id` | Không | Hết vòng; vòng sau là một khách mới |

Think-time đặt bằng Flow Control Action có Uniform Random Timer con, ngay sau từng bước trên; không đặt timer ở cấp thread group (timer ở cấp đó chạy trước mọi request). Trung bình mỗi vòng nghỉ 2 + 3,5 × 4 + 2 = 18 giây.

Workflow phủ đủ ba nhóm:

- Auth-heavy (bước 1, 2, 3): Mỗi vòng có một lần đăng ký và một lần đăng nhập thật với tài khoản mới. Login vừa đọc (quét bảng `users`) vừa ghi (đặt lại bộ đếm khóa), trên bảng `users` lớn dần. Bước 3 kiểm token dùng được.
- Read-heavy (bước 4, 5, 8): Đọc chi tiết sản phẩm theo khóa chính (2 lần mỗi vòng) và đọc đơn vừa tạo.
- Transactional (bước 6, 7): Thêm giỏ (ghi RAM) và tạo đơn (ghi DB). Bước 8 xác nhận giao dịch ghi đúng (tổng tiền, chủ đơn, trạng thái).

## 4. Tỉ lệ request

| Nhóm | Request | Số mỗi vòng | Tỉ lệ |
|---|---|---|---|
| Auth-heavy | Đăng ký, đăng nhập, hồ sơ | 3 | 37,5% |
| Read-heavy | Chi tiết sản phẩm × 2, chi tiết đơn | 3 | 37,5% |
| Transactional | Thêm giỏ, checkout | 2 | 25% |

Đọc / ghi: 4 / 4. Thực tế người dùng xem nhiều hơn mua và không phải ai cũng mua, nên tỉ lệ ghi ở đây cao hơn thực tế. Đây là đặc điểm của W3 (mọi khách đều đăng ký và mua); xem 2 sản phẩm mỗi vòng kéo tỉ lệ về phía đọc một phần. Ghi vào phần giới hạn của report.

## 5. Tham số từng kịch bản

Ước tính chung: Một vòng khoảng 18 giây nghỉ + 8 × 10 ms, tức khoảng 18,1 giây, nên mỗi thread tạo khoảng 0,44 request mỗi giây. RPS ước tính = số thread × 0,44 (chỉ đúng khi chưa quá tải; quá tải thì RPS giảm theo, vì đây là mô hình đóng). Số mẫu = tổng (số thread × số giây) × 0,44. Cỡ `.jtl` = số mẫu × 250 byte. Số tài khoản mới = số mẫu / 8.

`duration` của thread group trong JMeter tính từ lúc nhóm bắt đầu, gồm cả ramp-up. Cột "Duration JMeter" ghi giá trị đặt vào plan.

| Kịch bản | Mục đích | Thread | Ramp-up | Giữ | Tổng | Duration JMeter | Hình dạng | RPS ước tính | Số mẫu | Cỡ `.jtl` | Tài khoản mới |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Load | Kiểm ngưỡng ở tải dự kiến | 100 | 120 giây | 300 giây | 7 phút | 420 | 1 thread group theo thời gian | 44 | khoảng 15.800 | khoảng 4 MB | khoảng 2.000 |
| Stress | Tìm điểm gãy và cách gãy, kiểm hồi phục | 200, 400, 600, 800, 1000 rồi 100 | 30 giây mỗi bậc | Mỗi bậc 120 giây tính cả ramp-up, nên mỗi mức chỉ giữ đủ tải 90 giây (bậc 1000 thread: Giây 510 tới 600); hồi phục 120 giây tính cả ramp-up (đủ tải giây 645 tới 735) | khoảng 12,5 phút | Bậc i: 600 − 120 × (i − 1); hồi phục 120, `delay` 615 | 5 thread group 200 thread, `delay` 0, 120, 240, 360, 480 giây, cùng kết thúc ở giây 600; nhóm hồi phục 100 thread từ giây 615 tới 735 | 88, 176, 264, 352, 440, rồi 44 | khoảng 157.000 | khoảng 39 MB | khoảng 20.000 |
| Spike | Phản ứng khi tải tăng đột ngột và hồi phục | Nền 50; đỉnh thêm 500 | Nền 60 giây; đỉnh 10 giây | Nền 420 giây; đỉnh ramp-up 10 giây + giữ 60 giây (giây 180 tới 250) | 8 phút | Nền 480; đỉnh 70, `delay` 180 | 2 thread group song song, `serialize_threadgroups` = `false` | Nền 22; lúc đỉnh 242 | khoảng 24.000 | khoảng 6 MB | khoảng 3.000 |
| Soak (plan Load) | Ngưỡng chịu tải lâu dài | 80% bậc Stress cao nhất còn đạt (CH-workload-07) | 120 giây | 900 giây | 17 phút | 1020 | Như Load, đổi `-Jthreads`, `-Jduration` | 0,44 × số thread | khoảng 42.000 ở 100 thread; khoảng 338.000 ở 800 thread | 10 MB ở 100 thread; khoảng 85 MB ở 800 thread | 5.000 đến 42.000 |

Lý do từng con số:

- Load 100 thread: Đặc tả không có số người dùng. 100 người dùng cùng lúc với think-time đã rút ngắn (GĐ-01) cho khoảng 44 RPS và 5,5 lượt đăng ký mỗi giây, đủ để các thao tác ghi chồng lên nhau mà chưa phải mức stress. Ramp-up 120 giây và giữ 300 giây theo slide AI-First trang 7 và 8 ("gradual (2m)", "hold 5m"); gần 1 thread mỗi giây nên không thành spike.
- Stress 5 bậc tới 1000 thread (10 lần Load): Slide trang 7 cho stress "past peak ... keep climbing". Mỗi bậc thêm 200 thread trong 30 giây rồi giữ đủ tải 90 giây tới khi bậc sau bắt đầu. Điểm gãy đọc theo khoảng 30 giây (cột thread, p95, error %), chỉ dùng 3 khoảng đủ tải của mỗi bậc, bỏ khoảng đầu đang ramp-up: Bậc đầu tiên vượt ngưỡng ở mục 6. Tới 1000 thread vẫn chưa gãy thì bước `review` tăng bằng `-J` (GĐ-03). Nhóm hồi phục 100 thread (mức Load) sau 15 giây nghỉ, theo câu "Check recovery" của slide trang 12. Heap JMeter mặc định 1 GB (`jmeter.bat:151`); 1000 thread không lưu response thường nằm trong giới hạn này (chưa chạy thử).
- Spike nền 50, đỉnh thêm 500 trong 10 giây: Slide trang 7 cho spike "instant (10s)", trang 8 giữ đỉnh 1 phút, trang 9 "traffic jumps 20×". 550 / 50 = 11 lần, để đỉnh nằm quanh bậc 400 đến 600 của Stress. Sau khi có kết quả Stress, chỉnh `-Jspike_threads` để đỉnh vượt điểm gãy. Đỉnh bắt đầu ở giây 180 (sau ramp-up nền 60 giây và 120 giây ổn định để có p95 trước đỉnh), kết thúc ở giây 250 (10 + 60 giây); sau đỉnh còn 230 giây để đo hồi phục.
- Soak 15 phút giữ (đề yêu cầu 10 đến 15 phút), ramp-up 120 giây như Load. Theo giới hạn 100 MB mỗi file (CH-workload-09), `.jtl` của Soak dưới 100 MB khi số thread không quá khoảng 900 (17 phút × 0,44 × 250 byte mỗi thread khoảng 0,11 MB). Bậc đạt cao nhất của Stress mà cho Soak vượt 900 thread thì giảm thời gian giữ về 10 phút (mức thấp nhất đề cho).

Mọi giá trị thread, ramp-up, thời lượng, thời điểm đỉnh đặt bằng `${__P(tên,mặc định)}` để chạy thử nhỏ và chạy Soak bằng `-J` mà không sửa plan.

Tổng thời gian chạy chính thức: Khoảng 45 phút (7 + 12,5 + 8 + 17), chưa tính restart và chuẩn bị.

## 6. Ngưỡng đạt

Đặc tả không có yêu cầu hiệu năng; ngưỡng lấy từ slide hoặc do AI đề xuất và sinh viên đã chốt.

| Kịch bản | p95 mỗi label | Error % tối đa | Điều kiện khác | Căn cứ |
|---|---|---|---|---|
| Load | ≤ 800 ms | 1% | Backend không dừng; tính trên phần giữ ổn định (CH-workload-08) | Slide AI-First trang 9 (p95 < 800 ms), trang 11 (error < 1%) |
| Stress | Không đặt đạt / không đạt | | Báo điểm gãy: Bậc đầu tiên có p95 > 800 ms hoặc error > 1%; báo cách gãy (timeout, mất kết nối, 500, backend dừng); nhóm hồi phục đạt ngưỡng Load | Slide trang 12 |
| Spike | ≤ 800 ms trước đỉnh | 1% ngoài khoảng đỉnh; trong đỉnh báo số đo | Không có lỗi phía kết nối (`Non HTTP response`) trong đỉnh; trong 60 giây sau đỉnh, p95 mỗi khoảng 30 giây ≤ 1,2 lần p95 trước đỉnh | Slide trang 13 ("no dropped requests, quick recovery"); 60 giây và 1,2 lần do AI đề xuất (CH-workload-06) |
| Soak | ≤ 800 ms | 1% | p95 của 5 phút cuối không cao hơn 5 phút đầu (sau ramp-up) quá 20%; báo RAM lớn nhất và xu hướng MB/phút của `node.exe` | Slide trang 13 ("metrics flat over time, no creep"); 20% do AI đề xuất |

Ngưỡng endurance báo bằng số: RPS ổn định lớn nhất (bậc Stress cao nhất còn đạt và Soak), RAM lớn nhất của `node.exe`, xu hướng RAM MB/phút, CPU trung bình.

Lỗi do khóa tài khoản (403 ở bước 2) đếm riêng khi phân tích, không gộp với lỗi do tải.

## 7. Listener

| Plan | Listener | `guiclass` | Vì sao |
|---|---|---|---|
| Load | Aggregate Report | `StatVisualizer` | Có p90, p95, p99 theo label, so thẳng với ngưỡng p95 |
| Stress | View Results Tree, chỉ hiện lỗi (`error_logging` = `true`) | `ViewResultsFullVisualizer` | Stress cần xem cách gãy: Đọc từng request lỗi. Chỉ giữ lỗi nên không tốn RAM như khi giữ mọi response |
| Spike | Response Time Graph | `RespTimeGraphVisualizer` | Thấy thời gian phản hồi theo thời gian: Đỉnh và đoạn hồi phục. Chưa chạy thử; bước `review` kiểm |
| Soak | Dùng plan Load (Aggregate Report) | | Quyết định câu 3 |

Chạy non-GUI thì listener không hiện gì; ảnh của listener chụp bằng cách mở plan trong GUI và nạp `.jtl` của lần chạy chính thức. HTML report (`-e -o`) có thêm biểu đồ theo thời gian cho mọi kịch bản.

## 8. Khóa tài khoản và reset

Hành vi: Theo mã, mỗi lần sai mật khẩu bộ đếm tăng 2, khóa khi từ 3 trở lên, tức sai lần thứ 2 là bị khóa, khóa 180 giây, trả 403 (`server.js:40-44`, `:54-63`). Theo FR-02: Tăng 1, khóa từ lần sai thứ 3, khóa 30 giây. Lệch đã có issue #90, #91.

Tránh khóa dưới tải:

- Mỗi vòng đăng ký một tài khoản mới và chỉ dùng tài khoản đó; không thread nào dùng chung tài khoản; không dùng 2 tài khoản seed.
- Chỉ gửi đúng mật khẩu đã đăng ký (cùng dòng CSV); không có bước sai mật khẩu.
- Đăng ký lỗi thì bỏ phần còn lại của vòng, không đăng nhập bằng tài khoản chưa tạo.
- Email không lặp trong một lần chạy. CSV Data Set của file chứa email đặt `Recycle on EOF` = `False` và `Stop thread on EOF` = `True`. Email lặp không gây khóa (cùng mật khẩu) nhưng login sẽ trả tài khoản của lần đăng ký trước (đặc điểm 2) và fail ở assertion `user.id`.
- Hệ quả của `Stop thread on EOF`: Hết dòng thì thread dừng, tải tụt dưới thiết kế mà không có lỗi nào. Số dòng của file chứa email phải lớn hơn số vòng lớn nhất của mọi kịch bản (khoảng 42.000 ở Soak 800 thread, mục 5) cộng phần dư. Khi phân tích kiểm cột `allThreads` của `.jtl` không tụt trước lúc kết thúc theo thiết kế.

Khóa vẫn có thể xảy ra nếu CSV sai mật khẩu, hoặc email trùng tài khoản của lần chạy trước có mật khẩu khác (khi quên restart).

Phát hiện trong `.jtl`: Bước 2 có `responseCode` 403 là bị khóa, 401 là sai thông tin. Khi tóm tắt lọc label `POST /api/login` theo `responseCode`.

Reset trước mỗi lần chạy chính thức:

1. Tắt backend (Ctrl+C), bật lại `node server.js`. DB seed lại, giỏ hàng trong RAM mất.
2. Kiểm backend sống: `GET http://localhost:3000/api/products` trả 5 sản phẩm.
3. Ghi giờ restart và cách reset vào `03_results.md`.

Mất khi reset: Tài khoản đã đăng ký, đơn hàng, giỏ hàng. Không ảnh hưởng vì mỗi vòng tự đăng ký tài khoản mới. Giữa chừng thấy 403 mà không muốn restart: Dùng lệnh SQL mở khóa ở WORKFLOW mục 3 (giữ dữ liệu).

## 9. Đo tài nguyên

| Theo dõi | Bằng gì | Khi nào |
|---|---|---|
| CPU, RAM của `node.exe` theo thời gian | `monitor_process.py --port 3000 --interval 5 --out results/<Kịch bản>/monitor.csv`, bật trước JMeter, dừng bằng Ctrl+C sau "end of run" | Mọi lần chạy chính thức |
| CPU toàn máy (JMeter tranh CPU với backend) | Cột `sys_cpu_pct` của `monitor.csv` | Như trên |
| Ảnh JMeter cùng Task Manager (tab Details, CPU, Memory của `node.exe` và `java.exe`) | Chụp màn hình | Load: Giữa pha giữ (khoảng phút 4). Stress: Cuối mỗi bậc, nhất là bậc gãy, và pha hồi phục. Spike: Trước đỉnh, giữa đỉnh (khoảng giây 210), sau hồi phục. Soak: Phút 3, 10, 17 |

Ảnh và `monitor.csv` để trong `results/<Kịch bản>/`.

## 10. Rủi ro làm lệch kết quả

- JMeter và backend chạy chung máy (`LAPTOP-HH13KAN9`, i7-12700H 14 nhân 20 luồng, RAM 15,7 GB). Ở Stress, JMeter với 1000 thread có thể dùng nhiều CPU hơn backend; tách bằng `sys_cpu_pct` và CPU của `java.exe`. Ghi vào phần giới hạn của report.
- RAM trống lúc đo (11:35) chỉ 1,2 GB, heap JMeter đặt sẵn 1 GB. Tắt trình duyệt và ứng dụng nặng trước lần chạy chính thức.
- Dữ liệu tăng trong lúc chạy: Bảng `users` không index thêm một dòng mỗi vòng; `userCarts` thêm một khóa mỗi vòng; bảng `orders` lớn dần. Login chậm dần có thể do dữ liệu chứ không chỉ do số thread: Khi phân tích Stress so p95 của login với p95 của `GET /api/products/:id` (không phụ thuộc cỡ bảng `users`).
- Ghi tuần tự trên một kết nối SQLite: Ở tải cao, ghi chờ nhau. Đây là hành vi cần đo.
- Cache: Đọc sản phẩm luôn trúng 5 dòng nên nhanh hơn thực tế. Bỏ phần ramp-up khi so ngưỡng.
- Hết dòng CSV làm thread dừng sớm (mục 8): Tải thực tế thấp hơn thiết kế mà không báo lỗi.
- Máy ngủ, đổi chế độ nguồn, Windows Update, phần mềm diệt virus quét `database.sqlite`: Cắm sạc, chế độ hiệu năng cao, tắt sleep trong lúc chạy.
- Hết cổng tạm phía JMeter trên Windows khi stress (`BindException`): Bật keep-alive; vẫn gặp thì tách thành lỗi phía client khi phân tích.
- Vòng dở dang khi thread group hết `duration` (GĐ-06).

## 11. Việc để bước sau

- `data`: Cột `name`, `email`, `password`, `view_id`, `buy_id`, `quantity`, `shipping_address`. Email duy nhất, số dòng đủ theo mục 8. Mật khẩu đạt FR-01 (8 ký tự trở lên, có chữ hoa, chữ thường, số, ký tự đặc biệt). `view_id`, `buy_id` trong 1 đến 5, có cả id chẵn và lẻ.
- `plan`: Header theo mục 1; body `price`, `total_amount` không ngoặc kép, tổng tính bằng phép nhân số nguyên; CSV chứa email đặt `Recycle on EOF` = `False`, `Stop thread on EOF` = `True`; HTTP Request Defaults có timeout kết nối và timeout response; `duration` theo cột "Duration JMeter".
- `review`: Kiểm cách gửi và so `price`, `total_amount` với id chẵn và lẻ; kiểm Response Time Graph đọc được `.jtl`.
- `run` (D2): Chạy GUI hay non-GUI, video quay cửa sổ nào.

## 12. Thay đổi so với bản AI

Thay đổi hình thức không ghi vào bảng: Bỏ các trích dẫn tới file nội bộ của skill; gộp phần giải thích khóa tài khoản ở mục 2 (đặc điểm 3) vào mục 8.

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
| Mục 1, bước 6 và 7 | Cột dữ liệu vào không ghi token, chỉ nhắc "cần token" trong cột oracle → Thêm cột Header, ghi `Authorization: Bearer ${token}` cho bước 3, 6, 7, 8 | Mơ hồ | Tương quan (token, id) | Giới hạn model: AI ghi header cho bước 3 và 8 nhưng với bước 6, 7 chỉ nhắc trong cột oracle, cách ghi không nhất quán giữa các bước | SV phát hiện khi đọc bản AI. Căn cứ: API spec mục 4 "Yêu cầu Header: `Authorization: Bearer <token>`" |
| ★ Mục 1, bước 1, 2, 6, 7; mục 2 đặc điểm 13 | Không ghi `Content-Type` → Mọi `POST` gửi `Content-Type: application/json` | Thiếu | Cấu hình JMeter | Đặc thù endpoint: Backend chỉ đọc body qua `bodyParser.json()`, body không có header này thì không được đọc. AI coi header là chi tiết của bước `plan` nên không ghi ở thiết kế | SV phát hiện khi đọc bản AI. AI kiểm lại khi SV hỏi: `server.js:12` |
| ★ Mục 1, bước 6, 7, 8 | Chỉ ghi "tổng tiền tính từ giá trị số của `price`, dù là chuỗi" → Body `"price": ${buy_price}` và `"total_amount": ${total_amount}` không ngoặc kép; tổng tính bằng phép nhân số nguyên; assertion bước 8 so chuỗi số nguyên; bước `review` kiểm với id chẵn và lẻ | Thiếu | Tương quan (token, id) | Đặc thù endpoint: Id chẵn trả `price` dạng chuỗi. AI thấy điểm này nhưng không ghi cách gửi và cách so, nên bước `plan` dễ gửi chuỗi hoặc so `5.6E7` với `56000000` và fail oan | SV phát hiện khi đọc bản AI, đề xuất ép kiểu hoặc dùng JSR223 Assertion. AI kiểm khi SV hỏi: JSON Extractor trả chuỗi không ngoặc kép nên không cần bước ép kiểu riêng; JSON Assertion so chuỗi số nguyên là đủ, không cần JSR223 (chưa chạy thử). Căn cứ: `server.js:162`; tích lớn nhất 135.000.000 |
| Mục 8, mục 11 | Để cách giữ email duy nhất cho bước `data` → CSV chứa email đặt `Recycle on EOF` = `False`, `Stop thread on EOF` = `True` | Thiếu | Dữ liệu / CSV | Giới hạn model: AI để cấu hình CSV cho bước sau mà không nêu hệ quả của email lặp (login trả tài khoản cũ, fail ở assertion `user.id`) | SV phát hiện khi đọc bản AI. Căn cứ: `database.js:53` (email không UNIQUE), `server.js:35` |
| Mục 8, mục 10 | Thêm hệ quả của `Stop thread on EOF`: Thread dừng khi hết dòng, tải tụt mà không báo lỗi; số dòng phải lớn hơn số vòng lớn nhất; kiểm `allThreads` khi phân tích | Thiếu | Dữ liệu / CSV | Giới hạn model: Cấu hình này tránh được email lặp nhưng sinh rủi ro mới, AI chỉ thấy khi rà lại ý của SV | AI chỉ ra khi SV hỏi. Căn cứ: Ước lượng số vòng ở mục 5 |
| Mục 5, Spike | "Đỉnh 60 giây (giây 180 tới 250)" → "Đỉnh ramp-up 10 giây + giữ 60 giây (giây 180 tới 250)" | Mơ hồ | Thread / thời lượng | Giới hạn model: Ghi thời gian giữ nhưng mốc giây lại gồm cả ramp-up | SV phát hiện khi đọc bản AI. Căn cứ: 180 + 10 + 60 = 250; 480 − 250 = 230 giây hồi phục |
| Mục 5, Spike | "Giữ nền 480 giây" → Nền ramp-up 60 giây, giữ 420 giây, tổng 480 giây | Sai | Thread / thời lượng | Giới hạn model: Lẫn `duration` của thread group (gồm ramp-up) với thời gian giữ | AI chỉ ra khi kiểm ý của SV về mốc Spike. Căn cứ: Cột Tổng của bản AI là 8 phút, số mẫu bản AI đã tính với 420 giây giữ |
| Mục 5, Stress | "Giữ 120 giây mỗi bậc" → "Mỗi bậc 120 giây tính cả ramp-up"; mọi bậc và nhóm hồi phục chỉ giữ đủ tải 90 giây (bậc 1000 thread: Giây 510 tới 600); đọc điểm gãy trên 90 giây đủ tải; số mẫu ước tính 164.000 → 157.000, `.jtl` 41 → 39 MB | Sai | Thread / thời lượng | Giới hạn model: Lẫn `duration` (gồm ramp-up) với thời gian giữ, giống lỗi ở Spike; số mẫu cũng tính như thể mỗi mức giữ trọn 120 giây | SV phát hiện khi đọc bản AI (chỉ ra cho bậc 1000 thread). AI kiểm khi SV hỏi: Mọi bậc đều vậy, vì `delay` cách nhau 120 giây và ramp-up 30 giây. Căn cứ: 480 + 30 = 510, các bậc cùng kết thúc ở giây 600; số mẫu = 0,44 × (360.000 − 5 × 200 × 30 / 2 + 100 × 120 − 100 × 30 / 2) thread-giây |
| Mục 5 | Thêm cột "Duration JMeter" (Load 420, Soak 1020, Spike nền 480 và đỉnh 70, Stress từng bậc) và ghi `duration` gồm cả ramp-up | Thiếu | Cấu hình JMeter | Giới hạn model: Bản AI chỉ ghi ramp-up và thời gian giữ, bước `plan` dễ đặt `duration` = thời gian giữ và làm mất phần giữ | AI chỉ ra khi kiểm ý của SV về mốc Spike |
| Mục 5, Soak | Cỡ `.jtl` "10 đến 42 MB" (tính ở 400 thread) → Tới khoảng 85 MB ở 800 thread; giới hạn khoảng 900 thread để dưới 100 MB, vượt thì giữ 10 phút | Sai | Thread / thời lượng | Giới hạn model: AI ước lượng Soak ở 400 thread trong khi mức Soak đã chốt là 80% bậc Stress cao nhất, có thể tới 800 thread | AI chỉ ra khi tính số dòng CSV cho ý của SV về `Stop thread on EOF`. Căn cứ: 0,44 × 800 × (60 + 900) giây (ramp-up 120 giây tính nửa) khoảng 338.000 mẫu × 250 byte |
