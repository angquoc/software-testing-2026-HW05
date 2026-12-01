# Demo nhóm auth-heavy của W3 plan: Test plan DemoAuth (bản AI)

- Bước: `plan`, kịch bản DemoAuth (kiểu Load)
- Thời gian tạo: 2026-12-01 15:44 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: `demo/auth-heavy/01_workload.md`; `demo/auth-heavy/02_review.md` mục Dữ liệu; plan nền `test-plans/23120061_Load_20261130.jmx` (bản đã review, commit `9c0ed1e`); `references/jmeter-patterns.md` mục 10 (listener)
- Cách dựng: Chép nguyên dòng 1 đến 262 của plan nền (tới hết think-time sau `GET /api/users/me`), đổi các chỗ ở mục 4, rồi đóng Transaction Controller, thread group và thêm listener. Ngày trong tên plan lấy bằng `date +%Y%m%d` (`20261201`)
- Đã sửa trước khi giao: Không
- Kiểm tĩnh: `check_jmx.py check --no-name-check` 0 ERROR, 0 WARN; kiểm cùng 3 plan Task 1: Không trùng loại listener; XML đọc được bằng `xml.etree`
- WARN còn lại: `check_jmx.py format` báo 2 WARN "chữ thường sau dấu hai chấm" (GĐ-02 và dòng thread group ở mục 1), sau dấu hai chấm là đường dẫn và biểu thức `__P` có cách viết cố định nên để nguyên

## Giả định

- GĐ-01: Aggregate Graph (`StatGraphVisualizer`) chỉ cần `saveConfig` và `filename` như các listener khác trong `jmeter-patterns.md` mục 10; cài đặt biểu đồ (cột nào vẽ, kích thước) lấy mặc định khi mở trong GUI. Chưa mở thử; bước `review` kiểm plan mở được trong GUI và listener nạp được `.jtl`.
- GĐ-02: `../data/users.csv` tính từ thư mục chứa plan (`demo/auth-heavy/test-plans/`), trỏ tới `demo/auth-heavy/data/users.csv`, dù gọi `jmeter` từ thư mục gốc `HW05` (`jmeter-patterns.md` mục 5; plan Load W3 đã chạy được theo cách này).
- GĐ-03: Ba JSR223 Assertion giữ nguyên văn plan nền, kể cả comment ở assertion đầu giải thích vì sao gom một assertion mỗi request.

## Câu hỏi cho sinh viên

Không có. Các quyết định ảnh hưởng tới plan đã chốt ở `01_workload.md` (đăng nhập mỗi vòng, có TX, `__P`, listener) và `02_review.md` mục Dữ liệu.

## 1. Tóm tắt plan

- Test Plan `23120061_DemoAuth_20261201` (`serialize_threadgroups` = `false`, `functional_mode` = `false`)
  - HTTP Request Defaults: `${__P(host,localhost)}`, `${__P(port,3000)}`, `http`, `contentEncoding` UTF-8, timeout kết nối 5000 ms, timeout phản hồi 30000 ms
  - CSV Data Set `users.csv`: `../data/users.csv`, UTF-8, tên biến từ dòng đầu, `quotedData` = `true`, `recycle` = `false`, `stopThread` = `true`, `shareMode.all`
  - Thread Group `DemoAuth users`: `${__P(threads,100)}` thread, ramp-up `${__P(rampup,60)}`, `duration` `${__P(duration,240)}`, `delay` 0, lặp vô hạn, `on_sample_error` = `startnextloop`
    - Transaction Controller `TX DemoAuth journey` (`includeTimers` = `false`, `parent` = `false`)
      - `POST /api/register`: Body `{"name":"${name}","email":"${email}","password":"${password}"}`
        - Header Manager `JSON headers`: `Content-Type: application/json`
        - JSON Extractor `Extract user_id`: `$.id`, mặc định `USER_ID_NOT_FOUND`
        - Response Assertion `Status 200`
        - JSR223 Assertion `Body: message, id (API spec 1.1)`
      - Flow Control Action `Think 1-3 s after register`
        - Uniform Random Timer `Think 1-3 s`: 1000 ms + 0 đến 2000 ms
      - `POST /api/login`: Body `{"email":"${email}","password":"${password}"}`
        - Header Manager `JSON headers`: `Content-Type: application/json`
        - JSON Extractor `Extract token`: `$.token`, mặc định `TOKEN_NOT_FOUND`
        - Response Assertion `Status 200 (403 = locked, 401 = wrong credentials)`
        - JSR223 Assertion `Body: token, user.email, user.id (API spec 1.2)`
      - `GET /api/users/me`
        - Header Manager `Bearer token`: `Authorization: Bearer ${token}`
        - Response Assertion `Status 200`
        - JSR223 Assertion `Body: own id, email, name (FR-04)`
      - Flow Control Action `Think 2-5 s after profile`
        - Uniform Random Timer `Think 2-5 s`: 2000 ms + 0 đến 3000 ms
  - Aggregate Graph (`StatGraphVisualizer`), `error_logging` = `false`, `filename` trống

## 2. Ánh xạ với `01_workload.md`

| `01_workload.md` | Phần tử trong plan |
|---|---|
| Mục 1, bước 1 đến 3: Label, header, dữ liệu vào, lấy ra | 3 HTTP Request cùng tên label; Header Manager trong từng request; JSON Extractor `user_id`, `token` |
| Mục 1, bảng assertion | Response Assertion mã 200 và một JSR223 Assertion mỗi request: Bước 1 kiểm `message`, có `id`; bước 2 kiểm có `token`, `user.email` = `${email}`, `user.id` = `${user_id}`; bước 3 kiểm `id`, `email`, `name` |
| Mục 3: `startnextloop`, think-time sau bước 1 và 3, TX | `on_sample_error` của thread group; 2 Flow Control Action; Transaction Controller bao cả vòng |
| Mục 5: 100 thread, ramp-up 60, `duration` 240 | `__P(threads,100)`, `__P(rampup,60)`, `__P(duration,240)` |
| Mục 6: Ngưỡng | Không đặt trong plan (không Duration Assertion); so ở bước `run` |
| Mục 7: Aggregate Graph | `ResultCollector` `StatGraphVisualizer` |
| Mục 8: Email không lặp | CSV `recycle` = `false`, `stopThread` = `true` |
| `02_review.md` mục Dữ liệu: Cấu hình CSV Data Set | Khớp từng thuộc tính |

## 3. Lệnh chạy

Chạy thử (bước `review`, sau khi restart backend; ghi vào `_try/`, không vào `demo/auth-heavy/results/`), từ thư mục gốc `HW05`:

```
jmeter -n -t demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx -Jthreads=2 -Jrampup=2 -Jduration=30 -l _try/demoauth/try1.jtl -j _try/demoauth/try1.log
```

Chạy chính thức (bước `run`, sinh viên chạy; `demo/auth-heavy/results/DemoAuth/html` chưa được tồn tại):

```
jmeter -n -t demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx -l demo/auth-heavy/results/DemoAuth/23120061_DemoAuth_20261201.jtl -e -o demo/auth-heavy/results/DemoAuth/html -j demo/auth-heavy/results/DemoAuth/jmeter.log
```

## 4. Khác với plan nền

| Chỗ | Plan Load W3 | Plan DemoAuth | Căn cứ |
|---|---|---|---|
| `testname` của Test Plan, comment | `23120061_Load_20261130`, mô tả W3 | `23120061_DemoAuth_20261201`, mô tả demo | `WORKFLOW.md` mục 2 |
| `products.csv` | Có | Bỏ | `01_workload.md` mục 1: Không có bước sản phẩm |
| Tên thread group | `W3 customers` | `DemoAuth users` | |
| Ramp-up, `duration` mặc định | 120, 420 | 60, 240 | `01_workload.md` mục 5 |
| Tên TX | `TX W3 customer journey` | `TX DemoAuth journey` | `01_workload.md` CH-workload-03 |
| Request sau think-time 2 đến 5 giây | Bước 4 đến 8 (sản phẩm, giỏ, checkout, đơn) | Không có; hết vòng | `01_workload.md` mục 1, 3 |
| Listener | Aggregate Report | Aggregate Graph | `01_workload.md` mục 7 |

Mọi phần tử còn lại (HTTP Request Defaults, CSV `users.csv`, 3 request, header, extractor, assertion, 2 think-time) giống hệt plan nền từng dòng.

## 5. Plan

File: `demo/auth-heavy/test-plans/23120061_DemoAuth_20261201.jmx`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="23120061_DemoAuth_20261201">
      <stringProp name="TestPlan.comments">Demo skill: Nhom auth-heavy cua W3 (register, login, users/me). Kieu Load: 100 thread, ramp-up 60 s, giu 180 s (duration 240 s) (demo/auth-heavy/01_workload.md muc 5).</stringProp>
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
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="DemoAuth users">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(threads,100)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(rampup,60)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__P(duration,240)}</stringProp>
        <stringProp name="ThreadGroup.delay">0</stringProp>
      </ThreadGroup>
      <hashTree>
        <TransactionController guiclass="TransactionControllerGui" testclass="TransactionController" testname="TX DemoAuth journey">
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
        </hashTree>
      </hashTree>
      <ResultCollector guiclass="StatGraphVisualizer" testclass="ResultCollector" testname="Aggregate Graph">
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
