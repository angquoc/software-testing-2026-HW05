# Bước `run`: Chạy chính thức và tóm tắt

Đầu ra: `<results>/<Kịch bản>/` (do sinh viên chạy), mục của kịch bản trong `<work>/03_results.md` (mẫu `assets/templates/results.md`).

## Checklist trước khi chạy (đưa cho sinh viên, chờ xác nhận)

1. Plan đã review và commit; `check_jmx.py check` không ERROR.
2. Hệ thống: Bật lại hoặc reset theo dự án; khóa tài khoản đã reset; ghi các bước đã làm (đề yêu cầu ghi bước reset giữa các lần chạy).
3. Máy: Tắt ứng dụng nặng không cần thiết, cắm sạc, tắt chế độ ngủ; ghi lại ứng dụng còn mở.
4. Resource monitor: Task Manager mở, thấy tiến trình backend; khung hình có cả JMeter (hoặc cửa sổ lệnh JMeter) và Task Manager. Chỉnh trước khi quay và nhìn lại một lần (lần Load của W3 ngày 30/11 quay xong mới thấy sai):
   - Bật backend trước, rồi mở tab Processes và gõ tên tiến trình backend (ví dụ `node`) vào ô tìm kiếm để chỉ còn dòng đó. Tab này có sẵn cột CPU (một chữ số thập phân) và Memory (MB).
   - Kiểm chỉ còn một tiến trình backend: Ứng dụng khác cũng có thể chạy `node.exe`. Muốn khớp với `monitor_process.py` thì chuột phải tiêu đề cột, tick PID.
   - Không dùng tab Details với cột "Working set delta" (hiện mức thay đổi, sắp theo cột này thì các dòng nhảy liên tục). Trên máy thử (Windows 11 build 26300), đổi cột ở tab Details không có tác dụng.
5. Video: Đọc dự án (`WORKFLOW.md`, đề) xem có bắt buộc quay lần chạy chính thức không. Bắt buộc thì nói rõ là **phải** bật quay trước khi chạy lệnh (quay lại sau nghĩa là phải chạy lại), không ghi "nếu muốn". Không rõ thì hỏi sinh viên.
6. Thư mục `<results>/<Kịch bản>/html` chưa có (JMeter cần thư mục trống).
7. Bật `monitor_process.py` trong cửa sổ riêng **trước** JMeter, không dùng `--duration` (JMeter khởi động mất khoảng 10 giây); dừng bằng Ctrl+C sau khi JMeter in "end of run".
8. Ghi giờ bắt đầu.

## Lệnh

```
python <skill>/scripts/monitor_process.py --port <cổng> --interval 5 --out <results>/<Kịch bản>/monitor.csv
jmeter -n -t <plans>/<tên>.jmx -l <results>/<Kịch bản>/<tên>.jtl -e -o <results>/<Kịch bản>/html -j <results>/<Kịch bản>/jmeter.log
```

Chụp ảnh JMeter (cửa sổ lệnh hoặc GUI) cùng Task Manager **trong lúc** đang chạy, ở lúc tải cao nhất. Sau khi chạy, mở plan trong GUI, nạp `.jtl` vào listener của plan và chụp (ảnh của loại listener đề yêu cầu).

## Tóm tắt (AI)

1. `summarize_jtl.py <jtl> --compare-stats <html>/statistics.json` (không có `--exclude-thread`, để đối chiếu được với HTML report). Lệch thì báo, không tự sửa.
2. `summarize_jtl.py <jtl> --exclude-thread "^setUp" --timeline 30` (hoặc độ dài khoảng hợp với thời lượng) cho số liệu của tải chính.
3. `monitor_process.py --summary <monitor.csv>`.
4. Viết nháp mục của kịch bản trong `03_results.md`: Thời gian chạy, tham số, bảng số liệu (dán từ script, ghi lệnh đã dùng), so với ngưỡng (Đạt / Không đạt từng tiêu chí), lỗi theo loại, tài nguyên, nhận xét. Mỗi nhận xét chỉ dựa trên số liệu đã in; không suy ra nguyên nhân khi chưa có bằng chứng, ghi thành giả thuyết.
5. Dừng chờ sinh viên chốt.

## Ngưỡng endurance (soak, hoặc từ stress)

- **RPS ổn định tối đa:** RPS của khoảng thời gian cao nhất mà p95 và error % còn trong ngưỡng, lấy từ bảng "Theo thời gian" của stress; soak xác nhận hệ thống giữ được mức đó (hoặc thấp hơn) suốt 10 đến 15 phút.
- **Trần bộ nhớ:** Private MB cao nhất trong `monitor.csv`, và xu hướng MB/phút (tăng đều là dấu hiệu rò rỉ hoặc dữ liệu tích lũy).
- **p95 tại ngưỡng** và **error %** tại ngưỡng.
- Ghi bằng số, kèm khoảng thời gian và lệnh đã tính.

Commit: Kết quả chạy `[<Kịch bản>][run] Add <kịch bản> run logs, HTML report and screenshots`; tóm tắt `[<Kịch bản>][result] Record <kịch bản> results` (theo quy ước dự án). AI không tạo, không sửa file trong `<results>`.
