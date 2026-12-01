# Task 3: Mô hình Continuous Performance Testing cho EShop

Đề (Task 3, G9.6 Disrupt): "propose a continuous performance-testing model that watches the SUT's commits, decides whether to run performance tests, and flags p95 regressions. Include a flow chart and a discussion of the trade-offs (cost, false alarms)."

Mô hình dưới đây dựng trên chính bài HW05: Workflow W3 (khách mới đăng ký rồi mua, 7 request), plan Load đã review, các ngưỡng đã chốt ở Task 2 (`analysis/04_analysis.md`, NT-01 đến NT-06) và máy `LAPTOP-HH13KAN9` (`hardware/hardware_report.md`). Hai phần cốt lõi (quyết định có chạy, cắm cờ p95) đã viết thành script và chạy thử trên log thật của bài.

| File | Nội dung |
|---|---|
| `ci_proposal.md` | Tài liệu này |
| `flowchart.png`, `flowchart.dot` | Flow chart (vẽ lại: `dot -Tpng -Gdpi=150 flowchart.dot -o flowchart.png`) |
| `decide.py` | Đọc `git diff` của eshop-sut, quyết định tầng cần chạy |
| `p95_gate.py` | So một `.jtl` với baseline, cắm cờ p95 hồi quy, kiểm cổng cứng |
| `demo_gate.py` | Chạy thử quy tắc của `p95_gate.py` trên các `.jtl` của bài (mục 5) |
| `perf-ci.yml` | Mẫu GitHub Actions cho self-hosted runner, chưa bật; hai bước còn ghi "Chưa viết" (mục 4.3) |

## 1. Tổng quan

![Flow chart](flowchart.png)

1. Workflow tự hỏi commit mới của eshop-sut mỗi 15 phút, chạy nightly lúc 02:00 và cho chạy tay trước khi phát hành.
2. `decide.py` đọc thay đổi từ commit đã kiểm gần nhất tới commit mới, xếp vào tầng 0 (bỏ qua), 1 (smoke) hoặc 2 (smoke cộng mức vận hành 960 thread). Tầng 3 (Stress, Spike, Soak) chỉ chạy tay.
3. Mỗi cấu hình chạy trên backend vừa bật lại (DB seed lại), JMeter non-GUI, rồi `p95_gate.py` so `.jtl` với 5 lần PASS gần nhất của cùng cấu hình.
4. Vượt cổng cứng thì chặn ngay. Hồi quy p95 thì chạy lại một lần; chỉ khi lần chạy lại vẫn hồi quy mới chặn và mở issue. Lần PASS được đưa vào baseline.

## 2. Theo dõi commit của SUT

- eshop-sut là repo của người khác (`ttbhanh/eshop-sut`), không gắn webhook được, nên workflow tự hỏi: `git clone` (hoặc `git ls-remote`) rồi so SHA mới nhất với `last_sha.txt` lưu trên nhánh `perf-state` của repo bài. Lần hỏi không có commit mới chỉ mất vài giây và không chạy tải.
- Khi có nhiều commit giữa hai lần hỏi, `decide.py` xét gộp `last_sha..head`, nên một loạt commit chỉ tốn một lần chạy. Đổi lại, khi hồi quy thì phải tự chia đôi khoảng commit để tìm thủ phạm.
- Chạy trên self-hosted runner là chính máy `LAPTOP-HH13KAN9`, có `concurrency: perf-runner` để các lần chạy xếp hàng, không chồng lên nhau. Lý do: Baseline chỉ có nghĩa khi đo trên cùng phần cứng; runner có sẵn của GitHub mỗi lần là một máy khác, và ngay trên một máy, p95 mỗi phút của Soak đã dao động từ 22 đến 41 ms (mục 5).

## 3. Quyết định có chạy kiểm thử

`decide.py` xác định lại vị trí các route từ `server.js` của chính commit mới (dòng `app.get("/api/...")` tới dòng `});` đóng khối), nên không phải sửa tay khi mã đổi. Mỗi thay đổi được xếp như sau; tầng của commit là tầng cao nhất:

| Thay đổi | Tầng | Lý do |
|---|---|---|
| Ngoài `backend/` (frontend, tài liệu, script khác) | 0 | Không nằm trên đường đi của request W3 |
| Route backend không thuộc W3 | 0 | Không nằm trong workload; nightly vẫn chạy |
| Route của W3, phần đổi không có câu lệnh DB | 1 | Có thể đổi thời gian xử lý trong Node |
| Route của W3, phần đổi có câu lệnh DB (`db.run`, `SELECT`, `INSERT`, ...) | 2 | Điểm nghẽn đo được ở Stress nằm ở đường ghi SQLite (`04_analysis.md`, GT-01) |
| Phần dùng chung của `server.js` (middleware, cấu hình server, `app.listen`) | 2 | Ảnh hưởng mọi request |
| `database.js`, `package.json`, `package-lock.json` | 2 | Kết nối, schema, PRAGMA, phiên bản thư viện |
| File khác trong `backend/` | 2 | Chưa phân loại được thì chạy tầng cao |
| Chạy tay trước phát hành | 3 | Kịch bản dài, cần người đọc |

Chạy thử: Bản sao eshop-sut ở thư mục tạm, thêm 7 commit mẫu (5 trong số đó là đề xuất tối ưu O-02, O-03, O-05, O-07 của Task 2), chạy `python -I ci-proposal/decide.py --repo <bản sao> --base <commit trước> --head <commit>`:

| Commit mẫu | Tầng | Lý do `decide.py` in ra |
|---|---|---|
| `2f9bf2b..85af3ba` (commit thật: "first upload") | 2 | `database.js`, `package.json`, phần dùng chung của `server.js`, cùng 60 thay đổi tầng 0 |
| c1: Đổi tiêu đề trang (`frontend-web/index.html`) | 0 | Không thuộc backend |
| c2 (O-03): Chỉ `UPDATE` khi có gì để mở khóa | 2 | `server.js:47`, route `POST /api/login` của W3, có câu lệnh DB |
| c3: Thêm header `Cache-Control` cho chi tiết sản phẩm | 1 | `server.js:165`, route `GET /api/products/:id` của W3 |
| c4 (O-07): Xóa giỏ sau checkout | 1 | `server.js:309`, route `POST /api/checkout` của W3 |
| c5 (O-02): Bật WAL | 2 | `database.js` |
| c6: Bỏ cột `shipping_address` ở `GET /api/admin/users` | 0 | `server.js:500`, route ngoài W3 |
| c7 (O-05): Tăng `keepAliveTimeout` | 2 | `server.js:574`, `:577`, phần dùng chung |

## 4. Chạy và cắm cờ p95

### 4.1 Cấu hình mỗi tầng

Mọi cấu hình dùng plan `test-plans/23120061_Load_20261130.jmx` (đã review), đổi tải bằng `-J`, nên khi plan đổi thì baseline của mọi cấu hình phải làm lại.

| Tầng | Cấu hình | Thời gian (tính cả bật lại backend) | Ngưỡng cứng |
|---|---|---|---|
| 1 | `-Jthreads=100 -Jrampup=120 -Jduration=420`, so pha giữ giây 120 tới 420 | Khoảng 8 phút | p95 ≤ 20 ms mỗi label (NT-02), 0 lỗi kết nối, error ≤ 0,1% (NT-03) |
| 2 | Tầng 1, rồi `-Jthreads=960 -Jrampup=120 -Jduration=420` | Khoảng 16 phút | Như trên; ở 960 thread p95 ≤ 100 ms (NT-02) |
| 3 | Plan Stress, Spike, Soak như Task 1 | Khoảng 40 phút (12,3 + 8 + 12 phút chạy) | Không tự chặn; người đọc theo `01_workload.md` mục 6 |

### 4.2 Quy tắc của `p95_gate.py`

- Đọc `.jtl`, không đọc HTML report: Dashboard của JMeter chỉ tính percentile trên 20.000 mẫu cuối mỗi label (`03_results.md` mục Stress). Percentile tính bằng hàm của `summarize_jtl.py` (cách "weibull", khớp HTML report khi label dưới 20.000 mẫu); dòng mẫu cha của Transaction Controller không tính.
- Cổng cứng (mã 2, chặn ngay): Có dòng `Non HTTP response`, error vượt 0,1%, hoặc p95 của một label vượt SLO của cấu hình.
- Hồi quy (mã 1): p95 của label vượt `max(1,2 × B, B + 5 ms, B + 3 × 1,4826 × MAD)`, với B là trung vị p95 của label qua 5 lần PASS gần nhất, MAD là độ lệch tuyệt đối trung vị của 5 giá trị đó. Mỗi vế chặn một kiểu báo động giả:
  - 1,2 × B: Ngưỡng tương đối quen dùng (giống CH-workload-06 của Spike).
  - B + 5 ms: Ở p95 vài mili giây, lệch 1 ms đã là 20% (Load: p95 các label 1 đến 6 ms).
  - B + 3 × MAD: Nới theo độ dao động thật của label trên máy này; cần ít nhất 3 lần baseline.
- Label có dưới 100 mẫu chỉ in ra, không cắm cờ: Ở Spike, khoảng 10 giây đầu có 27 mẫu, p95 cách "weibull" là 110,6 ms còn cách nội suy tuyến tính là 7,7 ms (`04_analysis.md`, S-03).
- Hồi quy phải lặp lại ở lần chạy lại mới chặn. Lần chạy lại PASS thì ghi log là nhiễu, và lần chạy đó không vào baseline.
- Chỉ lần PASS mới vào baseline, giữ 5 lần gần nhất, để một hồi quy lọt qua không tự thành chuẩn mới; muốn chấp nhận mức chậm hơn (ví dụ thêm tính năng) thì người xóa baseline cũ bằng tay.

### 4.3 Phần chưa làm

- `perf-ci.yml` là mẫu, chưa bật. Hai bước "chạy theo tầng" (bật lại backend, JMeter, gate, chạy lại) và "cập nhật baseline" mới mô tả bằng chú thích và dừng bằng `throw "Chưa viết"`.
- Tầng 3 chưa tự phát hiện tag phát hành; hiện chỉ chạy tay bằng `workflow_dispatch`.
- Chưa có 5 lần chạy smoke thật để làm baseline. Mục 5 thay bằng các cửa sổ 60 giây của lần Load và Soak.

## 5. Chạy thử quy tắc trên log thật

Lệnh: `python -I ci-proposal/demo_gate.py` (từ thư mục gốc dự án, chạy 2026-12-01, khoảng 4 giây).

### 5.1 Báo động giả trên cùng một bản build

Pha giữ của Load (100 thread) và Soak (960 thread) cắt thành cửa sổ 60 giây; mỗi cửa sổ lần lượt làm "lần chạy mới", các cửa sổ còn lại làm baseline. Mã không đổi, nên mọi lần cắm cờ đều là báo động giả. Cột "Sau khi chạy lại" đếm các cặp cửa sổ liền nhau cùng bị cắm cờ.

| Quy tắc | Load: Cửa sổ bị cắm cờ (trên 5) | Load: Sau khi chạy lại (trên 4) | Soak: Cửa sổ bị cắm cờ (trên 10) | Soak: Sau khi chạy lại (trên 9) |
|---|---|---|---|---|
| Chỉ tương đối: 1,2 × B | 2 | 0 | 5 | 2 |
| Hai mức: max(1,2 × B, B + 5 ms) | 0 | 0 | 4 | 1 |
| Ba vế (mặc định của `p95_gate.py`) | 0 | 0 | 0 | 0 |

Ở Soak, p95 mỗi phút của `POST /api/checkout` là 30, 53, 28, 30, 49, 37, 29, 39, 48, 42 ms: Lệch giữa hai phút liền nhau tới 23 ms, lớn hơn mức 5 ms cố định.

### 5.2 Độ nhạy

Một cửa sổ được cộng thêm d ms vào mọi dòng `POST /api/login`; baseline là các cửa sổ gốc.

| Mức tải | d (ms) | p95 login lần mới | Ngưỡng hồi quy | Kết quả |
|---|---|---|---|---|
| 100 thread | +3 | 5,0 | 7,0 | PASS |
| 100 thread | +5 | 7,0 | 7,0 | PASS |
| 100 thread | +8 | 10,0 | 7,0 | REGRESS |
| 960 thread | +10 | 40,0 | 65,9 | PASS |
| 960 thread | +20 | 50,0 | 65,9 | PASS |
| 960 thread | +40 | 70,0 | 65,9 | REGRESS |

### 5.3 Cổng cứng

Cả lần Spike (`results/Spike/`) so với baseline Load: FAIL với 9 lý do, đầu tiên là "31834 lỗi phía kết nối (Non HTTP response)", rồi "Error 34.85% > 0.1%" và p95 của cả 7 label vượt 20 ms.

## 6. Đánh đổi

### 6.1 Chi phí

- Runner self-hosted không tốn máy ảo, nhưng chiếm máy đo: Trong lúc chạy không được dùng máy cho việc khác, vì JMeter, backend và mọi tiến trình khác dùng chung CPU, RAM và ổ đĩa (`hardware_report.md`). Một lần tầng 2 giữ máy khoảng 16 phút, lần cần chạy lại thì khoảng 32 phút.
- Mỗi ngày tối thiểu một lần nightly tầng 2 (16 phút). Mỗi commit backend thêm 8 đến 16 phút; 10 commit backend một ngày, nếu chạy riêng từng commit, là khoảng 1,5 đến 3 giờ giữ máy. Gộp commit (mục 2) giảm số lần chạy nhưng làm việc tìm commit gây hồi quy khó hơn.
- Tầng 0 tiết kiệm nhiều nhất: Ở commit thật duy nhất của eshop-sut, 60 trên 66 file đổi nằm ngoài backend.
- Chi phí người: Mỗi lần chặn cần người đọc bảng gate; báo động giả làm tốn công này và làm người ta quen bỏ qua cảnh báo.

### 6.2 Báo động giả và bỏ sót

- Báo động giả giảm nhờ ba vế và chạy lại: Ở Soak từ 5 trên 10 (chỉ tương đối) về 0 (mục 5.1).
- Cái giá là độ nhạy: Ở 960 thread phải chậm thêm khoảng 40 ms ở `POST /api/login` (gấp đôi p95 khoảng 30 ms) mới bị cắm cờ, trong khi ở 100 thread chỉ cần 8 ms (mục 5.2). Vì vậy tầng 1 (100 thread) là nơi bắt hồi quy nhỏ; tầng 2 chủ yếu bắt hồi quy lớn và lỗi dưới tải.
- Chạy lại làm thời gian chạy tăng gấp đôi ở mỗi lần nghi ngờ, và không giúp được với hồi quy chập chờn (chỉ xuất hiện một trong hai lần).
- Quy tắc theo file có thể bỏ sót: Commit c4 (xóa giỏ sau checkout) chỉ vào tầng 1, trong khi tác dụng của nó lên RAM chỉ thấy được khi chạy lâu (Soak); helper dùng chung khai báo ngoài route thì ngược lại, luôn bị đẩy lên tầng 2. Nightly tầng 2 và tầng 3 trước phát hành là lưới đỡ cho phần bỏ sót.
- Chỉ đo workflow W3; thay đổi chỉ làm chậm route ngoài W3 (ví dụ `GET /api/products` danh sách) không bao giờ bị cắm cờ.

### 6.3 Nguồn sai lệch không đến từ mã

- Cách JMeter giữ kết nối: Ở Spike, một phần cơn từ chối kết nối là do khoảng 1.950 kết nối hết hạn TTL 60 giây cùng lúc (`04_analysis.md`, S-80; bình luận ở issue #120). Cổng cứng "0 lỗi kết nối" vì vậy có thể chặn do công cụ, nên bảng gate phải kèm thời điểm lỗi để người đọc phân biệt.
- Dữ liệu tích lũy: Ở Soak, đăng nhập chậm dần khi bảng `users` lớn lên (`04_analysis.md`, GT-02). Mỗi lần chạy phải bật lại backend để DB seed lại, nếu không p95 sẽ tăng dần theo số lần chạy chứ không theo mã.
- Máy đo dùng chung: Cập nhật Windows, quét virus, ứng dụng khác chạy ngầm làm p95 dao động. MAD trong baseline hấp thụ một phần, nhưng một lần cập nhật hệ điều hành có thể dời mức của mọi label; lúc đó cần làm lại baseline.
- Plan hoặc JMeter đổi phiên bản: Đổi plan, đổi phiên bản JMeter, Java hay Node thì baseline cũ không còn so được.

### 6.4 Chọn tham số

| Tham số | Giá trị | Căn cứ | Đổi thì sao |
|---|---|---|---|
| Số lần baseline | 5 | Đủ để tính trung vị và MAD | Ít hơn 3 thì mất vế MAD; nhiều hơn thì baseline chậm theo kịp thay đổi thật |
| Tương đối | 1,2 | Như CH-workload-06 | Thấp hơn thì nhạy hơn, báo động giả nhiều hơn |
| Tuyệt đối | 5 ms | Load: Lệch 1 đến 2 ms giữa các phút | 0 ms: 2 trên 5 cửa sổ Load bị báo động giả |
| k của MAD | 3 | Soak: 0 báo động giả với k = 3 | Nhỏ hơn thì nhạy hơn ở 960 thread nhưng báo động giả quay lại |
| Mẫu tối thiểu | 100 | Spike: 27 mẫu cho hai cách tính p95 lệch 14 lần | |

## 7. Giới hạn

- Số liệu ở mục 5 lấy từ các cửa sổ 60 giây trong một lần chạy, không phải từ 5 lần chạy độc lập. Giữa hai lần chạy thật còn có thêm dao động do bật lại backend và JMeter, nên số báo động giả thật có thể cao hơn.
- Độ nhạy đo bằng cách cộng thêm một khoảng cố định vào một label. Hồi quy thật thường làm đuôi phân bố dài ra (p95 tăng nhiều hơn trung bình) và có thể kéo theo các label khác.
- Mô hình chỉ chạy trên một máy; máy đó hỏng hay bận thì cả quy trình dừng.
