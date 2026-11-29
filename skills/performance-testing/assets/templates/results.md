# <Workflow>: Kết quả chạy chính thức

## <Kịch bản>

- Plan: `<plans>/<tên>.jmx` (commit `<hash>`)
- Chạy: <YYYY-MM-DD HH:MM> đến <HH:MM>, người chạy: <MSSV>
- Reset trước khi chạy: <Các bước đã làm>
- Máy lúc chạy: <Ứng dụng còn mở; JMeter và hệ thống chung máy hay không>
- Bằng chứng: `<results>/<Kịch bản>/<tên>.jtl`, `html/`, `monitor.csv`, ảnh <tên ảnh>

### Số liệu

Lệnh: `summarize_jtl.py <jtl> --exclude-thread "^setUp" --timeline <n>`; đối chiếu `statistics.json`: <Khớp / lệch ở ...>

<Bảng theo label, dán từ script>

### So với ngưỡng

| Tiêu chí | Ngưỡng (`01_workload.md`) | Thực tế | Kết luận |
|---|---|---|---|
| p95 tổng | <ms> | <ms> | Đạt / Không đạt |
| Error % | <%> | <%> | Đạt / Không đạt |

### Lỗi

<Bảng lỗi theo label, mã, thông báo; phân loại: Do hệ thống sai đặc tả (issue), do quá tải, do phía máy chạy JMeter>

### Tài nguyên

Lệnh: `monitor_process.py --summary <monitor.csv>`

<CPU trung bình / cao nhất, Private MB đầu / cuối / cao nhất, xu hướng MB/phút>

### Nhận xét

- <Chỉ dựa trên số liệu ở trên; nguyên nhân chưa có bằng chứng ghi "giả thuyết">

## Ngưỡng endurance

| Chỉ số | Giá trị | Lấy từ |
|---|---|---|
| RPS ổn định tối đa | <số> | <Kịch bản, khoảng thời gian, lệnh> |
| p95 tại mức đó | <ms> | |
| Error % tại mức đó | <%> | |
| Trần bộ nhớ (Private MB) | <số> | <monitor.csv của kịch bản nào> |
| Xu hướng bộ nhớ khi soak | <MB/phút> | |
