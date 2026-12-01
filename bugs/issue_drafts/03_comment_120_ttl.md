Bổ sung sau khi kiểm lại log (Task 2, S-80 trong analysis/04_analysis.md):

- Plan bật "Same user on each iteration" nên JMeter giữ kết nối qua các vòng; kết nối chỉ mở lại khi hết hạn (`httpclient4.time_to_live` mặc định 60.000 ms) hoặc khi lỗi.
- Trong Spike, kết nối mới bùng hai đợt: Giây 180 đến 189 (119 đến 170 mỗi giây, nhóm đỉnh vào) và giây 239 đến 249 (nhiều nhất 142 ở giây 249), cách nhau đúng 60 giây.
- Vì vậy một phần cơn từ chối kết nối là do khoảng 1.950 kết nối của JMeter hết hạn cùng lúc và phải mở lại đúng lúc backend đã chậm (p95 khoảng 3 giây từ giây 235). Lần Stress chính thức giữ 2.000 kết nối mà không bị từ chối.
- Phần thuộc backend vẫn giữ nguyên: Thời gian phản hồi tăng vọt từ giây 235, và backend không trả 429/503 để client biết lùi lại. Severity giữ `medium`.
