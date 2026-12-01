# HW05-AI: Performance Testing on EShop (Software Testing 2026)

Sinh viên: Nguyễn Thị Ánh Ngọc
MSSV: 23120061

SUT: [EShop](https://github.com/ttbhanh/eshop-sut), backend API cổng 3000 (commit `85af3ba`)

Công cụ: Apache JMeter 5.6.3, Java 21.0.10

Repo: https://github.com/angquoc/software-testing-2026-HW05

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `report.md` / `report.pdf` | Báo cáo chính: Báo cáo performance test, Task 2 (AI phân tích log), Task 3 (đề xuất Continuous Performance Testing), AI Critique, AI Audit Report |
| `design/` | Workload model và tham số từng kịch bản: Bản AI nguyên văn (`ai_raw/`), bản review có bảng "Thay đổi so với bản AI" |
| `test-plans/` | 3 test plan JMeter đặt tên `23120061_{Load,Stress,Spike}_YYYYMMDD.jmx` |
| `data/` | File CSV dữ liệu cho test plan |
| `results/` | Mỗi kịch bản một thư mục (`Load/`, `Stress/`, `Spike/`, `Soak/`): File `.jtl` nguyên bản, HTML report của JMeter, ảnh JMeter cùng Task Manager |
| `hardware/` | Ảnh dxdiag, bảng cấu hình máy |
| `bugs/` | Bug report, liên kết tới GitHub Issues của nhóm, ảnh trang Issues |
| `analysis/` | Task 2: Bản AI phân tích `.jtl` nguyên văn (`ai_raw/`), các chỗ AI đọc sai và giá trị đúng, đề xuất tối ưu feasible hay hallucinated |
| `ci-proposal/` | Task 3: Mô hình Continuous Performance Testing, flow chart |
| `skills/` | Agent Skill `performance-testing` |
| `demo/` | Kết quả dùng Agent Skill trong video demo (nhóm auth-heavy của W3) |
| `WORKFLOW.md` | Quy trình làm bài: Nguồn được đọc, thư mục, môi trường, cách reset, commit |
| `forms/` | [AI-02] Audit Report, [AI-03] Disclosure, [AI-05] Privacy Checklist |
| `tools/` | Script hỗ trợ (xuất prompt log, xuất PDF, đóng gói) |
| `git_log.txt` | Git commit log (chỉ có trong file nộp) |
| `prompt_log.md` / `.pdf` | Prompt log có timestamp (chỉ có trong file nộp, không đưa lên repo) |

## Workflow đã chọn

W3: Khách mới đăng ký rồi mua. Phân công trong nhóm ở mục 7.1 README repo nhóm [software-testing-2026-HW02-group](https://github.com/angquoc/software-testing-2026-HW02-group).

| Nhóm endpoint | Endpoint |
|---|---|
| Auth-heavy | `POST /api/register`, `POST /api/login`, `GET /api/users/me` |
| Read-heavy | `GET /api/products/:id`, `GET /api/orders/:id` |
| Transactional | `POST /api/cart`, `POST /api/checkout` |

## Test Summary Report

| Kịch bản | Test plan | Listener | Thread | Thời gian chạy | Số request | Error % | p95 (ms) | RPS |
|---|---|---|---|---|---|---|---|---|
| Load | `23120061_Load_20261130.jmx` | Aggregate Report | 100 | 420,0 giây | 16.036 | 0,00 | 4 (label cao nhất 6) | 38,20 (pha giữ 44,28) |
| Stress | `23120061_Stress_20261130.jmx` | View Results Tree (chỉ lỗi) | 400 tới 2.000 (5 bậc), rồi 100 | 735,8 giây | 266.312 | 0,06 | 2.175 | 362,02 (bậc 3: 524,86) |
| Spike | `23120061_Spike_20261201.jmx` | Response Time Graph | Nền 50, đỉnh 2.000 | 480,0 giây | 91.348 | 34,85 | 1.298,5 | 190,42 |
| Soak | `23120061_Load_20261130.jmx` (`-J`) | Aggregate Report | 960 | 720,3 giây (giữ 10 phút) | 281.012 | 0,00 | 31 (pha giữ 32) | 390,25 (pha giữ 424,92) |

Số lấy từ `design/03_results.md` (dòng Tổng của cả lần chạy, không gồm dòng Transaction Controller). Chi tiết từng kịch bản: `report.md` mục 2.

Nhóm endpoint đã phủ: Auth-heavy, read-heavy, transactional (cả 3 kịch bản).

Ngưỡng endurance: Trên máy `LAPTOP-HH13KAN9` (JMeter chạy chung máy), W3 ổn định tối đa 524,86 RPS (Stress bậc 3, 1.200 thread, p95 Tổng 125 ms, 0% lỗi). Ở 960 thread hệ thống giữ được 424,92 RPS trong 10 phút (Soak, p95 Tổng 32 ms, 0% lỗi) và gãy ở 1.600 thread (p95 Tổng 1.850 ms). Trần Private của `node.exe` là 240,6 MB (Stress) và 219,6 MB (Soak), xu hướng Soak +0,73 MB/phút.

Bug / performance issue: 3.

- 2 vấn đề hiệu năng ở Task 1: Issue mới [#120](https://github.com/angquoc/software-testing-2026-HW02-group/issues/120) (Spike, Connection refused, medium); bình luận vào [#119](https://github.com/angquoc/software-testing-2026-HW02-group/issues/119#issuecomment-7300314551) (gãy ở 1.600 thread, low).
- 1 bug chức năng từ demo Agent Skill: [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121) (login và `GET /api/users/me` trả mật khẩu dạng rõ, high).

## Video demo

| Nội dung | Link |
|---|---|
| Task 1: Chạy Load, Stress, Spike cùng resource monitor | https://youtu.be/7GAUesWjteo |
| Agent Skill | https://youtu.be/5yI5K0j8Lkg |

## Self-Assessment

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1: Load testing | 30 | 30 |
| 2 | Task 1: Stress testing | 20 | 20 |
| 3 | Task 1: Spike testing | 20 | 20 |
| 4 | Task 2: AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | 10 |
| 5 | Task 3: Continuous Performance Testing proposal (G9.6) | 10 | 10 |
| 6 | Agent Skills | 10 | 10 |
| | Total | 100 | 100 |
