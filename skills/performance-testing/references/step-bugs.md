# Bước `bugs`: Báo bug và vấn đề hiệu năng

Đầu ra: Issue trên repo nhóm (sinh viên cho phép), `bugs/bug_report.md` (mẫu `assets/templates/bug_report.md`), ảnh trong `bugs/screenshots/`.

## Quy trình

1. **Gom phát hiện** từ `02_review.md` (lỗi do hệ thống khi chạy thử), `03_results.md`, `04_analysis.md`: Lỗi chức năng (mã lỗi, response sai đặc tả, crash) và vấn đề hiệu năng (p95 vượt ngưỡng, error % cao, RAM tăng không dừng).
2. **Tìm issue cũ** trên repo nhóm: `gh issue list -R <repo> --state all --search "<từ khóa>"`, đọc issue gần giống. Đã có thì đề xuất **bình luận** thêm bằng chứng dưới tải vào issue đó, không tạo trùng.
3. **Bảng đề xuất** cho sinh viên: Phát hiện, bằng chứng (label, số dòng lỗi trong `.jtl`, mã, thông báo), issue cũ nếu có, đề xuất (tạo mới / bình luận / bỏ), severity theo thang của dự án. Dừng chờ chốt.
4. **Soạn nội dung** theo template issue và quy ước tiêu đề, label của dự án: Điều kiện, bước tái hiện (request cụ thể, tải lúc xảy ra), kết quả mong đợi (câu đặc tả), kết quả thực tế (số liệu, response), tên plan, số thread, tên `.jtl`. Tái hiện được bằng một request đơn lẻ (curl tới `localhost`) thì ghi lệnh và kết quả.
5. **Ảnh:** Ảnh do sinh viên chụp (HTML report, listener, Task Manager, response lỗi). AI không tạo ảnh giả lập.
6. **Đăng:** Đưa lệnh `gh issue create` / `gh issue comment` cho sinh viên, hoặc tự chạy khi sinh viên cho phép rõ ràng từng lệnh. Ảnh kéo thả vào issue trên GitHub (gh không tải ảnh lên được).
7. **Bug report:** Bảng các phát hiện, số issue, link; ảnh trang Issues.

Commit: `[<phạm vi>][bugs] Report bugs found under load` (theo quy ước dự án).
