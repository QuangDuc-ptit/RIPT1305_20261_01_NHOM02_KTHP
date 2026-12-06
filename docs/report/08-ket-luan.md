# Chương 8. Kết luận

Bài tập đã xây dựng và kiểm chứng một mô hình tích hợp dữ liệu giữa hai ứng dụng độc lập. Academic và LMS sử dụng hai database MySQL riêng, còn Sync Service đóng vai trò trung gian trao đổi dữ liệu qua HTTP API. Quyền sở hữu hồ sơ sinh viên được đặt tại Academic; LMS nhận bản sao theo hợp đồng dữ liệu thay vì tự cập nhật ngược nguồn.

Các kịch bản được ghi nhận bao gồm cập nhật email SV002 tại Academic và kiểm tra giá trị sau đồng bộ ở LMS; chạy full sync lặp để quan sát `SKIPPED`; thêm SV013 và xác nhận LMS trả bản ghi mới; mô phỏng LMS trả 503; sau khi khôi phục, chạy `--retry-failed` để cập nhật SV002 và bỏ qua các bản ghi đã khớp. Log cuối ghi nhận 13 lỗi retryable trong lượt LMS down, sau đó một thành công và 12 bản ghi bỏ qua ở lượt chạy bù. Kiểm tra cuối cho thấy email SV002/SV013 được đối chiếu trùng nhau và hai bảng có 13 dòng.

Kết quả minh họa rằng xử lý Data Silos cần nhiều hơn một kết nối mạng: hệ thống phải có chủ sở hữu dữ liệu, hợp đồng API, validate, quy tắc so sánh, xử lý lỗi và bằng chứng kiểm tra. Với quy mô bài tập, middleware REST API và log JSONL tạo được luồng dễ quan sát, chạy lại. Tuy nhiên, đây là mô hình local, chạy theo lượt; nó chưa có hàng đợi bền vững, tự động hóa lịch, đồng bộ hai chiều hay kiểm thử hiệu năng. Các giới hạn này cần được cân nhắc trước khi áp dụng cho môi trường vận hành thực.

Qua bài tập, nhóm có một ví dụ thực tế để giải thích cách xác định nguồn dữ liệu có thẩm quyền và cách thử lại đồng bộ khi đích tạm thời không sẵn sàng. Để sử dụng trong môi trường rộng hơn, cần bổ sung quản trị secret, giám sát, chính sách lưu trữ log, phiên bản hóa contract và chiến lược xử lý thay đổi/xung đột.

> **Điểm cần nắm khi vấn đáp**
> - Tích hợp thành công được chứng minh bằng dữ liệu đọc lại ở LMS và log, không chỉ bằng request trả 200.
> - Academic là Source of Truth theo quyền sở hữu hồ sơ trong bài toán.
> - Retry/JSONL xử lý được tình huống demo nhưng chưa thay thế nền tảng hàng đợi production.
