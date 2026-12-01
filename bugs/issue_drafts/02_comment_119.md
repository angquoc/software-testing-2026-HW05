HW05, workflow W3 (23120061): Số liệu thêm từ plan khác, máy khác (Windows 11, i7-12700H 20 luồng, RAM 15,7 GB, Node.js 24.11.0, JMeter 5.6.3 cùng máy; backend `85af3ba` bật lại trước mỗi lần chạy). Workflow W3 mỗi vòng có 4 thao tác ghi (đăng ký, đăng nhập, thêm giỏ, thanh toán) và think-time 1 đến 5 giây giữa các bước.

**Stress** (`23120061_Stress_20261130.jmx`, `-Jstep_threads=400`, 01/12/2026 02:15:15, `results/Stress/23120061_Stress_20261130.jtl`): Thời gian phản hồi gãy ở 1.600 thread, không do lỗi.

| Bậc (90 giây đủ tải) | Thread | RPS | p95 Tổng (ms) | Lỗi | CPU `node.exe` một lõi, trung bình |
|---|---|---|---|---|---|
| 3 | 1200 | 525 | 125 | 0% | 28,2% |
| 4 | 1600 | 571 | 1.850 | 0% | 30,0% |
| 5 | 2000 | 629 | 3.304 | 0,26% | 42,0% |

- Thread tăng 33% (bậc 3 lên 4) thì RPS chỉ tăng 9% và p95 tăng gần 15 lần; CPU của `node.exe` vẫn khoảng 30% một lõi. Ảnh Task Manager ở bậc 5 có cột Disk toàn máy 69%, `node` ghi 5,3 MB/s. Khớp với nghẽn ở đường ghi xuống đĩa như issue này nêu; mình chưa chạy lại với WAL để xác nhận.
- Khi tải về 100 thread (pha hồi phục), p95 về 5 ms, 0 lỗi: Ở máy này backend không kẹt lại sau khi giảm tải.

**Soak** (`23120061_Load_20261130.jmx`, `-Jthreads=960 -Jrampup=120 -Jduration=720`, 10:03:23, `results/Soak/23120061_Load_20261130.jtl`): 10 phút giữ ở 960 thread (khoảng 425 RPS), **không** thấy thông lượng giảm một nửa như issue này: RPS mỗi phút 422 đến 428, 0 lỗi trên 281.012 request. Có chậm dần nhẹ giữa 5 phút đầu và 5 phút cuối: p50 Tổng 2 → 6 ms, p95 30 → 34 ms, CPU `node.exe` 22,9% → 29,9% một lõi. Khác với issue này có thể do workflow W3 có think-time nên tốc độ ghi mỗi thread thấp hơn.

Số liệu đầy đủ: [03_results.md](https://github.com/angquoc/software-testing-2026-HW05/blob/main/design/03_results.md) mục Stress và Soak.

Bậc 1.600 thread (`results/Stress/stress_step4_1600.png`):

<img width="2558" height="1360" alt="stress_step4_1600" src="https://github.com/user-attachments/assets/e5721d01-4753-4df3-b87d-a148cb065501" />

Bậc 2.000 thread, Task Manager có cột Disk 69% (`results/Stress/stress_step5_2000.png`):

<img width="2558" height="1360" alt="stress_step5_2000" src="https://github.com/user-attachments/assets/8411db56-08b6-4278-bdde-52a67aab97c5" />
