# Hardware report: Máy chạy kiểm thử hiệu năng HW05

Mọi lần chạy chính thức (Load, Stress, Spike, Soak) chạy trên một máy duy nhất: JMeter và backend EShop chạy chung máy, gọi nhau qua `localhost:3000`.

- Hostname: `LAPTOP-HH13KAN9` (trùng hostname của các bài trước)
- Ảnh `dxdiag`: `hardware/dxdiag_system.png` (trang System)
- Lấy thông số: 2026-12-01, bằng PowerShell (`Get-CimInstance Win32_ComputerSystem`, `Win32_OperatingSystem`, `Win32_Processor`, `Win32_PhysicalMemory`, `Get-PhysicalDisk`) và lệnh phiên bản của từng công cụ

## Phần cứng

| Thành phần | Giá trị |
|---|---|
| Máy | Lenovo Legion 5 15IAH7H (model `82RB`), BIOS `J2CN57WW` |
| CPU | 12th Gen Intel Core i7-12700H: 14 nhân, 20 luồng, xung cơ bản 2,3 GHz |
| RAM | 16 GB (2 thanh 8 GB Samsung, 4800 MT/s); Windows nhận 15,73 GB |
| Ổ đĩa | SSD NVMe SK hynix `HFS512GEJ9X115N`, 512 GB; dự án, JMeter ghi `.jtl` và DB SQLite của backend cùng nằm trên ổ này |
| GPU | Intel Iris Xe Graphics; NVIDIA GeForce RTX 3060 Laptop GPU (không dùng khi kiểm thử) |

## Phần mềm

| Thành phần | Phiên bản | Ghi chú |
|---|---|---|
| Hệ điều hành | Windows 11 Home Single Language, 64-bit, build 26300 | |
| Apache JMeter | 5.6.3 | Chạy non-GUI; heap mặc định của `jmeter.bat`: `-Xms1g -Xmx1g -XX:MaxMetaspaceSize=256m` |
| Java | 21.0.10 LTS (Java HotSpot 64-Bit Server VM) | Chạy JMeter |
| Node.js | 24.11.0 | Chạy backend EShop (`node server.js`), một tiến trình |
| Backend EShop | `eshop-sut` commit `85af3ba`; Express 5.2.1, sqlite3 6.0.1, jsonwebtoken 9.0.3 (bản đã cài trong `node_modules`) | DB SQLite một file, seed lại mỗi lần bật backend |
| Python | 3.12.0 (pandas, numpy, psutil) | Chạy `monitor_process.py` (đo CPU, RAM của `node.exe` mỗi 5 giây) và `summarize_jtl.py` |
| Theo dõi tài nguyên | Task Manager, tab Processes (cột PID, CPU, Memory) | Quay cùng khung hình với cửa sổ JMeter |

## Điều kiện chạy

- JMeter (bộ sinh tải) và backend dùng chung CPU, RAM và ổ đĩa. Vì vậy số đo là ngưỡng của cả máy này khi vừa sinh tải vừa phục vụ, không phải ngưỡng riêng của backend.
- Lúc chạy chỉ mở các cửa sổ PowerShell (backend, monitor, JMeter), Task Manager và công cụ quay màn hình; các tiến trình nền của Windows vẫn chạy. Giờ chạy và bước reset của từng lần ghi ở `design/03_results.md`.
- Ở mức tải cao nhất (2000 thread, Stress và Spike), tiến trình Java của JMeter dùng khoảng 1,4 GB RAM (Task Manager trong ảnh `results/Stress/stress_step5_2000.png`); `jmeter.log` không có `OutOfMemoryError`.
