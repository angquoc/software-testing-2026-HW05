# W3 Khách mới đăng ký rồi mua plan: Test plan Stress (bản AI)

- Bước: `plan`, kịch bản Stress
- Thời gian tạo: 2026-11-30 23:37 (UTC+7)
- Công cụ: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`), skill `performance-testing`
- Căn cứ: Plan nền `test-plans/23120061_Load_20261130.jmx` bản đã review (commit `9c0ed1e`); `design/01_workload.md` mục 5, 6, 7; `design/02_review.md` mục Load; `design/03_results.md` mục Load; quyết định của sinh viên: Workflow đặt trong Test Fragment và gọi bằng Module Controller (1b), mang sang mọi sửa của plan Load (2)
- Cách sinh: Script cắt nguyên văn phần đầu (TestPlan, HTTP Request Defaults, 2 CSV Data Set) và khối `TX W3 customer journey` (dòng 64 đến 568) của plan Load, đặt khối TX vào Test Fragment, thêm 6 thread group và listener. Đã kiểm bằng `diff`: Khối TX giống từng ký tự với plan Load
- Đã sửa trước khi giao: Không. Đã kiểm bằng script mỗi phần tử có đúng một `hashTree` đi sau. Chưa chạy plan vào hệ thống
- WARN còn lại (`check_jmx.py check`): 6 WARN "Thread group ... không có timer": Think-time nằm trong Test Fragment, script kiểm không đi theo Module Controller. 1 WARN View Results Tree: Cảnh báo luôn bật với loại listener này; plan đặt `error_logging` = `true` (chỉ giữ mẫu lỗi) và chạy non-GUI (D2)

## Giả định

- GĐ-01: Module Controller tìm Test Fragment theo đường dẫn tên `Test Plan` / `23120061_Stress_20261130` / `W3 customer journey (fragment)`, trong đó `Test Plan` là nút gốc của cây JMeter, như cách JMeter lưu `ModuleController.node_path`. Chưa chạy thử. Nếu sai, `jmeter.log` sẽ báo lỗi và không có mẫu nào.
- GĐ-02: Test Fragment ở cấp Test Plan không tự chạy; chỉ chạy khi được Module Controller gọi.
- GĐ-03: `${__jexl3(${__P(step_len,120)} * n)}` trong `delay` và `duration` của Thread Group được tính đúng khi nhóm bắt đầu. Plan Load chỉ dùng `__P` ở các ô này; `__jexl3` lồng `__P` chưa chạy thử ở đây.
- GĐ-04: Mọi phần tử trong khối TX (CSV theo vòng, extractor, JSR223 Assertion, think-time) hoạt động như ở plan Load khi chạy qua Module Controller; label trong `.jtl` giữ nguyên, cột `threadName` ghi tên thread group (`Stress step 1 1-1`, ..., `Recovery 1-1`).
- GĐ-05: Hai CSV Data Set ở cấp Test Plan với `shareMode.all` dùng chung một con trỏ cho cả 6 thread group, nên email không lặp giữa các bậc.
- GĐ-06: 1000 thread của JMeter nằm trong heap mặc định 1 GB (`01_workload.md` mục 5, chưa chạy thử).

## Câu hỏi cho sinh viên

Không có câu hỏi mới. Tới 1000 thread mà chưa gãy thì tăng bằng `-J` ở bước `review`, theo `01_workload.md` mục 5 (GĐ-03 của bước `workload`).

## Nội dung

### 1. Cây phần tử

- TestPlan `23120061_Stress_20261130` (`serialize_threadgroups` = `false`)
  - HTTP Request Defaults, CSV Data Set `users.csv`, `products.csv`: Giống plan Load
  - Test Fragment `W3 customer journey (fragment)`
    - Transaction Controller `TX W3 customer journey` và toàn bộ 8 request, 6 think-time, extractor, Response Assertion mã 200, JSR223 Assertion: Giống plan Load đã review
  - Thread Group `Stress step 1` đến `Stress step 5`: Mỗi nhóm `${__P(step_threads,200)}` thread, ramp-up `${__P(step_rampup,30)}`, lặp vô hạn, lỗi thì `startnextloop`
    - Module Controller `Run W3 customer journey (fragment)`
  - Thread Group `Recovery`: `${__P(recovery_threads,100)}` thread, ramp-up `${__P(recovery_rampup,30)}`, duration `${__P(recovery_duration,120)}`
    - Module Controller `Run W3 customer journey (fragment)`
  - View Results Tree (errors only): `ViewResultsFullVisualizer`, `error_logging` = `true`

### 2. Lịch chạy (giá trị mặc định)

| Thread group | `delay` (giây) | `duration` (giây) | Chạy từ giây đến giây | Đủ tải | Thread cộng dồn khi đủ tải |
|---|---|---|---|---|---|
| Stress step 1 | 0 | 600 | 0 đến 600 | 30 đến 120 | 200 |
| Stress step 2 | 120 | 480 | 120 đến 600 | 150 đến 240 | 400 |
| Stress step 3 | 240 | 360 | 240 đến 600 | 270 đến 360 | 600 |
| Stress step 4 | 360 | 240 | 360 đến 600 | 390 đến 480 | 800 |
| Stress step 5 | 480 | 120 | 480 đến 600 | 510 đến 600 | 1000 |
| Recovery | 615 | 120 | 615 đến 735 | 645 đến 735 | 100 |

`delay` của bậc i là `step_len × (i − 1)`, `duration` là `step_len × (6 − i)`, nên mọi bậc cùng kết thúc ở `step_len × 5` = 600 giây. Nhóm hồi phục bắt đầu ở `step_len × 5 + recovery_gap` = 615 giây.

### 3. Ánh xạ với `01_workload.md`

| `01_workload.md` | Phần tử trong plan |
|---|---|
| Mục 1, 3: Workflow, header, assertion, think-time | Khối TX trong Test Fragment, cắt nguyên văn từ plan Load đã review |
| Mục 5, Stress: 5 bậc 200 thread, ramp-up 30, mỗi bậc 120 giây, cùng kết thúc ở giây 600 | 5 Thread Group, `delay` và `duration` tính từ `step_len` |
| Mục 5, Stress: Hồi phục 100 thread, `delay` 615, duration 120 | Thread Group `Recovery` |
| Mục 5: Mọi tham số qua `__P` | `step_threads`, `step_rampup`, `step_len`, `recovery_threads`, `recovery_rampup`, `recovery_gap`, `recovery_duration` |
| Mục 6, Stress: Điểm gãy theo bậc, cách gãy, hồi phục | Cột `threadName` cho biết bậc; View Results Tree giữ mẫu lỗi để xem cách gãy |
| Mục 7, listener Stress | View Results Tree, chỉ hiện lỗi |
| Mục 8, email không lặp | CSV `users.csv` dùng chung cho 6 nhóm, `recycle` = `false`, `stopThread` = `true` (khoảng 20.000 vòng, CSV có 50.000 dòng) |

### 4. Lệnh chạy

Chạy thử (bước `review`; restart backend trước): 2 thread mỗi nhóm, mỗi bậc 10 giây, hồi phục từ giây 55 tới 65.

```
jmeter -n -t test-plans/23120061_Stress_20261130.jmx -Jstep_threads=2 -Jstep_rampup=2 -Jstep_len=10 -Jrecovery_threads=2 -Jrecovery_rampup=2 -Jrecovery_gap=5 -Jrecovery_duration=10 -l _try/stress/try1.jtl -j _try/stress/try1.log
python -I skills/performance-testing/scripts/summarize_jtl.py _try/stress/try1.jtl --timeline 5
```

Chạy chính thức (sinh viên chạy; restart backend trước; `results/Stress/html` chưa có):

```
python skills/performance-testing/scripts/monitor_process.py --port 3000 --interval 5 --out results/Stress/monitor.csv
jmeter -n -t test-plans/23120061_Stress_20261130.jmx -l results/Stress/23120061_Stress_20261130.jtl -e -o results/Stress/html -j results/Stress/jmeter.log
```

### 5. Việc bước `review` cần kiểm

- GĐ-01, GĐ-02: Module Controller tìm được Test Fragment; Test Fragment không tự chạy thêm một lần.
- GĐ-03: Mẫu đầu của mỗi nhóm bắt đầu đúng `delay`; mọi bậc dừng cùng lúc (xem `timeStamp` theo `threadName`).
- GĐ-04, GĐ-05: Label như plan Load, email không lặp giữa các nhóm, 0 lỗi khi chạy thử nhỏ.

## File

File: `test-plans/23120061_Stress_20261130.jmx`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="23120061_Stress_20261130">
      <stringProp name="TestPlan.comments">W3 Khach moi dang ky roi mua. Stress: 5 bac x 200 thread (ramp-up 30 s, moi bac 120 s, delay 0/120/240/360/480 s, cung ket thuc o giay 600), roi nhom hoi phuc 100 thread tu giay 615 trong 120 s (design/01_workload.md muc 5). Workflow nam trong Test Fragment, moi thread group goi bang Module Controller.</stringProp>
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
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Stress step 1">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(step_threads,200)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(step_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__jexl3(${__P(step_len,120)} * 5)}</stringProp>
        <stringProp name="ThreadGroup.delay">0</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Stress step 2">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(step_threads,200)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(step_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__jexl3(${__P(step_len,120)} * 4)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__jexl3(${__P(step_len,120)} * 1)}</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Stress step 3">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(step_threads,200)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(step_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__jexl3(${__P(step_len,120)} * 3)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__jexl3(${__P(step_len,120)} * 2)}</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Stress step 4">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(step_threads,200)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(step_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__jexl3(${__P(step_len,120)} * 2)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__jexl3(${__P(step_len,120)} * 3)}</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Stress step 5">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(step_threads,200)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(step_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__jexl3(${__P(step_len,120)} * 1)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__jexl3(${__P(step_len,120)} * 4)}</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Recovery">
        <stringProp name="ThreadGroup.on_sample_error">startnextloop</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">${__P(recovery_threads,100)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(recovery_rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__P(recovery_duration,120)}</stringProp>
        <stringProp name="ThreadGroup.delay">${__jexl3(${__P(step_len,120)} * 5 + ${__P(recovery_gap,15)})}</stringProp>
      </ThreadGroup>
      <hashTree>
        <ModuleController guiclass="ModuleControllerGui" testclass="ModuleController" testname="Run W3 customer journey (fragment)">
          <collectionProp name="ModuleController.node_path">
            <stringProp name="764597751">Test Plan</stringProp>
            <stringProp name="-1122594264">23120061_Stress_20261130</stringProp>
            <stringProp name="-1927059153">W3 customer journey (fragment)</stringProp>
          </collectionProp>
        </ModuleController>
        <hashTree/>
      </hashTree>
      <ResultCollector guiclass="ViewResultsFullVisualizer" testclass="ResultCollector" testname="View Results Tree (errors only)">
        <boolProp name="ResultCollector.error_logging">true</boolProp>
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
