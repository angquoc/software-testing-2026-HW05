# Mẫu JMeter

Các đoạn XML dưới đây lấy từ hai plan thử đã chạy được trên JMeter 5.6.3 (Java 21, 29/11/2026, gọi `localhost`). Mục nào chưa chạy thử thì ghi "(chưa chạy thử)". Đây là mẫu từng phần tử, không phải plan dựng sẵn: Bước `plan` vẫn phải thiết kế plan theo `01_workload.md`.

## Mục lục

1. Cấu trúc file `.jmx`
2. Cấu hình chung: Biến, HTTP Request Defaults, header
3. Thread group và hình dạng tải (Load, Stress, Spike, Soak)
4. Request, body JSON, token
5. CSV và dữ liệu duy nhất
6. Assertion
7. Think-time
8. Transaction Controller
9. Khóa tài khoản
10. Listener
11. Chạy và báo cáo

---

## 1. Cấu trúc file `.jmx`

Mỗi phần tử đi kèm ngay sau nó một `<hashTree>` chứa các phần tử con (phần tử không có con thì `<hashTree/>`). Thiếu hoặc lệch một `hashTree` là JMeter đọc sai cây mà không báo lỗi rõ.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="23120061_Load_20261129">
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
        <collectionProp name="Arguments.arguments"><!-- biến, mục 2 --></collectionProp>
      </elementProp>
    </TestPlan>
    <hashTree>
      <!-- cấu hình chung, thread group, listener -->
    </hashTree>
  </hashTree>
</jmeterTestPlan>
```

- `serialize_threadgroups` = `true` chạy các thread group **lần lượt**. Spike dựng bằng hai thread group chạy song song thì phải là `false` (đã gặp khi chạy thử: Nhóm spike chờ nhóm nền chạy xong mới bắt đầu).
- `functional_mode` = `true` ghi toàn bộ response vào file kết quả; chỉ dùng khi gỡ lỗi.

## 2. Cấu hình chung: Biến, HTTP Request Defaults, header

Biến đọc từ thuộc tính `-J` có giá trị mặc định, để chạy thử nhỏ mà không sửa plan:

```xml
<elementProp name="host" elementType="Argument">
  <stringProp name="Argument.name">host</stringProp>
  <stringProp name="Argument.value">${__P(host,localhost)}</stringProp>
  <stringProp name="Argument.metadata">=</stringProp>
</elementProp>
```

Chạy thử: `jmeter -n -t plan.jmx -Jthreads=2 -Jduration=30 ...` (đã chạy thử với `-Jspike_threads=6`).

HTTP Request Defaults (mọi request không ghi domain sẽ lấy ở đây):

```xml
<ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults">
  <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
    <collectionProp name="Arguments.arguments"/>
  </elementProp>
  <stringProp name="HTTPSampler.domain">${host}</stringProp>
  <stringProp name="HTTPSampler.port">${port}</stringProp>
  <stringProp name="HTTPSampler.protocol">http</stringProp>
  <stringProp name="HTTPSampler.contentEncoding">UTF-8</stringProp>
  <stringProp name="HTTPSampler.connect_timeout">5000</stringProp>
  <stringProp name="HTTPSampler.response_timeout">30000</stringProp>
</ConfigTestElement>
<hashTree/>
```

Không đặt timeout thì request treo khi backend quá tải sẽ giữ thread mãi, kết quả stress lệch.

Header JSON dùng chung:

```xml
<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON headers">
  <collectionProp name="HeaderManager.headers">
    <elementProp name="" elementType="Header">
      <stringProp name="Header.name">Content-Type</stringProp>
      <stringProp name="Header.value">application/json</stringProp>
    </elementProp>
  </collectionProp>
</HeaderManager>
<hashTree/>
```

## 3. Thread group và hình dạng tải

Thread group chuẩn, số vòng cố định:

```xml
<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Users">
  <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
  <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
    <stringProp name="LoopController.loops">3</stringProp>
    <boolProp name="LoopController.continue_forever">false</boolProp>
  </elementProp>
  <stringProp name="ThreadGroup.num_threads">3</stringProp>
  <stringProp name="ThreadGroup.ramp_time">3</stringProp>
  <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
  <boolProp name="ThreadGroup.scheduler">false</boolProp>
  <stringProp name="ThreadGroup.duration"></stringProp>
  <stringProp name="ThreadGroup.delay"></stringProp>
</ThreadGroup>
```

Theo thời gian (chạy tới hết `duration` giây, bắt đầu sau `delay` giây): `loops` = `-1`, `scheduler` = `true`:

```xml
  <stringProp name="LoopController.loops">-1</stringProp>
  ...
  <stringProp name="ThreadGroup.num_threads">${__P(threads,20)}</stringProp>
  <stringProp name="ThreadGroup.ramp_time">${__P(rampup,60)}</stringProp>
  <boolProp name="ThreadGroup.scheduler">true</boolProp>
  <stringProp name="ThreadGroup.duration">${__P(duration,600)}</stringProp>
  <stringProp name="ThreadGroup.delay">0</stringProp>
```

`on_sample_error`: `continue` (đi tiếp request sau), `startnextloop` (bỏ phần còn lại của vòng, hợp khi request sau phụ thuộc request trước, ví dụ đăng nhập fail thì không có token), `stopthread`, `stoptest`.

setUp Thread Group (chạy một lần trước các nhóm chính, ví dụ kiểm hệ thống sống hoặc tạo dữ liệu): Giống trên, đổi thẻ thành `SetupThreadGroup`, `guiclass="SetupThreadGroupGui"`. Mẫu của setUp nằm trong `.jtl` cùng các mẫu khác; khi tóm tắt bỏ bằng `summarize_jtl.py --exclude-thread "^setUp"`.

Hình dạng tải, chỉ dùng phần tử chuẩn (không cần plugin):

| Kịch bản | Cách dựng | Ghi chú |
|---|---|---|
| Load | 1 thread group theo thời gian: Ramp-up tới tải mục tiêu, giữ ổn định | Đo ở phần giữ ổn định; ramp-up đủ dài để không thành spike |
| Stress | Tăng dần qua nhiều bậc: Nhiều thread group cùng cấu hình, mỗi nhóm `delay` lệch nhau một bậc và `duration` kéo tới cuối; hoặc 1 nhóm với ramp-up rất dài tới mức vượt tải dự kiến | Tìm điểm gãy theo bảng "Theo thời gian" (cột Thread, p95, Error %) (chưa chạy thử dạng nhiều bậc) |
| Spike | 2 thread group song song: Nhóm nền chạy suốt; nhóm spike ramp-up 1 đến vài giây, `delay` tới lúc spike, `duration` ngắn | Đã chạy thử: Nhóm nền 2 thread 10 giây, spike 6 thread ở giây 4 trong 3 giây; `serialize_threadgroups` phải là `false` |
| Soak | Như Load, tải ổn định thấp hơn điểm gãy, giữ 10 đến 15 phút | Theo dõi RAM theo thời gian (`monitor_process.py`); cỡ `.jtl` lớn nhất |

Mẫu nhóm spike (đã chạy thử):

```xml
<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Spike">
  <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
  <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
    <stringProp name="LoopController.loops">-1</stringProp>
    <boolProp name="LoopController.continue_forever">false</boolProp>
  </elementProp>
  <stringProp name="ThreadGroup.num_threads">${__P(spike_threads,8)}</stringProp>
  <stringProp name="ThreadGroup.ramp_time">1</stringProp>
  <boolProp name="ThreadGroup.scheduler">true</boolProp>
  <stringProp name="ThreadGroup.duration">3</stringProp>
  <stringProp name="ThreadGroup.delay">${__P(spike_at,4)}</stringProp>
  <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
</ThreadGroup>
```

## 4. Request, body JSON, token

GET:

```xml
<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET /api/products/:id">
  <stringProp name="HTTPSampler.path">/api/products/${product_id}</stringProp>
  <stringProp name="HTTPSampler.method">GET</stringProp>
  <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
  <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
    <collectionProp name="Arguments.arguments"/>
  </elementProp>
</HTTPSamplerProxy>
```

Tên request (`testname`) là label trong `.jtl`: Dùng đường dẫn mẫu (`:id`), không đưa giá trị biến vào tên, để các mẫu gom về một dòng. Đã chạy thử: Tên có `${u}` thì label thành `ONCE row1`, mỗi giá trị một label.

POST body JSON thô (`postBodyRaw`), giá trị lấy từ biến CSV:

```xml
<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="POST /api/login">
  <stringProp name="HTTPSampler.path">/api/login</stringProp>
  <stringProp name="HTTPSampler.method">POST</stringProp>
  <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
  <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
  <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
    <collectionProp name="Arguments.arguments">
      <elementProp name="" elementType="HTTPArgument">
        <boolProp name="HTTPArgument.always_encode">false</boolProp>
        <stringProp name="Argument.value">{"email":"${email}","password":"${password}"}</stringProp>
        <stringProp name="Argument.metadata">=</stringProp>
      </elementProp>
    </collectionProp>
  </elementProp>
</HTTPSamplerProxy>
```

Lấy token (đặt trong `hashTree` của request đăng nhập):

```xml
<JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract token">
  <stringProp name="JSONPostProcessor.referenceNames">token</stringProp>
  <stringProp name="JSONPostProcessor.jsonPathExprs">$.token</stringProp>
  <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
  <stringProp name="JSONPostProcessor.defaultValues">TOKEN_NOT_FOUND</stringProp>
</JSONPostProcessor>
<hashTree/>
```

Gửi token (Header Manager đặt trong `hashTree` của request cần đăng nhập, hoặc ở cấp thread group sau bước đăng nhập):

```xml
<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Bearer token">
  <collectionProp name="HeaderManager.headers">
    <elementProp name="" elementType="Header">
      <stringProp name="Header.name">Authorization</stringProp>
      <stringProp name="Header.value">Bearer ${token}</stringProp>
    </elementProp>
  </collectionProp>
</HeaderManager>
<hashTree/>
```

Header Manager ở nhiều cấp được gộp; header cùng tên ở cấp gần request hơn thắng.

Lấy id từ response để dùng ở request sau (ví dụ id đơn hàng): JSON Extractor như trên với `$.orderId` (đổi theo đúng tên trường của đặc tả).

## 5. CSV và dữ liệu duy nhất

```xml
<CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="users.csv">
  <stringProp name="filename">../data/users.csv</stringProp>
  <stringProp name="fileEncoding">UTF-8</stringProp>
  <stringProp name="variableNames"></stringProp>
  <boolProp name="ignoreFirstLine">false</boolProp>
  <stringProp name="delimiter">,</stringProp>
  <boolProp name="quotedData">true</boolProp>
  <boolProp name="recycle">true</boolProp>
  <boolProp name="stopThread">false</boolProp>
  <stringProp name="shareMode">shareMode.all</stringProp>
</CSVDataSet>
<hashTree/>
```

- `variableNames` trống thì dòng đầu của file là tên biến (đã chạy thử). Ghi tên biến thì phải `ignoreFirstLine` = `true` nếu file có dòng tiêu đề, nếu không dòng tiêu đề thành một lượt dữ liệu.
- Đường dẫn tính từ thư mục của plan.
- Mỗi vòng lặp của một thread đọc **dòng tiếp theo** (`shareMode.all`: Cả plan dùng chung một con trỏ). Đã chạy thử: 1 thread, 3 vòng, request trong Once Only Controller chỉ chạy ở vòng 1 với dòng 1; request ngoài đó nhận dòng 1, 2, 3 ở vòng 1, 2, 3. Hệ quả: Đăng nhập một lần (Once Only Controller) rồi lặp thì từ vòng 2, biến CSV (email, mật khẩu) **không còn** là tài khoản của token. Assertion so email với biến CSV sẽ fail, request ghi dữ liệu gửi nhầm thông tin. Cần lưu giá trị của tài khoản đã đăng nhập vào biến riêng (JSON Extractor từ response đăng nhập), hoặc đăng nhập lại mỗi vòng, hoặc mỗi vòng một tài khoản; chọn ở bước `workload`.
- `recycle` = `true`: Hết file quay lại đầu (dữ liệu bị dùng lại); `false` cùng `stopThread` = `true`: Hết file thì thread dừng. Dữ liệu phải duy nhất (email đăng ký mới) thì tính đủ số dòng hoặc tạo giá trị lúc chạy.
- Giá trị duy nhất lúc chạy (chưa chạy thử): `perf_${__time(,)}_${__threadNum}_${__counter(FALSE,)}@example.test`, hoặc `${__UUID()}`. Chuỗi có thể làm lệch độ dài nếu hệ thống giới hạn độ dài email.
- Số ngẫu nhiên trong khoảng: `${__Random(1,5)}` (đã chạy thử).

## 6. Assertion

Assertion đặt trong `hashTree` của một request chỉ áp cho request đó; đặt ở cấp thread group thì áp cho **mọi** request trong phạm vi.

Mã trạng thái (`test_type` 8 = Equals; 2 = Contains; 1 = Matches; 16 = Substring):

```xml
<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Status 200">
  <collectionProp name="Asserion.test_strings">
    <stringProp name="49586">200</stringProp>
  </collectionProp>
  <stringProp name="Assertion.custom_message"></stringProp>
  <stringProp name="Assertion.test_field">Assertion.response_code</stringProp>
  <boolProp name="Assertion.assume_success">false</boolProp>
  <intProp name="Assertion.test_type">8</intProp>
</ResponseAssertion>
<hashTree/>
```

(`Asserion.test_strings` viết sai chính tả là đúng tên thuộc tính của JMeter.)

Trường JSON có giá trị (so với biến hoặc hằng từ đặc tả):

```xml
<JSONPathAssertion guiclass="JSONPathAssertionGui" testclass="JSONPathAssertion" testname="Email matches CSV">
  <stringProp name="JSON_PATH">$.email</stringProp>
  <stringProp name="EXPECTED_VALUE">${email}</stringProp>
  <boolProp name="JSONVALIDATION">true</boolProp>
  <boolProp name="EXPECT_NULL">false</boolProp>
  <boolProp name="INVERT">false</boolProp>
  <boolProp name="ISREGEX">false</boolProp>
</JSONPathAssertion>
<hashTree/>
```

`JSONVALIDATION` = `false`: Chỉ kiểm đường dẫn có tồn tại (ví dụ có `$.token`).

**Cảnh báo (đã chạy thử 30/11/2026):** `.jtl` chỉ ghi message khác `null` **đầu tiên** của các assertion trong một mẫu (`SampleResult.getFirstAssertionFailureMessage`), không xét assertion đó qua hay fail. JSON Assertion khi qua để lại message `""`, nên một JSON Assertion qua đứng trước sẽ che message của assertion fail đứng sau: `.jtl` có `success` = `false` mà `failureMessage` trống. Response Assertion khi qua để lại `null`, không che. Vì vậy request cần kiểm nhiều trường thì dùng **một** JSR223 Assertion (Groovy) gom mọi trường, đặt sau Response Assertion mã trạng thái:

```xml
<JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: email, id">
  <stringProp name="scriptLanguage">groovy</stringProp>
  <stringProp name="parameters"></stringProp>
  <stringProp name="filename"></stringProp>
  <stringProp name="cacheKey">true</stringProp>
  <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add('body is not a JSON object: ' + prev.getResponseDataAsString().take(80))
} else {
  if (j.email != vars.get('email')) err.add('email=' + j.email + ' expected ' + vars.get('email'))
  if (String.valueOf(j.id) != vars.get('user_id')) err.add('id=' + j.id + ' expected ' + vars.get('user_id'))
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join('; ')) }</stringProp>
</JSR223Assertion>
<hashTree/>
```

- Chỉ đặt message khi fail; qua thì để nguyên `null`.
- `cacheKey` = `true` để Groovy biên dịch một lần (quan trọng khi nhiều thread).
- So trường số bằng `String.valueOf(...)` với biến (biến JMeter luôn là chuỗi).
- Message chứa giá trị cụ thể nên mỗi giá trị thành một dòng trong bảng lỗi; khi tóm tắt gom theo phần đầu message.
- JSON Assertion vẫn dùng được khi request chỉ có **một** assertion body.

Thời gian (chỉ khi sinh viên chốt dùng, xem `rules.md` mục 2):

```xml
<DurationAssertion guiclass="DurationAssertionGui" testclass="DurationAssertion" testname="Under 1000 ms">
  <stringProp name="DurationAssertion.duration">1000</stringProp>
</DurationAssertion>
<hashTree/>
```

Assertion yếu hay gặp: Chỉ kiểm mã 200 (hệ thống trả 200 với body rỗng hay `{}` vẫn qua); kiểm "Contains" một chữ có trong cả thông báo lỗi; không kiểm dữ liệu trả về khớp dữ liệu gửi (đăng nhập người này nhận hồ sơ người khác vẫn qua).

## 7. Think-time

Timer đặt ở cấp nào thì chạy **trước mỗi request** trong phạm vi đó. Đặt một Uniform Random Timer ở cấp thread group có 6 request thì mỗi vòng nghỉ 6 lần.

Nghỉ một lần ở đúng chỗ: Flow Control Action (tên cũ Test Action) với timer là con (đã chạy thử):

```xml
<TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think time">
  <intProp name="ActionProcessor.action">1</intProp>
  <intProp name="ActionProcessor.target">0</intProp>
  <stringProp name="ActionProcessor.duration">0</stringProp>
</TestAction>
<hashTree>
  <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think 1-3 s">
    <stringProp name="ConstantTimer.delay">1000</stringProp>
    <stringProp name="RandomTimer.range">2000</stringProp>
  </UniformRandomTimer>
  <hashTree/>
</hashTree>
```

Uniform Random Timer: Nghỉ `delay` + ngẫu nhiên từ 0 tới `range` mili giây. Flow Control Action không ghi mẫu vào `.jtl`.

## 8. Transaction Controller

Gom các request của một bước nghiệp vụ để đo thời gian cả bước (đã chạy thử):

```xml
<TransactionController guiclass="TransactionControllerGui" testclass="TransactionController" testname="TX login and profile">
  <boolProp name="TransactionController.includeTimers">false</boolProp>
  <boolProp name="TransactionController.parent">false</boolProp>
</TransactionController>
<hashTree>
  <!-- các request -->
</hashTree>
```

`parent` = `false`: `.jtl` có thêm một dòng cho transaction (responseMessage "Number of samples in transaction"), ngoài dòng của từng request. HTML report **không** cộng dòng này vào Total (đã đối chiếu); `summarize_jtl.py` mặc định cũng tách riêng. Phân tích mà cộng cả dòng transaction vào tổng số request là đếm trùng.

Đã chạy thử thêm (30/11/2026, `startnextloop`, Flow Control Action làm think-time):

- Bước lỗi giữa vòng: Vẫn có dòng TX, `success` = `false`, `responseMessage` "number of failing samples : 1", `failureMessage` trống (lý do nằm ở dòng request lỗi ngay trước trong cùng thread).
- Thread group hết `duration` giữa vòng: **Không** có dòng TX cho vòng bị cắt, nên số dòng TX ít hơn số vòng đã bắt đầu.
- Số mẫu con của TX gồm cả Flow Control Action; `includeTimers` = `false` thì thời gian TX không gồm thời gian nghỉ.

## 9. Khóa tài khoản

Hệ thống có khóa tài khoản sau vài lần sai mật khẩu thì dưới tải dễ xảy ra:

- Nhiều thread dùng chung một tài khoản, một thread sai (dữ liệu sai, request lỗi giữa chừng) làm khóa tài khoản của mọi thread khác. Mỗi thread nên có tài khoản riêng.
- Request đăng nhập sai có chủ đích (để đo đường lỗi) không đặt trong vòng lặp tải chính; nếu cần thì dùng tài khoản riêng chỉ cho việc đó.
- Đăng nhập lặp mỗi vòng làm tăng số lần đăng nhập; nếu token không hết hạn thì đăng nhập một lần mỗi thread là đủ (quyết định của workload, không phải mặc định).
- Assertion của đăng nhập phân biệt được "bị khóa" với "sai mật khẩu" (mã trạng thái hoặc thông báo theo đặc tả), để `.jtl` cho thấy khóa có xảy ra.
- Reset khóa giữa các lần chạy theo cách dự án ghi (chờ hết thời gian khóa, restart, lệnh SQL); ghi lại các bước đã làm trước mỗi lần chạy chính thức.

## 10. Listener

Đề thường yêu cầu mỗi plan một loại listener khác nhau. Các loại chuẩn (`guiclass`):

| Loại | `guiclass` | Ghi chú |
|---|---|---|
| View Results Tree | `ViewResultsFullVisualizer` | Giữ mọi response trong bộ nhớ; khi chạy tải chỉ hiện lỗi (`ResultCollector.error_logging` = `true`) hoặc chỉ dùng để mở `.jtl` sau khi chạy |
| Summary Report | `SummaryReport` | Bảng theo label: Số mẫu, avg, min, max, error %, throughput |
| Aggregate Report | `StatVisualizer` | Như trên, thêm median, p90, p95, p99 |
| View Results in Table | `TableVisualizer` | Từng mẫu một dòng |
| Aggregate Graph | `StatGraphVisualizer` | Biểu đồ cột của Aggregate Report |
| Response Time Graph | `RespTimeGraphVisualizer` | Thời gian phản hồi theo thời gian |

Mẫu Summary Report (đã chạy thử; đổi `guiclass` và `testname` cho loại khác):

```xml
<ResultCollector guiclass="SummaryReport" testclass="ResultCollector" testname="Summary Report">
  <boolProp name="ResultCollector.error_logging">false</boolProp>
  <objProp>
    <name>saveConfig</name>
    <value class="SampleSaveConfiguration">
      <time>true</time><latency>true</latency><timestamp>true</timestamp><success>true</success>
      <label>true</label><code>true</code><message>true</message><threadName>true</threadName>
      <dataType>true</dataType><encoding>false</encoding><assertions>true</assertions>
      <subresults>true</subresults><responseData>false</responseData><samplerData>false</samplerData>
      <xml>false</xml><fieldNames>true</fieldNames><responseHeaders>false</responseHeaders>
      <requestHeaders>false</requestHeaders><responseDataOnError>false</responseDataOnError>
      <saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>
      <assertionsResultsToSave>0</assertionsResultsToSave><bytes>true</bytes><sentBytes>true</sentBytes>
      <url>true</url><threadCounts>true</threadCounts><idleTime>true</idleTime><connectTime>true</connectTime>
    </value>
  </objProp>
  <stringProp name="filename"></stringProp>
</ResultCollector>
<hashTree/>
```

Ở chế độ non-GUI, listener không hiện gì; `.jtl` ghi bằng `-l`. Để có ảnh của listener: Mở plan trong GUI, ở listener chọn "Browse..." nạp file `.jtl` của lần chạy chính thức (listener đọc lại file, không chạy lại).

## 11. Chạy và báo cáo

Chạy chính thức (non-GUI, đúng khuyến nghị của JMeter cho chạy tải), từ thư mục gốc dự án:

```
jmeter -n -t <plans>/<tên>.jmx -l <results>/<Kịch bản>/<tên>.jtl -e -o <results>/<Kịch bản>/html -j <results>/<Kịch bản>/jmeter.log
```

- `-o` phải là thư mục chưa có hoặc trống, nếu không JMeter báo lỗi và không tạo report.
- `-e -o` tạo HTML report ngay sau khi chạy; tạo lại từ `.jtl` có sẵn: `jmeter -g <file>.jtl -o <thư mục mới>`.
- `.jtl` mặc định là CSV có dòng tiêu đề, cột: `timeStamp` (lúc bắt đầu, ms), `elapsed`, `label`, `responseCode`, `responseMessage`, `threadName`, `dataType`, `success`, `failureMessage`, `bytes`, `sentBytes`, `grpThreads`, `allThreads`, `URL`, `Latency`, `IdleTime`, `Connect`.
- Cỡ `.jtl` khoảng 200 đến 250 byte mỗi mẫu (plan thử: 37 mẫu, khoảng 8 KB). Ước lượng trước: Số mẫu = RPS x số giây. Giới hạn nộp bài và GitHub (100 MB mỗi file) có thể buộc giảm thời lượng hoặc cắt file zip.
- JMeter khởi động mất khoảng 10 giây trước mẫu đầu tiên (máy thử): Bật `monitor_process.py` không giới hạn thời gian (dừng bằng Ctrl+C sau khi JMeter in "end of run"), không dùng `--duration` sát với thời lượng plan.
- Khi stress, JMeter và backend chạy cùng máy tranh CPU với nhau; ghi vào phần giới hạn của báo cáo và xem cột `sys_cpu_pct` của `monitor.csv`.
