# Chương 1. Giới thiệu và bài toán

## 1.1. Bối cảnh

Trong một tổ chức, các ứng dụng chuyên biệt thường lưu những phần dữ liệu có liên quan. Academic quản lý hồ sơ sinh viên, còn LMS cần một phần hồ sơ để vận hành tài khoản học tập. Cơ sở dữ liệu riêng giúp mỗi hệ thống phục vụ đúng nghiệp vụ, nhưng cũng tạo nguy cơ dữ liệu bị tách biệt.

Nếu cập nhật không được truyền đi, một hệ thống có thể giữ thông tin cũ; khi đó các bên khó xác định giá trị nào có thẩm quyền. Đây là biểu hiện của Data Silos và bất nhất dữ liệu cần một quy trình tích hợp có quy tắc.

Bài tập lớn xây dựng một mô hình thử nghiệm gồm Academic và LMS. Hai ứng dụng có API Flask riêng, chạy lần lượt tại cổng 5001 và 5002, và sử dụng hai database MySQL riêng là `academic_db` và `lms`. Một chương trình trung gian, Sync Service, trao đổi dữ liệu với hai API qua HTTP. Cách tổ chức này cho phép quan sát rõ ranh giới giữa các ứng dụng, quyền sở hữu dữ liệu và kết quả đồng bộ.

## 1.2. Phát biểu bài toán

Academic quản lý hồ sơ sinh viên và được chọn làm nơi có thẩm quyền đối với dữ liệu hồ sơ. LMS cần một bản ghi tương ứng để phục vụ nghiệp vụ học tập, nhưng không tự nhận quyền sửa nguồn dữ liệu Academic. Khi email được thay đổi tại Academic, LMS có thể vẫn lưu email trước đó nếu chưa có cơ chế truyền cập nhật.

Bài toán là đồng bộ một chiều từ Academic sang LMS qua API/trình trung gian và ghi trạng thái từng bản ghi. Quy trình cần xử lý bản ghi mới, thay đổi, đã khớp và cho phép chạy bù lỗi tạm thời sau khi LMS phục hồi.

Demo ghi nhận Data Silos qua cập nhật email SV003 tại Academic trong khi LMS vẫn giữ giá trị cũ, sau đó đồng bộ và đối chiếu lại; thêm SV013; chạy lặp; và mô phỏng LMS trả HTTP 503 trước khi chạy retry sau phục hồi. SV002 được đổi email riêng trước kịch bản retry. Ảnh baseline ghi nhận dữ liệu ban đầu; lượt đồng bộ baseline đầu tiên có kết quả 12 `SUCCESS`. Chi tiết minh chứng nằm ở Chương 5.

## 1.3. Mục tiêu

Mục tiêu tổng quát là thiết kế, triển khai và kiểm chứng một mô hình tích hợp dữ liệu giữa hai ứng dụng độc lập, qua đó minh họa cách giảm bất nhất do Data Silos mà vẫn giữ quyền sở hữu dữ liệu rõ ràng.

Các mục tiêu cụ thể gồm:

1. Tạo hai dịch vụ mẫu Academic và LMS, mỗi dịch vụ sử dụng database MySQL riêng.
2. Xác lập Academic là nguồn dữ liệu có thẩm quyền đối với hồ sơ sinh viên; LMS tiếp nhận dữ liệu đồng bộ.
3. Xây dựng Sync Service sử dụng API HTTP để lấy, kiểm tra, đối chiếu và gửi dữ liệu.
4. Ghi log kết quả theo các trạng thái thành công, thất bại hoặc bỏ qua; hỗ trợ chạy bù một số lỗi mạng hoặc lỗi HTTP 5xx có thể thử lại.
5. Kiểm chứng một cập nhật email, bản ghi mới, tính idempotent khi đồng bộ lặp và tình huống LMS tạm thời không sẵn sàng.
6. Đối chiếu kết quả trên hai database và ghi nhận bằng chứng có thể dùng để chạy lại demo.

## 1.4. Phạm vi và giả định

Phạm vi là mô hình cục bộ với dữ liệu giả lập: hai API Flask và hai database MySQL riêng, cùng Sync Service chạy từ dòng lệnh. Sync trao đổi qua HTTP, không truy cập trực tiếp hai database.

Luồng đồng bộ một chiều; chưa có phân giải xung đột hai chiều, message broker, CDC hay lịch chạy nền. Outage được giả lập trong ứng dụng, không phải sự cố hạ tầng production.

Ảnh chụp và dữ liệu trong báo cáo chỉ minh họa bản ghi giả lập. Các giá trị tên và email được dùng trong ứng dụng mẫu, không được xem là thông tin cá nhân thực.

## 1.5. Phương pháp thực hiện

Nhóm khảo sát API và schema, xác định Data Ownership rồi triển khai theo hợp đồng chung. Kiểm chứng kết hợp Postman (HTTP), MySQL Workbench (dữ liệu lưu) và terminal/JSONL (kết quả từng lượt).

Kịch bản gồm baseline, cập nhật SV003 để quan sát Data Silos trước và sau đồng bộ, chạy lặp, thêm SV013, đổi email SV002 để kiểm tra lỗi 503 giả lập và retry sau phục hồi. Kết quả được đối chiếu với log và 33 ảnh trong `docs/evidence/`.

## 1.6. Bố cục báo cáo

Chương 2 trình bày lý thuyết; Chương 3 phân tích và thiết kế; Chương 4 mô tả triển khai; Chương 5 tổng hợp kiểm thử; Chương 6 đánh giá; Chương 7 hướng dẫn chạy lại; Chương 8 kết luận. Tài liệu tham khảo và phụ lục ở cuối báo cáo.

> **Điểm cần nắm khi vấn đáp**
> - Academic sở hữu hồ sơ sinh viên; LMS nhận dữ liệu sao chép để phục vụ nghiệp vụ học tập.
> - Hai API và hai database độc lập được nối bằng Sync Service qua HTTP.
> - Demo tập trung vào cập nhật, bản ghi mới, đồng bộ lặp và khôi phục sau lỗi 503.
> - Ảnh baseline ghi nhận dữ liệu khởi tạo; ảnh lượt sync đầu tiên cho thấy 12 bản ghi được đồng bộ thành công.
