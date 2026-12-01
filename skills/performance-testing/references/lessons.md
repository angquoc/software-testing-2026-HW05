# Checklist tự kiểm và bài học

Đi qua checklist của bước trước khi giao. Mục "Rút từ lần làm thật" ghi điều đã gặp thật (kèm ngày, lần làm). Các mục khác là kinh nghiệm chung về JMeter, **chưa** kiểm chứng trên hệ thống đang test, trừ chỗ ghi "đã chạy thử".

## Checklist theo bước

### `workload`

- [ ] Mỗi request có nhóm endpoint; workflow phủ đủ các nhóm dự án yêu cầu; có câu giải thích mỗi bước phủ nhóm nào.
- [ ] Mỗi đặc điểm hệ thống có nguồn (file:dòng hoặc mục đặc tả), không suy đoán.
- [ ] Có hệ quả của khóa tài khoản cho thiết kế (tài khoản mỗi thread, không sai mật khẩu trong vòng lặp) và cách reset.
- [ ] Tham số mỗi kịch bản có lý do; ramp-up của Load đủ dài để không thành spike; spike có ramp-up rất ngắn; stress vượt tải của load.
- [ ] Think-time có giá trị và chỗ đặt; tính RPS ước tính từ thread, thời gian phản hồi và think-time.
- [ ] Ước lượng số mẫu và cỡ `.jtl` của từng kịch bản, so với giới hạn nộp bài.
- [ ] Ngưỡng có căn cứ; ngưỡng tự đề xuất có câu hỏi mở.
- [ ] Listener của các plan khác loại nhau.
- [ ] Ghi rủi ro chạy chung máy và dữ liệu tích lũy trong lúc chạy.
- [ ] Mỗi request ghi đủ header cần gửi (token, `Content-Type` của body), không để bước `plan` tự đoán.
- [ ] Bảng tham số tách ramp-up, thời gian giữ đủ tải và giá trị `duration` đặt vào plan; mốc giây của từng pha cộng lại khớp tổng.

### `data`

- [ ] Số dòng đủ cho kịch bản lớn nhất, hoặc `recycle` có chủ đích và không làm hỏng dữ liệu duy nhất.
- [ ] Dòng tiêu đề khớp `variableNames` / `ignoreFirstLine`.
- [ ] Giá trị duy nhất không trùng giữa các thread và giữa các lần chạy (nếu dữ liệu không reset).
- [ ] Không dữ liệu của người thật, môi trường thật.
- [ ] Giá trị hợp lệ theo đặc tả (id có thật sau khi seed, định dạng email, độ dài).

### `plan`

- [ ] `check_jmx.py check` không ERROR; WARN còn lại có giải thích.
- [ ] Tên file và `testname` của TestPlan đúng quy ước, ngày lấy từ shell.
- [ ] Mỗi request có assertion theo đặc tả; request ghi dữ liệu kiểm dữ liệu trả về.
- [ ] Request có từ 2 assertion body trở lên thì gom vào một JSR223 Assertion (JSON Assertion qua che message của assertion fail sau nó).
- [ ] Extractor có giá trị mặc định dễ nhận ra; request phụ thuộc có `startnextloop` hoặc assertion bắt giá trị mặc định.
- [ ] Think-time đặt đúng chỗ (không nghỉ trước mọi request ngoài ý muốn).
- [ ] Biến CSV và token cùng một tài khoản trong mọi vòng.
- [ ] Nhiều thread group chạy song song thì `serialize_threadgroups` = `false`.
- [ ] Label không chứa giá trị biến.
- [ ] Plan kịch bản sau giữ nguyên workflow và sửa đã review của plan trước.

### `review`

- [ ] Bản AI đã commit trước khi sửa.
- [ ] Chạy thử ghi ra thư mục tạm, không vào `<results>`.
- [ ] Mỗi thay đổi có dòng trong bảng, có ai phát hiện và bằng chứng.
- [ ] Lỗi do hệ thống sai đặc tả được giữ và chuyển sang `bugs`, không nới assertion.

### `run`

- [ ] Checklist trước khi chạy đã được sinh viên xác nhận, bước reset đã ghi.
- [ ] Số liệu trong `03_results.md` dán từ script, có lệnh; đối chiếu `statistics.json` khớp.
- [ ] Nhận xét chỉ dựa trên số đã in; nguyên nhân chưa có bằng chứng ghi là giả thuyết.
- [ ] Ngưỡng endurance có số, khoảng thời gian, lệnh tính.

### `analyze`

- [ ] Không đọc nguồn bị cấm ở bước này.
- [ ] Mỗi con số có nguồn và cách tính.

### `verify`

- [ ] Mọi con số của bản AI có mã `S-nn` và kết luận.
- [ ] Số sai có giá trị đúng, lệnh tính, vì sao AI sai.
- [ ] Mỗi đề xuất tối ưu có kết luận và căn cứ kiểm được.

### `bugs`

- [ ] Đã tìm issue cũ trước khi đề xuất tạo mới.
- [ ] Nội dung có tên plan, số thread, tên `.jtl`, số liệu.
- [ ] Không đăng khi chưa được cho phép.

## Lỗi JMeter hay gặp

- Timer ở cấp thread group chạy trước **mọi** request trong phạm vi (quy tắc phạm vi của timer trong JMeter; chưa chạy thử riêng; xem `jmeter-patterns.md` mục 7).
- `-o` trỏ vào thư mục đã có file: JMeter không tạo HTML report.
- CSV có dòng tiêu đề mà ghi `variableNames` và không bật `ignoreFirstLine`: Dòng tiêu đề thành một lượt dữ liệu.
- Extractor không tìm thấy: Biến giữ giá trị mặc định hoặc giá trị của vòng trước, request sau vẫn chạy và có thể "qua" nếu assertion yếu.
- Duration Assertion làm request chậm thành lỗi: Error % tăng mà không có lỗi chức năng nào.
- Khi stress trên Windows, lỗi `Non HTTP response code: java.net.BindException` hoặc `SocketException` có thể do hết cổng tạm phía máy chạy JMeter chứ không phải do hệ thống: Xem `use_keepalive`, tách lỗi phía client khỏi lỗi phía server khi phân tích (chưa gặp thật).
- View Results Tree bật trong lúc chạy tải làm JMeter tốn RAM và chậm, kết quả lệch.

## Rút từ lần làm thật

- 29/11/2026, khi viết skill (plan thử trên EShop backend `localhost:3000`, JMeter 5.6.3):
  - Các đoạn XML ở `jmeter-patterns.md` chạy được: setUp Thread Group, CSV Data Set đọc tên biến từ dòng đầu, POST JSON thô, JSON Extractor lấy token, Header Manager gửi Bearer, Response Assertion, JSON Assertion, Duration Assertion, Uniform Random Timer, Flow Control Action, Transaction Controller, Summary Report, scheduler có `delay`, thuộc tính `__P` ghi đè bằng `-J`.
  - `serialize_threadgroups` = `true` làm nhóm spike chờ nhóm nền chạy xong (spike lệch 10 giây so với thiết kế). Đổi `false` thì spike đúng giây thứ 4.
  - CSV đọc dòng mới ở mỗi vòng lặp; request trong Once Only Controller chỉ chạy ở vòng 1.
  - HTML report không cộng dòng mẫu cha của Transaction Controller vào Total. `summarize_jtl.py` (percentile cách "weibull" của numpy) khớp `statistics.json` ở mọi label và Total.
  - JMeter mất khoảng 10 giây từ lúc gọi lệnh tới mẫu đầu tiên; `monitor_process.py --duration 12` bật cùng lúc đã dừng trước khi test chạy.
- 30/11/2026, bước `workload` của workflow W3 (EShop), SV review bản AI:
  - Bản AI ghi thời gian giữ nhưng mốc giây và tổng thời lượng lại gồm cả ramp-up (Spike: Giữ nền 480 giây trong khi tổng 8 phút; Stress: "giữ 120 giây mỗi bậc" trong khi mỗi bậc chỉ đủ tải 90 giây). `ThreadGroup.duration` tính từ lúc nhóm bắt đầu, gồm cả ramp-up (theo tài liệu JMeter): Ghi riêng cột `duration` của plan và thời gian giữ đủ tải.
  - Bản AI không ghi `Content-Type: application/json` cho các `POST`, coi đó là chi tiết của bước `plan`. Backend Express chỉ đọc body qua `bodyParser.json()`, thiếu header thì body rỗng. Ghi header từng request ngay ở `workload`.
  - Bản AI ghi token cho một số bước trong cột header, bước khác chỉ nhắc trong cột oracle. Dùng một cột Header cho mọi request.
- 30/11/2026, bước `review` plan Load của W3 (EShop), chạy thử 2 thread:
  - Mẫu JSON Assertion cũ của skill (mỗi trường một assertion) làm `.jtl` có `success` = `false` mà `failureMessage` trống: JSON Assertion qua để lại message `""` và JMeter chỉ ghi message khác `null` đầu tiên. Đã đổi sang một JSR223 Assertion mỗi request (`jmeter-patterns.md` mục 6). Cách bắt: Cố ý chạy thử không restart backend để login fail, xem cột `failureMessage`.
  - Vòng bị cắt khi hết `duration` không sinh dòng TX; tỉ lệ lỗi hành trình tính trên dòng TX có trong `.jtl` (`jmeter-patterns.md` mục 8).
- 30/11/2026, bước `run` Load của W3 (EShop), 100 thread non-GUI:
  - Video và ảnh có Task Manager nhưng cột bộ nhớ là "Working set delta", cột CPU hiện `00`, `node.exe` nằm ở cuối danh sách: Ảnh không cho thấy tài nguyên của backend. Lần chạy lại vẫn vậy vì đổi cột ở tab Details không có tác dụng trên máy này; checklist `step-run.md` mục 4 giờ dùng tab Processes lọc theo tên tiến trình.
  - Aggregate Report trong GUI cộng dòng TX (`parent` = `false`) vào TOTAL (18.034 mẫu, p95 13 ms) trong khi HTML report và `summarize_jtl.py` không cộng (16.082 mẫu, p95 4 ms). Số trong report lấy từ HTML report; ảnh listener ghi chú chỗ khác này.
- 30/11/2026, bước `plan` Stress của W3 (EShop), workflow để trong Test Fragment, 6 thread group gọi bằng Module Controller:
  - `check_jmx.py check` cũ không lần theo Module Controller nên báo nhầm 6 WARN "không có timer"; View Results Tree đã bật chỉ hiện lỗi vẫn bị WARN. Đã sửa script: Tính timer trong phần Module Controller gọi tới, bỏ WARN khi `error_logging` = `true`.
  - Module Controller tìm Test Fragment theo tên, gồm cả tên Test Plan (`ModuleController.node_path`). Đổi tên Test Plan mà không sửa đường dẫn thì plan chạy ra 0 mẫu; `check_jmx.py check` nay báo ERROR cho trường hợp này.
- 01/12/2026, bước `run` Stress của W3 (EShop), `-Jstep_threads=400` (tới 2000 thread), lần chạy chính thức đầu:
  - Ở 2000 thread backend từ chối kết nối (`HttpHostConnectException`) ngay ở request đầu vòng (`POST /api/register`). Với `on_sample_error` = `startnextloop`, thread sang vòng mới ngay, không qua think-time, và đọc thêm một dòng CSV: Khoảng 18.000 dòng bị đốt trong khoảng 12 giây, `users.csv` (50.000 dòng, `recycle` = `false`, `stopThread` = `true`) hết ở giây 582, mọi thread dừng.
  - Nhóm hồi phục dùng chung CSV nên gặp hết file ngay khi bắt đầu: 0 mẫu, không đo được hồi phục; lần chạy phải làm lại. Cách tính số dòng CSV ở bước `workload` và `plan` chỉ tính lúc chưa quá tải, bước `review` chạy thử với ramp-up ngắn cũng không làm lộ ra.
  - Khi plan có pha hồi phục hoặc pha sau đỉnh: Cho pha đó file dữ liệu riêng (CSV đặt trong thread group, không đặt ở cấp Test Plan vì CSV ở cấp ngoài vẫn áp cho mọi thread group), và tính dư số dòng cho lúc lỗi kết nối hàng loạt (mỗi giây có thể đốt hàng nghìn dòng).
- 01/12/2026, bước `run` Stress và Spike của W3 (EShop), label có trên 20.000 mẫu:
  - `--compare-stats` báo số mẫu, số lỗi, Avg khớp nhưng p90, p95, p99 lệch. Nguyên nhân: HTML report của JMeter tính percentile trên cửa sổ 20.000 mẫu cuối của mỗi label (`jmeter.reportgenerator.statistic_window`, mặc định 20000), còn `summarize_jtl.py` tính trên mọi mẫu. Stress: p95 Tổng 3.644,95 ms trong HTML report so với 2.175 ms trên cả lần chạy; tính lại trên 20.000 mẫu cuối thì khớp từng số.
  - Label nào có trên 20.000 mẫu thì ghi số của `summarize_jtl.py` vào `03_results.md` và báo cáo, ghi rõ số của HTML report khác vì sao. Bước `verify` cũng so bản AI với số của script, không với HTML report.
