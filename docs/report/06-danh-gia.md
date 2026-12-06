# Chương 6. Đánh giá, hạn chế và hướng mở rộng

## 6.1. Đánh giá theo yêu cầu

**Bảng 6.1. Đối chiếu kết quả với yêu cầu đề tài**

| Yêu cầu | Bằng chứng triển khai/kiểm thử | Đánh giá |
|---|---|---|
| Trình bày tích hợp hệ thống, Data Silos, Data Ownership, Connection/Integration, cơ chế đồng bộ và nguồn dữ liệu có thẩm quyền | Chương 2 và tài liệu lý thuyết; Academic được chọn làm nguồn hồ sơ, Sync truyền một chiều sang LMS | Đáp ứng về nội dung |
| Xây dựng Academic và LMS với database riêng | `academic_db.students` và `lms.lms_users`; hai API chạy riêng ở cổng 5001/5002 | Đáp ứng |
| Chuyển cập nhật qua API hoặc chương trình trung gian và có log | Sync gọi API HTTP và ghi trạng thái JSONL | Đáp ứng |
| Có ít nhất 10 sinh viên và thể hiện thay đổi trước/sau | Hai database kết thúc với 13 dòng; ảnh PUT/Synch/LMS GET thể hiện cập nhật SV002 | Đáp ứng; baseline được mô tả là trước kịch bản đổi email, không phải trước lượt sync đầu |
| Thử lỗi hệ thống đích hoặc dữ liệu không hợp lệ | LMS giả lập 503; Sync ghi 13 lỗi retryable và chạy bù thành công. Test tự động còn kiểm tra email sai định dạng | Đáp ứng |
| Giải thích nguồn dữ liệu gốc | Chương 2–3 xác định Academic là Source of Truth và giải thích theo Data Ownership | Đáp ứng |

Demo cục bộ chứng minh cập nhật email, thêm SV013, bỏ qua dữ liệu khớp, xử lý 503 và chạy bù. Không có benchmark hoặc kiểm thử tải để kết luận về hiệu năng quy mô lớn.

## 6.2. Hạn chế đã biết

1. **Một chiều và chạy thủ công:** Chưa có xử lý xung đột ngược, scheduler hay event bus; dữ liệu đích có thể trễ đến lượt chạy tiếp.
2. **Không có broker:** JSONL hỗ trợ theo dõi/chạy bù cục bộ nhưng không có lưu trữ thông điệp phân tán, nhiều consumer, dead-letter queue hoặc cảnh báo.
3. **Khả năng mở rộng hạn chế:** Full sync gọi LMS cho từng hồ sơ; pagination, batching và tối ưu tải lớn chưa có. Không có đồng bộ xóa/tombstone.
4. **Kiểm thử giới hạn:** Có năm unit test Sync nhưng không có bộ test tích hợp tương đương cho cả hai API. Lỗi live được thử với simulate-down; email sai định dạng chỉ được kiểm chứng bằng unit test, không có ảnh Postman.
5. **An toàn và schema:** Chưa có secret manager, rotation, TLS, phân quyền nhiều vai trò, audit log bảo vệ hay WSGI production. Schema Academic rộng hơn LMS ở một số cột nên contract, validate và test cần theo sát thay đổi.

Đây là các giới hạn phạm vi quan sát được; bài tập không đo độ sẵn sàng hay hiệu năng production.

## 6.3. Hướng mở rộng

- **Tự động hóa và bền vững:** Thêm scheduler/checkpoint hoặc queue/outbox để phát sự kiện, xử lý bất đồng bộ và replay có kiểm soát.
- **Mở rộng dữ liệu:** Đánh giá CDC, pagination, batching, version/event ID, giới hạn tốc độ và đối soát theo quy mô.
- **Tăng độ an toàn:** Bổ sung secret manager, TLS, phân quyền, lưu trữ log và che dữ liệu phù hợp.
- **Tăng kiểm chứng:** Thêm contract/integration tests và bài kiểm tra tải, lỗi, phục hồi có ngưỡng định trước.
- **Quản trị thay đổi:** Phiên bản hóa contract, xử lý schema mới, xóa hồ sơ và cập nhật đồng thời theo quy tắc nghiệp vụ.

Hướng mở rộng nên theo nhu cầu vận hành. Với 13 bản ghi giả lập, kiến trúc hiện tại đủ để quan sát luồng tích hợp; broker không cần thiết nếu chưa có yêu cầu bất đồng bộ hoặc tải lớn.

> **Điểm cần nắm khi vấn đáp**
> - Kết quả đạt yêu cầu của mô hình thử nghiệm nhưng không phải bằng chứng về hiệu năng production.
> - Luồng một chiều phản ánh quyền sở hữu hồ sơ; muốn đồng bộ hai chiều phải có chính sách xung đột.
> - JSONL log chạy bù hữu ích cho demo nhưng không thay thế message queue bền vững.
> - Unit test email sai định dạng có; ảnh lỗi live là tình huống LMS trả 503.
