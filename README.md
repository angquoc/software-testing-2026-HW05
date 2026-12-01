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
| Load | | | | | | | | |
| Stress | | | | | | | | |
| Spike | | | | | | | | |
| Soak | | | | | | | | |

Nhóm endpoint đã phủ: Auth-heavy, read-heavy, transactional (cả 3 kịch bản).

Ngưỡng endurance (soak 10 đến 15 phút): Cập nhật sau khi chạy.

Bug / performance issue: Cập nhật sau khi chạy.

## Video demo

| Nội dung | Link |
|---|---|
| Task 1: Chạy Load, Stress, Spike cùng resource monitor | https://youtu.be/7GAUesWjteo |
| Agent Skill | https://youtu.be/5yI5K0j8Lkg |

## Self-Assessment

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1: Load testing | 30 | |
| 2 | Task 1: Stress testing | 20 | |
| 3 | Task 1: Spike testing | 20 | |
| 4 | Task 2: AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | |
| 5 | Task 3: Continuous Performance Testing proposal (G9.6) | 10 | |
| 6 | Agent Skills | 10 | |
| | **Total** | **100** | |
