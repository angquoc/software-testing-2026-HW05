# W3 Khách mới đăng ký rồi mua plan: Test plan Spike (bản AI)

- Bước: `plan`, kịch bản Spike
- Thời gian tạo: 2026-12-01 02:55 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: Plan nền `test-plans/23120061_Stress_20261130.jmx` bản đã review (commit `a43681d`, chốt ở `6ecb3f9`); `design/01_workload.md` mục 5, 6, 7; `design/02_review.md` mục Load và Stress; `design/03_results.md` mục Stress (điểm gãy 1600 thread); `skills/performance-testing/references/lessons.md` (bài học hết CSV ở lần Stress đầu); quyết định của sinh viên trước khi viết: Đỉnh 1950 thread, tổng 2000 (1c); nhóm đỉnh đọc file tài khoản riêng `users_spike.csv` (2a); mang sang mọi sửa của plan trước (3)
- Cách sinh: Script cắt nguyên văn phần đầu (TestPlan, HTTP Request Defaults, CSV `products.csv`) và Test Fragment (dòng 38 đến 545) của plan Stress, dùng khối thread group `Stress step 1` làm mẫu cho 2 thread group mới, đổi listener. Đã kiểm bằng `diff`: Test Fragment giống từng ký tự với plan Stress
- Dữ liệu sinh thêm ở bước này (quyết định 2a): `data/gen_data.py` sinh thêm `data/users_spike.csv`, 150.000 dòng, email `w3s000001` tới `w3s150000`, sinh sau cùng nên `users.csv`, `users_recovery.csv`, `products.csv` giữ nguyên MD5
- Đã sửa trước khi giao: Không. `check_jmx.py check` cả 3 plan: 0 ERROR, 0 WARN, listener không trùng loại. Đã kiểm bằng script mỗi phần tử có đúng một `hashTree` đi sau. Chưa chạy plan vào hệ thống

## Giả định

- GĐ-01: Response Time Graph (`RespTimeGraphVisualizer`) lưu chỉ với `saveConfig` như các listener khác, các thiết lập vẽ (khoảng thời gian, ...) dùng mặc định; mở GUI và nạp `.jtl` thì vẽ được thời gian phản hồi theo thời gian. Chưa chạy thử.
- GĐ-02: Mỗi nhóm đọc CSV đặt trong thread group của mình (`users.csv` cho nhóm nền, `users_spike.csv` cho nhóm đỉnh), nên nhóm đỉnh dùng hết dòng nhanh lúc lỗi kết nối cũng không làm nhóm nền dừng (cách đã kiểm ở Stress, chạy thử 2).
- GĐ-03: 2000 thread nằm trong heap 1 GB: Lần Stress chính thức đã chạy 2000 thread cùng lúc, `jmeter.log` không có `OutOfMemoryError` (`03_results.md` mục Stress).
- GĐ-04: Nhóm đỉnh tạo 1950 thread trong 10 giây (khoảng 195 thread mỗi giây) nên có thể gặp "Connection refused" như lần kiểm heap của Stress (400 thread trong 1 giây). Đây là hành vi cần đo, không phải lỗi của plan.
- GĐ-05: Nhóm đỉnh dừng ở giây 250 (`delay` 180 + `duration` 70); nhóm nền chạy tiếp tới giây 480 để đo hồi phục.

## Câu hỏi cho sinh viên

Không có câu hỏi mới.

## Nội dung

### 1. Cây phần tử

- TestPlan `23120061_Spike_20261201` (`serialize_threadgroups` = `false`)
  - HTTP Request Defaults, CSV Data Set `products.csv`: Giống plan Stress
  - Test Fragment `W3 customer journey (fragment)`: Giống plan Stress (TX, 8 request, 6 think-time, Response Assertion mã 200, JSR223 Assertion)
  - Thread Group `Spike base`: `${__P(base_threads,50)}` thread, ramp-up `${__P(base_rampup,60)}`, duration `${__P(base_duration,480)}`, `delay` 0, lỗi thì `startnextloop`
    - CSV Data Set `users.csv` (`recycle` = `false`, `stopThread` = `true`, `shareMode.all`)
    - Module Controller `Run W3 customer journey (fragment)`
  - Thread Group `Spike peak`: `${__P(spike_threads,1950)}` thread, ramp-up `${__P(spike_rampup,10)}`, duration `${__P(spike_duration,70)}`, `delay` `${__P(spike_at,180)}`, lỗi thì `startnextloop`
    - CSV Data Set `users_spike.csv` (cùng cấu hình)
    - Module Controller `Run W3 customer journey (fragment)`
  - Response Time Graph (`RespTimeGraphVisualizer`)

### 2. Lịch chạy (giá trị mặc định)

| Thread group | `delay` (giây) | `duration` (giây) | Chạy từ giây đến giây | Đủ tải | Thread |
|---|---|---|---|---|---|
| Spike base | 0 | 480 | 0 đến 480 | 60 đến 480 | 50 |
| Spike peak | 180 | 70 | 180 đến 250 | 190 đến 250 | 1950 |

Các khoảng để so ngưỡng (`01_workload.md` mục 6, CH-workload-06a): Trước đỉnh giây 60 đến 180 (50 thread); đỉnh giây 180 đến 250 (2000 thread); 60 giây sau đỉnh giây 250 đến 310; phần còn lại tới giây 480.

Ước tính: Thread-giây của nhóm nền 25 × 60 + 50 × 420 = 22.500, nhóm đỉnh 975 × 10 + 1950 × 60 = 126.750. Nếu chưa quá tải thì khoảng 0,44 × 149.250 = 65.700 mẫu. Lần Stress chỉ đạt khoảng 607 RPS ở 2000 thread, nên trong 70 giây đỉnh có thể chỉ khoảng 42.000 mẫu; cả lần chạy khoảng 50.000 đến 66.000 mẫu, `.jtl` khoảng 8 đến 10 MB. Số dòng CSV khi không lỗi: Nhóm nền khoảng 1.300, nhóm đỉnh khoảng 7.700.

### 3. Ánh xạ với `01_workload.md` và quyết định của sinh viên

| Nguồn | Phần tử trong plan |
|---|---|
| `01_workload.md` mục 1, 3: Workflow, header, assertion, think-time | Test Fragment, cắt nguyên văn từ plan Stress đã review |
| `01_workload.md` mục 5, Spike: Nền 50 thread, ramp-up 60, duration 480 | Thread Group `Spike base` |
| `01_workload.md` mục 5, Spike: Đỉnh ramp-up 10 giây, giữ 60 giây, `delay` 180 | Thread Group `Spike peak` |
| `01_workload.md` mục 5: "chỉnh `-Jspike_threads` để đỉnh vượt điểm gãy"; quyết định 1c | Mặc định `spike_threads` = 1950 (tổng 2000 > điểm gãy 1600) |
| `01_workload.md` mục 5: `serialize_threadgroups` = `false` | TestPlan |
| `01_workload.md` mục 7: Listener Spike | Response Time Graph |
| Quyết định 2a, bài học hết CSV ở Stress | CSV đặt trong từng thread group; nhóm đỉnh đọc `users_spike.csv` |
| `01_workload.md` mục 8: Email không lặp | `recycle` = `false`, `stopThread` = `true`; email `w3u...` (nền) và `w3s...` (đỉnh) không trùng |

### 4. Lệnh chạy

Chạy thử (bước `review`; restart backend trước): Nền 2 thread trong 40 giây, đỉnh 4 thread từ giây 15 trong 10 giây.

```
jmeter -n -t test-plans/23120061_Spike_20261201.jmx -Jbase_threads=2 -Jbase_rampup=2 -Jbase_duration=40 -Jspike_threads=4 -Jspike_rampup=1 -Jspike_duration=10 -Jspike_at=15 -l _try/spike/try1.jtl -j _try/spike/try1.log
python -I skills/performance-testing/scripts/summarize_jtl.py _try/spike/try1.jtl --timeline 5
```

Chạy chính thức (sinh viên chạy; restart backend trước; `results/Spike/html` chưa có):

```
python skills/performance-testing/scripts/monitor_process.py --port 3000 --interval 5 --out results/Spike/monitor.csv
jmeter -n -t test-plans/23120061_Spike_20261201.jmx -l results/Spike/23120061_Spike_20261201.jtl -e -o results/Spike/html -j results/Spike/jmeter.log
```

### 5. Việc bước `review` và phân tích cần kiểm

- GĐ-01: Mở plan trong GUI, nạp `.jtl` chạy thử vào Response Time Graph, xem có vẽ được không.
- GĐ-02, GĐ-05: Nhóm đỉnh dừng đúng giây; nhóm nền có mẫu cả trước, trong và sau đỉnh; email `w3u` và `w3s` không trùng.
- Label nào có trên 20.000 mẫu thì percentile của HTML report chỉ tính trên 20.000 mẫu cuối (`03_results.md` mục Stress); lấy số từ `summarize_jtl.py`.

## File

File: `test-plans/23120061_Spike_20261201.jmx`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="23120061_Spike_20261201">
      <stringProp name="TestPlan.comments">W3 Khach moi dang ky roi mua. Spike: Nhom nen 50 thread (ramp-up 60 s, chay 480 s); nhom dinh 1950 thread (ramp-up 10 s, chay 70 s, delay 180 s), tong 2000 thread o dinh, vuot diem gay 1600 thread cua Stress (design/03_results.md). Moi nhom doc CSV rieng trong thread group de dinh dung het dong khong lam dung nhom nen.</stringProp>
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
      <boolProp name="TestPlan.tearDown_on_shutdown">true</boolProp>
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
        <collectionProp name="Arguments.arguments"/>
      </elementProp>
    </TestPlan>
    <hashTree>
      <ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults">
        <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
          <collectionProp name="Arguments.arguments"/>
        </elementProp>
        <stringProp name="HTTPSampler.domain">${__P(host,localhost)}</stringProp>
        <stringProp name="HTTPSampler.port">${__P(port,3000)}</stringProp>
        <stringProp name="HTTPSampler.protocol">http</stringProp>
        <stringProp name="HTTPSampler.contentEncoding">UTF-8</stringProp>
        <stringProp name="HTTPSampler.connect_timeout">5000</stringProp>
        <stringProp name="HTTPSampler.response_timeout">30000</stringProp>
      </ConfigTestElement>
      <hashTree/>
      <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="products.csv">
        <stringProp name="filename">../data/products.csv</stringProp>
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
      <TestFragmentController guiclass="TestFragmentControllerGui" testclass="TestFragmentController" testname="W3 customer journey (fragment)"/>
      <hashTree>
        <TransactionController guiclass="TransactionControllerGui" testclass="TransactionController" testname="TX W3 customer journey">
          <boolProp name="TransactionController.includeTimers">false</boolProp>
          <boolProp name="TransactionController.parent">false</boolProp>
        </TransactionController>
        <hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="POST /api/register">
            <stringProp name="HTTPSampler.path">/api/register</stringProp>
            <stringProp name="HTTPSampler.method">POST</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
              <collectionProp name="Arguments.arguments">
                <elementProp name="" elementType="HTTPArgument">
                  <boolProp name="HTTPArgument.always_encode">false</boolProp>
                  <stringProp name="Argument.value">{"name":"${name}","email":"${email}","password":"${password}"}</stringProp>
                  <stringProp name="Argument.metadata">=</stringProp>
                </elementProp>
              </collectionProp>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON headers">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Content-Type</stringProp>
                  <stringProp name="Header.value">application/json</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
            <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract user_id">
              <stringProp name="JSONPostProcessor.referenceNames">user_id</stringProp>
              <stringProp name="JSONPostProcessor.jsonPathExprs">$.id</stringProp>
              <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
              <stringProp name="JSONPostProcessor.defaultValues">USER_ID_NOT_FOUND</stringProp>
            </JSONPostProcessor>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: message, id (API spec 1.1)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">// One assertion per request: JMeter writes the first non-null assertion message to the .jtl
// (SampleResult.getFirstAssertionFailureMessage), and a passing JSON Assertion leaves &quot;&quot;, hiding a later failure.
def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (j.message != &apos;User registered successfully&apos;) err.add(&apos;message=&apos; + j.message)
  if (j.id == null) err.add(&apos;id missing&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 1-3 s after register">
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
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON headers">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Content-Type</stringProp>
                  <stringProp name="Header.value">application/json</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
            <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract token">
              <stringProp name="JSONPostProcessor.referenceNames">token</stringProp>
              <stringProp name="JSONPostProcessor.jsonPathExprs">$.token</stringProp>
              <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
              <stringProp name="JSONPostProcessor.defaultValues">TOKEN_NOT_FOUND</stringProp>
            </JSONPostProcessor>
            <hashTree/>
            <ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Status 200 (403 = locked, 401 = wrong credentials)">
              <collectionProp name="Asserion.test_strings">
                <stringProp name="49586">200</stringProp>
              </collectionProp>
              <stringProp name="Assertion.custom_message"></stringProp>
              <stringProp name="Assertion.test_field">Assertion.response_code</stringProp>
              <boolProp name="Assertion.assume_success">false</boolProp>
              <intProp name="Assertion.test_type">8</intProp>
            </ResponseAssertion>
            <hashTree/>
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: token, user.email, user.id (API spec 1.2)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (!j.token) err.add(&apos;token missing&apos;)
  if (String.valueOf(j.user?.email) != vars.get(&apos;email&apos;)) err.add(&apos;user.email=&apos; + j.user?.email + &apos; expected &apos; + vars.get(&apos;email&apos;))
  if (String.valueOf(j.user?.id) != vars.get(&apos;user_id&apos;)) err.add(&apos;user.id=&apos; + j.user?.id + &apos; expected &apos; + vars.get(&apos;user_id&apos;))
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET /api/users/me">
            <stringProp name="HTTPSampler.path">/api/users/me</stringProp>
            <stringProp name="HTTPSampler.method">GET</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
              <collectionProp name="Arguments.arguments"/>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Bearer token">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Authorization</stringProp>
                  <stringProp name="Header.value">Bearer ${token}</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: own id, email, name (FR-04)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (String.valueOf(j.id) != vars.get(&apos;user_id&apos;)) err.add(&apos;id=&apos; + j.id + &apos; expected &apos; + vars.get(&apos;user_id&apos;))
  if (j.email != vars.get(&apos;email&apos;)) err.add(&apos;email=&apos; + j.email + &apos; expected &apos; + vars.get(&apos;email&apos;))
  if (j.name != vars.get(&apos;name&apos;)) err.add(&apos;name=&apos; + j.name + &apos; expected &apos; + vars.get(&apos;name&apos;))
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 2-5 s after profile">
            <intProp name="ActionProcessor.action">1</intProp>
            <intProp name="ActionProcessor.target">0</intProp>
            <stringProp name="ActionProcessor.duration">0</stringProp>
          </TestAction>
          <hashTree>
            <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think 2-5 s">
              <stringProp name="ConstantTimer.delay">2000</stringProp>
              <stringProp name="RandomTimer.range">3000</stringProp>
            </UniformRandomTimer>
            <hashTree/>
          </hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET /api/products/:id">
            <stringProp name="HTTPSampler.path">/api/products/${view_id}</stringProp>
            <stringProp name="HTTPSampler.method">GET</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
              <collectionProp name="Arguments.arguments"/>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: id = view_id, name, price (FR-06)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (String.valueOf(j.id) != vars.get(&apos;view_id&apos;)) err.add(&apos;id=&apos; + j.id + &apos; expected &apos; + vars.get(&apos;view_id&apos;))
  if (j.name == null) err.add(&apos;name missing&apos;)
  if (j.price == null) err.add(&apos;price missing&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 2-5 s after first product">
            <intProp name="ActionProcessor.action">1</intProp>
            <intProp name="ActionProcessor.target">0</intProp>
            <stringProp name="ActionProcessor.duration">0</stringProp>
          </TestAction>
          <hashTree>
            <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think 2-5 s">
              <stringProp name="ConstantTimer.delay">2000</stringProp>
              <stringProp name="RandomTimer.range">3000</stringProp>
            </UniformRandomTimer>
            <hashTree/>
          </hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET /api/products/:id">
            <stringProp name="HTTPSampler.path">/api/products/${buy_id}</stringProp>
            <stringProp name="HTTPSampler.method">GET</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
              <collectionProp name="Arguments.arguments"/>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract buy_name">
              <stringProp name="JSONPostProcessor.referenceNames">buy_name</stringProp>
              <stringProp name="JSONPostProcessor.jsonPathExprs">$.name</stringProp>
              <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
              <stringProp name="JSONPostProcessor.defaultValues">NAME_NOT_FOUND</stringProp>
            </JSONPostProcessor>
            <hashTree/>
            <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract buy_price">
              <stringProp name="JSONPostProcessor.referenceNames">buy_price</stringProp>
              <stringProp name="JSONPostProcessor.jsonPathExprs">$.price</stringProp>
              <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
              <stringProp name="JSONPostProcessor.defaultValues">PRICE_NOT_FOUND</stringProp>
            </JSONPostProcessor>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: id = buy_id, name, price (FR-06)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (String.valueOf(j.id) != vars.get(&apos;buy_id&apos;)) err.add(&apos;id=&apos; + j.id + &apos; expected &apos; + vars.get(&apos;buy_id&apos;))
  if (j.name == null) err.add(&apos;name missing&apos;)
  if (j.price == null) err.add(&apos;price missing&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 2-5 s after second product">
            <intProp name="ActionProcessor.action">1</intProp>
            <intProp name="ActionProcessor.target">0</intProp>
            <stringProp name="ActionProcessor.duration">0</stringProp>
          </TestAction>
          <hashTree>
            <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think 2-5 s">
              <stringProp name="ConstantTimer.delay">2000</stringProp>
              <stringProp name="RandomTimer.range">3000</stringProp>
            </UniformRandomTimer>
            <hashTree/>
          </hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="POST /api/cart">
            <stringProp name="HTTPSampler.path">/api/cart</stringProp>
            <stringProp name="HTTPSampler.method">POST</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
              <collectionProp name="Arguments.arguments">
                <elementProp name="" elementType="HTTPArgument">
                  <boolProp name="HTTPArgument.always_encode">false</boolProp>
                  <stringProp name="Argument.value">{"id":${buy_id},"name":"${buy_name}","price":${buy_price},"quantity":${quantity}}</stringProp>
                  <stringProp name="Argument.metadata">=</stringProp>
                </elementProp>
              </collectionProp>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON and Bearer headers">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Content-Type</stringProp>
                  <stringProp name="Header.value">application/json</stringProp>
                </elementProp>
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Authorization</stringProp>
                  <stringProp name="Header.value">Bearer ${token}</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: message (CH-workload-05)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (j.message == null) err.add(&apos;message missing&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 2-5 s after cart">
            <intProp name="ActionProcessor.action">1</intProp>
            <intProp name="ActionProcessor.target">0</intProp>
            <stringProp name="ActionProcessor.duration">0</stringProp>
          </TestAction>
          <hashTree>
            <UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think 2-5 s">
              <stringProp name="ConstantTimer.delay">2000</stringProp>
              <stringProp name="RandomTimer.range">3000</stringProp>
            </UniformRandomTimer>
            <hashTree/>
          </hashTree>
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="POST /api/checkout">
            <stringProp name="HTTPSampler.path">/api/checkout</stringProp>
            <stringProp name="HTTPSampler.method">POST</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
              <collectionProp name="Arguments.arguments">
                <elementProp name="" elementType="HTTPArgument">
                  <boolProp name="HTTPArgument.always_encode">false</boolProp>
                  <stringProp name="Argument.value">{"total_amount":${__jexl3(${buy_price} * ${quantity},total_amount)},"shipping_address":"${shipping_address}"}</stringProp>
                  <stringProp name="Argument.metadata">=</stringProp>
                </elementProp>
              </collectionProp>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="JSON and Bearer headers">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Content-Type</stringProp>
                  <stringProp name="Header.value">application/json</stringProp>
                </elementProp>
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Authorization</stringProp>
                  <stringProp name="Header.value">Bearer ${token}</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
            <JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract order_id">
              <stringProp name="JSONPostProcessor.referenceNames">order_id</stringProp>
              <stringProp name="JSONPostProcessor.jsonPathExprs">$.orderId</stringProp>
              <stringProp name="JSONPostProcessor.match_numbers">1</stringProp>
              <stringProp name="JSONPostProcessor.defaultValues">ORDER_ID_NOT_FOUND</stringProp>
            </JSONPostProcessor>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: orderId (code behaviour, correlation only)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (j.orderId == null) err.add(&apos;orderId missing&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
          <TestAction guiclass="TestActionGui" testclass="TestAction" testname="Think 1-3 s after checkout">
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
          <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET /api/orders/:id">
            <stringProp name="HTTPSampler.path">/api/orders/${order_id}</stringProp>
            <stringProp name="HTTPSampler.method">GET</stringProp>
            <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
            <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
              <collectionProp name="Arguments.arguments"/>
            </elementProp>
          </HTTPSamplerProxy>
          <hashTree>
            <HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Bearer token">
              <collectionProp name="HeaderManager.headers">
                <elementProp name="" elementType="Header">
                  <stringProp name="Header.name">Authorization</stringProp>
                  <stringProp name="Header.value">Bearer ${token}</stringProp>
                </elementProp>
              </collectionProp>
            </HeaderManager>
            <hashTree/>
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
            <JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="Body: id, user_id, total_amount, status (FR-08, FR-10, FR-11)">
              <stringProp name="scriptLanguage">groovy</stringProp>
              <stringProp name="parameters"></stringProp>
              <stringProp name="filename"></stringProp>
              <stringProp name="cacheKey">true</stringProp>
              <stringProp name="script">def err = []
def j = null
try { j = new groovy.json.JsonSlurper().parseText(prev.getResponseDataAsString()) } catch (Exception e) { }
if (!(j instanceof Map)) {
  err.add(&apos;body is not a JSON object: &apos; + prev.getResponseDataAsString().take(80))
} else {
  if (String.valueOf(j.id) != vars.get(&apos;order_id&apos;)) err.add(&apos;id=&apos; + j.id + &apos; expected &apos; + vars.get(&apos;order_id&apos;))
  if (String.valueOf(j.user_id) != vars.get(&apos;user_id&apos;)) err.add(&apos;user_id=&apos; + j.user_id + &apos; expected &apos; + vars.get(&apos;user_id&apos;))
  if (String.valueOf(j.total_amount) != vars.get(&apos;total_amount&apos;)) err.add(&apos;total_amount=&apos; + j.total_amount + &apos; expected &apos; + vars.get(&apos;total_amount&apos;))
  if (j.status != &apos;pending&apos;) err.add(&apos;status=&apos; + j.status + &apos; expected pending&apos;)
}
if (err) { AssertionResult.setFailure(true); AssertionResult.setFailureMessage(err.join(&apos;; &apos;)) }</stringProp>
            </JSR223Assertion>
            <hashTree/>
          </hashTree>
        </hashTree>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Spike base">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(base_threads,50)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(base_rampup,60)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__P(base_duration,480)}</stringProp>
        <stringProp name="ThreadGroup.delay">0</stringProp>
      </ThreadGroup>
      <hashTree>
        <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="users.csv">
          <stringProp name="filename">../data/users.csv</stringProp>
          <stringProp name="fileEncoding">UTF-8</stringProp>
          <stringProp name="variableNames"></stringProp>
          <boolProp name="ignoreFirstLine">false</boolProp>
          <stringProp name="delimiter">,</stringProp>
          <boolProp name="quotedData">true</boolProp>
          <boolProp name="recycle">false</boolProp>
          <boolProp name="stopThread">true</boolProp>
          <stringProp name="shareMode">shareMode.all</stringProp>
        </CSVDataSet>
        <hashTree/>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-783930177">23120061_Spike_20261201</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Spike peak">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(spike_threads,1950)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(spike_rampup,10)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__P(spike_duration,70)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__P(spike_at,180)}</stringProp>
      </ThreadGroup>
      <hashTree>
        <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="users_spike.csv">
          <stringProp name="filename">../data/users_spike.csv</stringProp>
          <stringProp name="fileEncoding">UTF-8</stringProp>
          <stringProp name="variableNames"></stringProp>
          <boolProp name="ignoreFirstLine">false</boolProp>
          <stringProp name="delimiter">,</stringProp>
          <boolProp name="quotedData">true</boolProp>
          <boolProp name="recycle">false</boolProp>
          <boolProp name="stopThread">true</boolProp>
          <stringProp name="shareMode">shareMode.all</stringProp>
        </CSVDataSet>
        <hashTree/>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-783930177">23120061_Spike_20261201</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ResultCollector guiclass="RespTimeGraphVisualizer" testclass="ResultCollector" testname="Response Time Graph">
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
    </hashTree>
  </hashTree>
</jmeterTestPlan>
```
