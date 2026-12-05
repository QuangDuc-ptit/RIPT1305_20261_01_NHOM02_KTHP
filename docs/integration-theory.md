# Cơ sở lý thuyết: tích hợp hệ thống

## Connection và Integration

**Connection** là khả năng hai hệ thống liên lạc được, ví dụ Sync Service gửi
HTTP request đến Academic và LMS. **Integration** đi xa hơn: dữ liệu được ánh
xạ theo hợp đồng chung, kiểm tra tính hợp lệ, đồng bộ theo quy tắc nghiệp vụ,
xử lý lỗi và có thể đối chiếu kết quả. Demo của nhóm là tích hợp ứng dụng qua
REST API, không chỉ là kết nối mạng.

## Data Silos và nguồn dữ liệu gốc

Data Silos xuất hiện khi mỗi hệ thống lưu dữ liệu riêng và không tự chia sẻ
cập nhật. Academic và LMS có database độc lập nên email hoặc trạng thái sinh
viên có thể khác nhau. Trong bài này, Academic là **Source of Truth** vì đây là
hệ thống quản lý hồ sơ sinh viên; LMS nhận bản sao phục vụ học tập. Đồng bộ
một chiều tránh xung đột ghi hai nơi và giữ quyền sở hữu dữ liệu rõ ràng.

## Các cách tích hợp

| Cách làm | Đặc điểm | Đánh đổi |
|---|---|---|
| Gọi API trực tiếp | Gửi request đồng bộ giữa các ứng dụng | Đơn giản, phản hồi nhanh; phụ thuộc độ sẵn sàng của hệ thống nhận |
| ETL/batch | Trích xuất, biến đổi, nạp theo lô hoặc lịch | Hợp với khối lượng lớn; dữ liệu trễ hơn và thường cần nền tảng xử lý |
| Message queue/event | Producer phát sự kiện, consumer xử lý bất đồng bộ | Giảm phụ thuộc thời gian thực và hấp thụ tải; cần broker, giám sát và xử lý sự kiện lặp |

Nhóm chọn REST API trực tiếp qua Sync Service để phù hợp quy mô demo và dễ
quan sát request/response. Retry có giới hạn, log và chạy bù giúp xử lý sự cố
tạm thời; queue/CDC là hướng mở rộng nếu cần độ tin cậy và thông lượng cao hơn.

## Full, incremental và idempotency

- **Full sync** lấy toàn bộ bản ghi; dễ khởi tạo hoặc đối soát nhưng tốn request.
- **Incremental sync** lọc theo `updated_at` và chỉ lấy bản ghi thay đổi; giảm
  tải nhưng phụ thuộc timestamp được cập nhật chính xác.
- **Idempotency** nghĩa là phát lại cùng một dữ liệu không tạo thêm bản ghi
  trùng hoặc làm sai trạng thái cuối. LMS dùng upsert theo MSSV; Sync đọc dữ
  liệu LMS trước và ghi `SKIPPED` nếu hai bên đã giống nhau.
- Nếu LMS tạm dừng, Sync retry giới hạn, lưu payload lỗi có thể thử lại; sau
  khi LMS hoạt động, chạy bù mà không phải nhập lại dữ liệu thủ công.

Hệ thống hiện đồng bộ một chiều. Đồng bộ hai chiều cần thêm quy tắc phân xử
xung đột, quyền sở hữu từng trường, phát hiện vòng lặp và xử lý cập nhật đồng
thời nên không nằm trong phạm vi demo.
