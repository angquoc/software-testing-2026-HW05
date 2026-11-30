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

Cập nhật 2026-12-01: `users.csv` tăng lên 200.000 dòng (50.000 dòng đầu không đổi), thêm `users_recovery.csv` 20.000 dòng cho nhóm Recovery của plan Stress, và trong plan Stress `users.csv` đặt ở 5 thread group của các bậc thay vì cấp Test Plan. Lý do và bằng chứng ở mục Stress, bảng "Thay đổi so với bản AI".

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

## Load

- Bản AI: `design/ai_raw/plan_load.md` (2026-11-30 13:50), commit `dc29d01`
- Plan sau review: `test-plans/23120061_Load_20261130.jmx`
- Cập nhật: 2026-11-30 14:08
- Chạy thử: AI chạy theo yêu cầu của SV, non-GUI từ thư mục gốc dự án, ghi vào `_try/load/` (bị `.gitignore` chặn); backend `localhost:3000`

### Quyết định đã chốt

| Mã | Chọn | Nội dung |
|---|---|---|
| Transaction Controller (hỏi trước khi viết) | b | Một `TX W3 customer journey` bao cả 8 request, `includeTimers` = `false`, `parent` = `false` |
| CH-plan-load-01 | a | Kiểm `name` = `${name}` ở `GET /api/users/me` |
| Đề xuất sau chạy thử 2 | Đồng ý | Gộp kiểm tra body của mỗi request vào một JSR223 Assertion |

### Các lần chạy thử

| Lần | Backend trước khi chạy | Tham số | Kết quả | Dùng để |
|---|---|---|---|---|
| 1 | Vừa bật (DB seed lại) | 2 thread, ramp-up 2, duration 60 | 50 request, 0 lỗi; 5 dòng TX | Plan bản AI chạy được; kiểm CSV, kiểu số, UTF-8 |
| 2 | Không restart (cố ý) | 2 thread, duration 30 | 34 request, 7 lỗi ở `POST /api/login`; `failureMessage` trống | Kiểm assertion có bắt lỗi email trùng không |
| Gỡ lỗi | Không restart | 1 thread, duration 4, `.jtl` dạng XML có `assertion_results=all` | Assertion `User id matches registered id` báo "expected to be '21', but found '3'"; các JSON Assertion qua có message `""` | Tìm vì sao `failureMessage` trống |
| 3 | Restart | 2 thread, ramp-up 2, duration 60 | 55 request, 0 lỗi; 6 dòng TX; `jmeter.log` không có lỗi | Plan sau sửa; assertion `name` tiếng Việt qua 8/8 |
| 4 | Không restart (cố ý) | 2 thread, duration 20 | 25 request, 8 lỗi ở `POST /api/login`, `failureMessage` = `user.id=3 expected 11`, ... | Xác nhận `failureMessage` ghi đúng lý do sau sửa |

Kiểm sau lần 1 (đọc `database.sqlite` chế độ chỉ đọc):

- `jmeter.log` không có `FileNotFoundException`; mẫu đầu dùng `w3u000001@example.test`.
- `name` và `shipping_address` (có dấu phẩy) lưu đúng tiếng Việt.
- 6 đơn có `total_amount` kiểu `integer`, đúng giá × số lượng, kể cả đơn mua id 4 (6.000.000 × 3 = 18.000.000) và id 2 (28.000.000 × 2 = 56.000.000), là hai id trả `price` dạng chuỗi.
- RPS 0,85 với 2 thread, tức 0,43 mỗi thread (ước tính ở `01_workload.md` mục 5: 0,44).

Giả định của bản AI sau chạy thử:

| Giả định | Kết quả | Bằng chứng |
|---|---|---|
| GĐ-01: Dòng TX vẫn được ghi khi một bước lỗi (`startnextloop`) và khi hết `duration` giữa vòng | Đúng một nửa. Bước lỗi: Có dòng TX `success` = `false`, `responseMessage` "number of failing samples : 1". Hết `duration` giữa vòng: Không có dòng TX nào | Lần 2, 4: Mỗi login lỗi có một dòng TX lỗi. Lần 1: 7 lần đăng ký, 5 dòng TX; 2 vòng cuối bị cắt không có dòng TX |
| GĐ-02: JSON Assertion so trường số bằng dạng chuỗi | Đúng | Lần 1: Assertion `user.id`, `$.id`, `total_amount` qua |
| GĐ-03: `__jexl3` trả số nguyên, lưu biến `total_amount` | Đúng | Lần 1: `total_amount` trong DB là `integer`; assertion bước 8 qua |
| GĐ-04: `price` dạng chuỗi gửi đi thành số | Đúng | Lần 1: Đơn mua id 2, id 4 đúng tổng |
| GĐ-05: CSV đọc dòng mới mỗi vòng, kể cả trong Transaction Controller | Đúng | Lần 1: Email `w3u000001` tới `w3u000007` theo thứ tự đăng ký |

### Ghi chú cho bước `run` và phân tích

- Dòng TX đếm 14 mẫu con: 8 request và 6 Flow Control Action của think-time. Thời gian của TX không gồm thời gian nghỉ (lần 3: Trung bình 117,7 ms).
- Số dòng TX ít hơn số lần đăng ký, vì vòng bị cắt khi hết `duration` không sinh dòng TX. Tỉ lệ lỗi của hành trình tính trên các dòng TX có trong `.jtl`.
- Dòng TX lỗi không có `failureMessage`; lý do nằm ở dòng request lỗi đứng ngay trước trong cùng thread.
- `failureMessage` chứa id cụ thể (`user.id=3 expected 11`), nên bảng lỗi của `summarize_jtl.py` tách mỗi giá trị thành một dòng. Khi tải lớn có nhiều lỗi thì gom theo phần đầu message (ví dụ `user.id=`).
- Trước mỗi lần chạy (thử hay chính thức) phải restart backend (CH-data-01): Lần 2 và 4 cho thấy không restart thì mọi login của email đã có đều fail.

### Thay đổi so với bản AI

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
| ★ Cả 8 request | 13 JSON Assertion (mỗi trường một assertion) → mỗi request một JSR223 Assertion (Groovy) kiểm cùng các trường, chỉ đặt message khi fail, báo riêng trường hợp body không phải JSON. Response Assertion mã 200 giữ nguyên, đứng trước | Sai | Assertion yếu / thiếu | Giới hạn model: AI không biết JMeter chỉ ghi vào `.jtl` message khác `null` đầu tiên của các assertion (`SampleResult.getFirstAssertionFailureMessage`), không xét assertion đó qua hay fail. JSON Assertion khi qua để lại message `""`, nên che message của assertion fail đứng sau: `.jtl` có `success` = `false` mà `failureMessage` trống | AI phát hiện khi chạy thử theo yêu cầu của SV (lần 2: 7 login lỗi, `failureMessage` trống). Xác nhận bằng `.jtl` XML của lần gỡ lỗi và `javap -c` trên `ApacheJMeter_core.jar`. Sau sửa, lần 4: `failureMessage` = `user.id=3 expected 11` |
| `GET /api/users/me` | Thêm kiểm `name` = `${name}` | Quyết định của SV | Assertion yếu / thiếu | | CH-plan-load-01a. AI đề xuất để kiểm UTF-8 ở mọi vòng (FR-04 có trường Họ Tên). Lần 3: Qua 8/8 với tên tiếng Việt có dấu |

## Stress

Trạng thái: Sinh viên đã chốt (01/12/2026) sau khi sửa plan và dữ liệu vì lần chạy chính thức hỏng lúc 01:39 (mục "Lần chạy chính thức hỏng" bên dưới). Lần chốt trước (giữ nguyên plan như bản AI) không còn hiệu lực.

- Bản AI: `design/ai_raw/plan_stress.md` (2026-11-30 23:37), commit `780f47d`
- Plan: `test-plans/23120061_Stress_20261130.jmx`
- Cập nhật: 2026-12-01 02:01
- Chạy thử: AI chạy theo yêu cầu của SV, non-GUI từ thư mục gốc dự án, ghi vào `_try/stress/`; backend `localhost:3000` vừa bật lại (DB seed lại: 2 tài khoản, 0 đơn)
- Kiểm tĩnh: `check_jmx.py check` (bản đã sửa ở commit `36edfb8`, lần theo Module Controller) cho 0 ERROR, 0 WARN; Module Controller trỏ tới `W3 customer journey (fragment)`

### Quyết định đã chốt

| Mã | Chọn | Nội dung |
|---|---|---|
| Hỏi trước khi viết, câu 1 | b | Workflow đặt trong Test Fragment, 6 thread group gọi bằng Module Controller |
| Hỏi trước khi viết, câu 2 | Mang hết | Giữ mọi sửa của plan Load (JSR223 Assertion mỗi request, kiểm `name`) |
| Tải của lần chạy chính thức | `-Jstep_threads=400` | 5 bậc 400 / 800 / 1200 / 1600 / 2000 thread để tìm được điểm gãy thực sự (lần Load: 100 thread chỉ dùng tối đa 5,6% một lõi CPU, `03_results.md`). Theo `01_workload.md` mục 5, tăng tải bằng `-J` không phải sửa plan. Ước tính khi chưa quá tải: Khoảng 308.000 mẫu, khoảng 38.500 vòng (dưới 50.000 dòng `users.csv`), `.jtl` khoảng 45 MB |
| Sửa sau lần chạy chính thức hỏng (01:39) | Đồng ý cả 4 ý | 1. Recovery dùng file tài khoản riêng `users_recovery.csv` (email `w3r...`) sinh bằng `gen_data.py`. 2. `users.csv` chuyển từ cấp Test Plan xuống 5 thread group của các bậc, vẫn `shareMode.all` để dùng chung một con trỏ. 3. `users.csv` tăng lên 200.000 dòng. 4. Chạy thử lại kiểu lần kiểm heap (`step_threads=400`, `step_len=3`), kiểm Recovery có mẫu |
| Kiểm heap trước khi chạy chính thức | Chạy thử `step_threads=400`, `step_len=3` | Xác nhận JMeter heap 1 GB không bị `OutOfMemoryError` ở 2000 thread (GĐ-06). Lệnh đề xuất của AI: `jmeter -n -t test-plans/23120061_Stress_20261130.jmx -Jstep_threads=400 -Jstep_len=3 -Jstep_rampup=1 -Jrecovery_rampup=1 -Jrecovery_gap=2 -Jrecovery_duration=5 -l _try/stress/heap.jtl -j _try/stress/heap.log`; thêm `-Jstep_rampup=1` vì ramp-up mặc định 30 giây dài hơn mỗi bậc 3 giây, nhiều thread sẽ không kịp khởi động. Restart backend sau lần chạy thử này, trước lần chính thức |

### Lần chạy thử

| Lần | Tham số | Kết quả |
|---|---|---|
| 1 | `-Jstep_threads=2 -Jstep_rampup=2 -Jstep_len=10 -Jrecovery_threads=2 -Jrecovery_rampup=2 -Jrecovery_gap=5 -Jrecovery_duration=10` | 150 request, 0 lỗi, 64,8 giây; `jmeter.log` không có ERROR, WARN hay Exception |
| Kiểm heap (2026-12-01 01:01) | Lệnh đề xuất ở bảng Quyết định, thêm `JVM_ARGS="-Xlog:gc:file=_try/stress/heap_gc.log"`; backend vừa bật lại | 8.263 request trong 25 giây, đã khởi động đủ 2.000 thread của 5 bậc (`Thread started` trong `heap.log`) nhưng cùng lúc chạy tối đa 1.532 thread (cột `allThreads`): Mỗi nhóm bắt đầu chậm hơn nhóm trước khoảng 0,5 giây nên các bậc 3 giây không chồng hết lên nhau. Không có `OutOfMemoryError` trong `heap.log`; log GC: 20 lần dọn rác (`GC(0)` tới `GC(19)`), heap cao nhất 623 MB trước khi dọn trên giới hạn 1.024 MB. 77 lỗi, đều ở `POST /api/register`, đều là `Non HTTP response code: org.apache.http.conn.HttpHostConnectException` ("Connection refused"), đều thuộc `Stress step 1` và trong 0,88 giây đầu, khi 400 thread mở kết nối gần như cùng lúc (`step_rampup=1`); sau đó 0 lỗi. CPU của `node.exe` cao nhất 79,9% một lõi (`monitor_process.py`, đo mỗi 2 giây) |
| 2, sau khi sửa CSV (2026-12-01 02:00) | Như lần kiểm heap, không có `JVM_ARGS`; backend vừa bật lại; plan đã sửa, `users.csv` 200.000 dòng, `users_recovery.csv` 20.000 dòng | 8.698 dòng, 0 lỗi, không có "End of file" trong `try2.log`; tối đa 1.586 thread cùng lúc. Recovery có 321 dòng từ giây 17,6 tới 22,6 (thiết kế: `delay` 17, duration 5), 100 lần đăng ký. DB sau chạy: 2.000 email `w3u000001` tới `w3u002000` liền nhau, không trùng (5 bậc dùng chung một con trỏ); 100 email `w3r000001` tới `w3r000100`; 0 dòng có email là `email` (dòng tiêu đề không bị đọc như dữ liệu). Không có dòng TX vì mỗi bậc 3 giây ngắn hơn một vòng |

### Lần chạy chính thức hỏng (2026-12-01 01:39)

Chạy với `-Jstep_threads=400`, plan bản AI. Kết quả đã được dời (phiên điều phối dời, sinh viên cho phép; không sửa nội dung) sang `results/Stress_failed_run1/` để `results/Stress/` trống cho lần chạy lại. Số liệu đọc từ `23120061_Stress_20261130.jtl` và `jmeter.log`:

- Mẫu đầu 01:39:57, mẫu cuối kết thúc 01:49:57 (600,7 giây). Nhóm Recovery có 0 dòng.
- Tới giây 570 (bậc 2.000 thread) không có lỗi đăng ký nào; đã dùng khoảng 30.700 dòng `users.csv` (30.710 lần `POST /api/register`).
- Giây 570 tới 580: 14.978 lần `POST /api/register`, 14.027 lần lỗi `HttpHostConnectException` ("Connection refused"), tức khoảng 1.500 dòng mỗi giây. Request lỗi bỏ phần còn lại của vòng, kể cả think-time (`startnextloop`), nên thread quay vòng gần như liên tục.
- `jmeter.log` dòng 2149 trở đi, lúc 01:49:38: "End of file:../data/users.csv detected for CSV DataSet:users.csv configured with stopThread:true, recycle:false"; thread của cả 5 bậc dừng. Recovery dùng cùng file ở cấp Test Plan nên cũng không chạy được.
- Lần này đã chạm điểm gãy (từ chối kết nối ở 2.000 thread) nhưng không đo được hồi phục, nên phải chạy lại sau khi sửa.

Thời điểm theo thread group (giây tính từ mẫu đầu tiên, đọc từ `_try/stress/try1.jtl`):

| Thread group | Thiết kế (`delay` đến hết `duration`) | Mẫu đầu | Mẫu cuối kết thúc | Số mẫu (gồm dòng TX) |
|---|---|---|---|---|
| Stress step 1 | 0 đến 50 | 0,0 | 48,6 | 46 |
| Stress step 2 | 10 đến 50 | 9,9 | 48,3 | 44 |
| Stress step 3 | 20 đến 50 | 19,9 | 49,2 | 28 |
| Stress step 4 | 30 đến 50 | 29,9 | 49,6 | 24 |
| Stress step 5 | 40 đến 50 | 39,9 | 49,6 | 10 |
| Recovery | 55 đến 65 | 54,9 | 64,8 | 10 |

Giả định của bản AI sau chạy thử:

| Giả định | Kết quả | Bằng chứng |
|---|---|---|
| GĐ-01: Module Controller tìm được Test Fragment theo đường dẫn tên | Đúng | Cả 6 thread group đều có mẫu; `jmeter.log` không báo lỗi |
| GĐ-02: Test Fragment không tự chạy | Đúng | Mọi dòng trong `.jtl` thuộc một trong 6 thread group |
| GĐ-03: `__jexl3` lồng `__P` trong `delay`, `duration` tính đúng | Đúng | Bảng thời điểm ở trên: Mẫu đầu đúng `delay`, mọi bậc dừng trước giây 50, Recovery từ 54,9 tới 64,8 |
| GĐ-04: Khối TX chạy như ở plan Load | Đúng | 0 lỗi ở cả 8 label; 12 dòng TX, 0 lỗi |
| GĐ-05: CSV dùng chung cho 6 nhóm, email không lặp | Đúng về kỹ thuật, nhưng chính cách dùng chung này làm hỏng lần chạy chính thức (bảng thay đổi) | DB sau chạy thử 1: 24 tài khoản `w3u000001` tới `w3u000024`, 24 email khác nhau, bằng số lần `POST /api/register` |
| GĐ-06: 1000 thread nằm trong heap 1 GB | Đúng, kiểm tới 1.532 thread chạy cùng lúc (2.000 thread đã tạo) | Lần kiểm heap: Heap cao nhất 623 MB trên 1.024 MB, không có `OutOfMemoryError`. Lần chính thức mỗi bậc 120 giây nên sẽ có đủ 2.000 thread cùng lúc; xem lại `jmeter.log` sau khi chạy |

### Ghi chú cho bước `run` và phân tích

- Thread của các bậc dừng sớm hơn mốc `duration` vài giây (bậc 1: Mẫu cuối kết thúc ở 48,6 so với 50): Hết thời gian trong lúc đang nghỉ think-time thì thread dừng luôn. Ở lần chính thức, các khoảng 30 giây cuối của bậc 5 có thể ít mẫu hơn các khoảng trước.
- Số dòng TX (12) bằng một nửa số lần đăng ký (24) vì mỗi bậc chạy thử chỉ 10 giây, ngắn hơn một vòng (khoảng 18 giây). Ở lần chính thức, mỗi thread chỉ mất một vòng dở dang khi hết `duration`.
- Cột `threadName` có tiền tố `Stress step 1` tới `Stress step 5`, `Recovery`: Dùng để tách mẫu theo bậc khi tìm điểm gãy.
- Lỗi "Connection refused" ở lần kiểm heap là lỗi kết nối, không có response từ backend. Chỉ xảy ra khi 400 thread mở kết nối trong khoảng 1 giây; lần chính thức ramp-up 30 giây (khoảng 13 thread mỗi giây) nên không chắc gặp lại. Giả thuyết: Hàng đợi kết nối đang chờ của backend bị đầy; chưa có bằng chứng. Spike dồn 500 thread trong 10 giây (50 thread mỗi giây), nên cần để ý loại lỗi này khi phân tích Spike.

### Thay đổi so với bản AI

Chạy thử 1 và lần kiểm heap không cho thấy lỗi nào; lỗi chỉ lộ ra ở lần chạy chính thức 01:39. Sau khi sửa, `check_jmx.py check` cho 0 ERROR, 0 WARN.

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
| ★ CSV Data Set của plan Stress | `users.csv` ở cấp Test Plan, dùng chung cho 5 bậc và Recovery → `users.csv` đặt trong từng thread group của 5 bậc (vẫn `shareMode.all`, chung một con trỏ); Recovery đọc `users_recovery.csv` riêng | Sai | Dữ liệu / CSV | Giới hạn model: AI giữ cách đặt CSV của plan Load (một thread group) mà không xét Recovery chạy sau cùng và dùng cùng file: Hết file ở các bậc thì Recovery không còn dòng. Chạy thử 1 và lần kiểm heap quá ngắn để hết file nên bước `review` cũng không thấy | SV phát hiện sau lần chạy chính thức 01:39 (Recovery 0 dòng). AI kiểm lại: `jmeter.log` báo "End of file:../data/users.csv" lúc 01:49:38, `.jtl` không có dòng `Recovery`. Sau sửa, chạy thử 2: Recovery 321 dòng, 100 email `w3r...` |
| ★ `data/users.csv`, `data/gen_data.py` | `users.csv` 50.000 → 200.000 dòng (50.000 dòng đầu và `products.csv` giữ nguyên MD5, nên lần Load chính thức vẫn tái lập được); thêm `users_recovery.csv` 20.000 dòng, email `w3r000001` tới `w3r020000` | Thiếu | Dữ liệu / CSV | Giới hạn model: AI tính số dòng theo tốc độ khi không có lỗi (khoảng 38.500 vòng ở `step_threads=400`). Không tính rằng khi backend từ chối kết nối, request lỗi bỏ cả phần còn lại của vòng và think-time nên thread quay vòng rất nhanh. Lần kiểm heap đã thấy "Connection refused" nhưng AI không nối lỗi này với số dòng CSV | SV phát hiện sau lần chạy chính thức 01:39. Căn cứ: `.jtl` giây 570 tới 580 có 14.978 lần đăng ký, 14.027 lỗi (khoảng 1.500 dòng mỗi giây); tới giây 570 mới dùng khoảng 30.700 dòng. 200.000 dòng đủ cho khoảng 110 giây toàn lỗi ở tốc độ đó, ngoài phần dùng khi không lỗi |

## Spike

Trạng thái: Sinh viên đã chốt (01/12/2026): Giữ nguyên plan như bản AI, không sửa.

- Bản AI: `design/ai_raw/plan_spike.md` (2026-12-01 02:55), commit `1f18cb9`; dữ liệu `users_spike.csv` commit `0b92399`
- Plan: `test-plans/23120061_Spike_20261201.jmx`
- Cập nhật: 2026-12-01 03:01
- Chạy thử: AI chạy theo yêu cầu của SV, non-GUI từ thư mục gốc dự án, ghi vào `_try/spike/`. Trước khi chạy, AI tắt backend còn chạy từ lần Stress chính thức (PID 20916, bật lúc 02:14:46) và bật lại backend mới (DB seed lại)
- Kiểm tĩnh: `check_jmx.py check` cả 3 plan cho 0 ERROR, 0 WARN; listener không trùng loại (Aggregate Report, View Results Tree, Response Time Graph)

### Quyết định đã chốt

| Mã | Chọn | Nội dung |
|---|---|---|
| Hỏi trước khi viết, câu 1 | c | Nhóm đỉnh 1950 thread (tổng 2000 ở đỉnh), vượt điểm gãy 1600 thread của Stress, là mặc định của `spike_threads` |
| Hỏi trước khi viết, câu 2 | a | Nhóm nền đọc `users.csv`, nhóm đỉnh đọc `users_spike.csv` (150.000 dòng, email `w3s...`); mỗi CSV đặt trong thread group của nó |
| Hỏi trước khi viết, câu 3 | Mang hết | Sinh từ plan Stress đã review: Test Fragment, Module Controller, JSR223 Assertion, kiểm `name` |

### Lần chạy thử

| Lần | Tham số | Kết quả |
|---|---|---|
| 1 | `-Jbase_threads=2 -Jbase_rampup=2 -Jbase_duration=40 -Jspike_threads=4 -Jspike_rampup=1 -Jspike_duration=10 -Jspike_at=15` | 58 request, 0 lỗi; `try1.log` không có ERROR, Exception hay "End of file" |

Thời điểm theo thread group (giây tính từ mẫu đầu tiên, đọc từ `_try/spike/try1.jtl`):

| Thread group | Thiết kế (`delay` đến hết `duration`) | Mẫu đầu | Mẫu cuối kết thúc | Số mẫu (gồm dòng TX) | Dòng TX |
|---|---|---|---|---|---|
| Spike base | 0 đến 40 | 0,0 | 38,4 | 43 | 4 |
| Spike peak | 15 đến 25 | 15,0 | 24,7 | 19 | 0 |

Giả định của bản AI sau chạy thử:

| Giả định | Kết quả | Bằng chứng |
|---|---|---|
| GĐ-01: Response Time Graph vẽ được khi nạp `.jtl` | Đúng | Plan nạp được ở non-GUI, `try1.log` không báo lỗi. SV mở plan trong GUI, nạp `_try/spike/try1.jtl` vào Response Time Graph: Biểu đồ tự vẽ đủ đường thời gian phản hồi của cả 8 label |
| GĐ-02: Mỗi nhóm đọc CSV riêng | Đúng | DB sau chạy thử: 6 email `w3u000001` tới `w3u000006` (nền), 4 email `w3s000001` tới `w3s000004` (đỉnh), không trùng; 0 dòng có email là `email` |
| GĐ-03: 2000 thread trong heap 1 GB | Đúng (từ Stress) | Lần Stress chính thức chạy 2000 thread cùng lúc, `jmeter.log` không có `OutOfMemoryError` |
| GĐ-04: Đỉnh có thể gặp "Connection refused" | Chưa kiểm | Chạy thử chỉ 4 thread ở đỉnh; xem ở lần chính thức |
| GĐ-05: Nhóm đỉnh dừng đúng giờ, nhóm nền chạy tiếp | Đúng | Bảng thời điểm: Nhóm đỉnh 15,0 tới 24,7; nhóm nền có mẫu tới 38,4 |

### Ghi chú cho bước `run` và phân tích

- Nhóm đỉnh không có dòng TX nào trong chạy thử vì đỉnh 10 giây ngắn hơn một vòng (khoảng 18 giây). Ở lần chính thức đỉnh dài 70 giây, mỗi thread hoàn tất được khoảng 3 vòng nếu chưa quá tải.
- Label có trên 20.000 mẫu thì percentile của HTML report chỉ tính trên 20.000 mẫu cuối (`03_results.md` mục Stress); lấy số từ `summarize_jtl.py`.
- Cột `threadName` có tiền tố `Spike base` và `Spike peak`: Dùng để tách tải nền khỏi tải đỉnh khi so p95 trước, trong và sau đỉnh.

### Thay đổi so với bản AI

Chạy thử và kiểm Response Time Graph trong GUI không cho thấy lỗi nào của plan; AI đề xuất không sửa, sinh viên chốt không sửa. Plan giống bản AI (`check_jmx.py same design/ai_raw/plan_spike.md`).

| Vị trí | Thay đổi | Loại | Nhóm lỗi | Vì sao AI sai / bỏ sót | Lý do hoặc căn cứ |
|---|---|---|---|---|---|
