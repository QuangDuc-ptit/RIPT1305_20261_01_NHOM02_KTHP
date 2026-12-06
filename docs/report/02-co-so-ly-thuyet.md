# Chương 2. Cơ sở lý thuyết

## 2.1. Tích hợp hệ thống

Tích hợp hệ thống (System Integration) tổ chức việc trao đổi dữ liệu hoặc thông điệp giữa các ứng dụng theo giao ước nghiệp vụ. Ngoài kết nối mạng, các bên cần thống nhất định danh, cấu trúc, chuyển đổi, quyền sở hữu, xử lý lỗi và kiểm chứng. Các mẫu tích hợp chuyên ngành đề cập đến giao tiếp, chuyển đổi, điều phối và độ tin cậy [1].

Trong mô hình của nhóm, Academic và LMS là hai ứng dụng Flask chạy riêng, mỗi ứng dụng kết nối đến một database MySQL riêng. Sync Service đóng vai trò trung gian: nó đọc hồ sơ qua API Academic, đối chiếu bản ghi LMS qua API, rồi gửi yêu cầu upsert khi cần. Hợp đồng về sáu trường dữ liệu sinh viên và envelope JSON giúp hai bên diễn giải cùng một thông tin theo quy ước chung.

## 2.2. Data Silos và nguyên nhân bất nhất

Data Silos là tình trạng dữ liệu nằm rải rác ở các ứng dụng hoặc đơn vị mà thiếu cơ chế chia sẻ phù hợp. Nhiều database không tự thân là lỗi; bất nhất phát sinh khi bản sao không được cập nhật, thiếu nguồn có thẩm quyền hoặc không thể theo dõi và khôi phục quá trình truyền. Hệ thống phân tán cần lựa chọn mức nhất quán và độ tin cậy theo yêu cầu [3].

Một số nguyên nhân thường gặp gồm:

- **Cập nhật độc lập:** người dùng sửa cùng một thông tin tại một ứng dụng, còn ứng dụng khác không được thông báo.
- **Thiếu giao ước chung:** các hệ thống đặt tên trường, kiểu dữ liệu, định dạng thời gian hoặc quy tắc định danh khác nhau.
- **Sao chép không có quy trình kiểm soát:** dữ liệu được nhập thủ công hoặc chuyển theo lô mà không đối chiếu số bản ghi và nội dung.
- **Lỗi truyền không được lưu vết:** khi đích không sẵn sàng, bản cập nhật có thể bị bỏ quên nếu không ghi nhận trạng thái và khả năng thử lại.
- **Không xác định chủ sở hữu dữ liệu:** nhiều hệ thống có thể cùng sửa một trường nhưng thiếu quy tắc giải quyết khác biệt.

Trong bài toán này, hồ sơ sinh viên được lưu ở Academic và tài khoản phục vụ học tập ở LMS. Nếu email thay đổi tại Academic trong khi LMS giữ email cũ, hai bản sao không còn nhất quán. Việc đồng bộ cần chuyển đúng bản ghi theo MSSV và cho phép kiểm tra rằng LMS thực sự đã nhận thay đổi.

## 2.3. Data Ownership và Source of Truth

Data Ownership xác định bên chịu trách nhiệm tạo, duy trì và bảo đảm chất lượng một miền dữ liệu. Source of Truth là nguồn được chọn làm chuẩn khi đọc hoặc phân xử giá trị. Một hệ thống có thể sở hữu một số trường, còn hệ thống khác sở hữu các trường nghiệp vụ khác.

Academic là nguồn có thẩm quyền cho hồ sơ; Sync truyền email hiện tại sang LMS theo MSSV. Luồng một chiều làm rõ trách nhiệm và không cần phân xử hai giá trị cùng thay đổi.

Đây là quy ước của mô hình, không khẳng định Academic luôn là nguồn đúng. Dữ liệu LMS như tiến độ học tập cần chủ sở hữu và luồng riêng, ngoài payload demo.

## 2.4. Connection và Integration

**Connection** là khả năng liên lạc, chẳng hạn gửi HTTP request tới dịch vụ khác. Thành công chỉ chứng minh dịch vụ phản hồi tại thời điểm đó.

**Integration** bổ sung quy tắc dữ liệu và phối hợp nghiệp vụ. Demo cần đọc envelope, validate, so sánh theo MSSV, chuẩn hóa timestamp, PUT tới LMS, ghi trạng thái và xác minh dữ liệu; chỉ có hai API phản hồi là chưa đủ.

## 2.5. Các cơ chế đồng bộ

### 2.5.1. Full sync và batch

Full sync lấy toàn bộ bản ghi từ nguồn trong một lượt rồi kiểm tra từng bản ghi ở đích. Cách này thuận tiện cho khởi tạo, đối soát hoặc quy mô nhỏ; đổi lại số request và thời gian chạy tăng theo số bản ghi. Trong repository, `--full` gọi `GET /students` không có bộ lọc `updated_after`, sau đó lần lượt đối chiếu từng người dùng tại LMS. Lệnh được nhóm chạy thủ công; repository không cấu hình bộ lập lịch để tự chạy liên tục.

### 2.5.2. Incremental sync

Incremental sync lấy các bản ghi sau mốc `updated_after`; Academic và Sync hỗ trợ tham số này. Cách làm giảm dữ liệu truyền nhưng phụ thuộc timestamp đúng, múi giờ nhất quán và mốc không bỏ sót bản ghi.

### 2.5.3. REST API đồng bộ

REST API sử dụng các phương thức HTTP để thao tác tài nguyên. Trong hợp đồng của nhóm, GET đọc danh sách hoặc một người dùng; PUT gửi bản ghi đầy đủ để LMS upsert theo MSSV; POST `/admin/simulate_down` điều khiển trạng thái giả lập phục vụ kiểm thử. Trao đổi diễn ra theo request/response, vì vậy Sync biết phản hồi HTTP trong cùng lượt chạy. RFC 9110 định nghĩa ngữ nghĩa các phương thức HTTP; việc API cụ thể có upsert hay không vẫn do hợp đồng ứng dụng quy định [2].

### 2.5.4. Message queue và event-driven

Event-driven phát sự kiện khi dữ liệu đổi để consumer xử lý bất đồng bộ; broker có thể đệm tải và giảm phụ thuộc vào trạng thái tức thời của đích. Đổi lại, cần quản lý định danh, gửi lặp, backlog và vận hành broker. Demo không dùng cơ chế này.

## 2.6. So sánh phương án tích hợp

**Bảng 2.1. So sánh các phương án tích hợp cho bài toán**

| Phương án | Độ phức tạp | Độ trễ | Chịu lỗi | Mức phù hợp với bài toán |
|---|---|---|---|---|
| Gọi API trực tiếp từ Academic sang LMS | Thấp ở quy mô nhỏ; phụ thuộc chặt vào API đích | Thấp khi LMS sẵn sàng | Academic phải tự xử lý lỗi LMS; khó cô lập trách nhiệm tích hợp | Có thể dùng cho thử nghiệm đơn giản nhưng làm nghiệp vụ Academic phụ thuộc trực tiếp vào LMS |
| ETL hoặc batch theo lịch | Trung bình; cần quy tắc trích xuất, biến đổi, nạp và vận hành lịch | Theo chu kỳ chạy; có độ trễ giữa hai lần | Có thể chạy lại theo lô nếu lưu checkpoint và lỗi đúng cách | Hữu ích khi dữ liệu nhiều hoặc đã có nền tảng ETL; vượt quá nhu cầu demo |
| Message queue/event-driven | Cao hơn; cần broker, consumer, quản lý vòng đời thông điệp | Gần thời gian thực nếu consumer hoạt động | Tốt khi broker lưu thông điệp bền vững và consumer có retry/DLQ | Phù hợp khi cần bất đồng bộ, tải lớn hoặc nhiều subscriber; không có broker trong phạm vi hiện tại |
| Middleware gọi REST API theo lô | Trung bình; cần chương trình điều phối, hợp đồng, log và cấu hình | Đồng bộ theo từng lượt chạy; request/response tức thời trong lượt đó | Có retry giới hạn và log để chạy bù; không có hàng đợi bền vững độc lập | Phù hợp với hai hệ thống, 13 bản ghi và yêu cầu quan sát rõ luồng trong bài tập |

Nhóm chọn phương án cuối: Sync Service làm middleware, gọi Academic và LMS qua REST API trong từng lượt chạy. Lựa chọn này giữ cho ứng dụng nguồn và đích không truy cập trực tiếp database của nhau, đồng thời làm rõ nơi đặt validate, so sánh, retry và log. Đây là sự đánh đổi có chủ ý: triển khai nhỏ và dễ kiểm chứng, nhưng không có tính tự động theo sự kiện hoặc đảm bảo lưu thông điệp như một broker.

## 2.7. Idempotency và upsert

Idempotency nghĩa là chạy lại cùng trạng thái nguồn không làm sai trạng thái đích hoặc tạo bản ghi trùng. PUT thường phù hợp với thao tác lặp, nhưng hành vi cụ thể phụ thuộc hợp đồng API [2].

Sync đọc LMS, chuẩn hóa và so sánh sáu trường `mssv`, `full_name`, `email`, `class`, `status`, `updated_at`. Bản ghi khớp được `SKIPPED`; bản ghi mới hoặc khác được PUT. LMS upsert theo MSSV nên gửi lại không tạo hàng trùng; lượt lặp thử nghiệm ghi 12 `SKIPPED`.

Idempotency của ứng dụng không đồng nghĩa mọi request đều không có tác dụng phụ. Nó phụ thuộc quy tắc định danh, cách chuẩn hóa và trường đem so sánh. Vì timestamp là một trong sáu trường, khác biệt thời gian có thể khiến một bản ghi được cập nhật dù các trường nghiệp vụ khác giống nhau.

## 2.8. Retry, lỗi và khả năng chạy bù

Lỗi mạng/HTTP 5xx có thể tạm thời nên Sync thử lại hữu hạn, với timeout và backoff cấu hình qua môi trường. `SYNC_MAX_RETRIES=2` cho tối đa ba lần gửi gồm lần đầu; lỗi 4xx không tự retry.

Lỗi retryable được ghi `FAILED` cùng lý do, attempts, cờ retry và payload. `--retry-failed` chọn failure mới nhất theo MSSV; sự kiện mới hơn đã thành công/bỏ qua sẽ khiến failure cũ không được chạy lại. JSONL không thay thế hàng đợi bền vững.

Dữ liệu không hợp lệ bị ghi `SKIPPED` cùng lý do và không được gửi sang LMS. Cách xử lý này tránh thử lại vô ích với dữ liệu cần sửa ở nguồn. Ngược lại, lỗi 503 của LMS là tình huống tạm thời: log đánh dấu retryable để có thể chạy bù sau khi dịch vụ hoạt động.

## 2.9. Chuẩn hóa dữ liệu và thời gian

MSSV liên kết hai hệ thống. Academic trả `updated_at` UTC ISO 8601 có `Z`; Sync đổi sang UTC không có `Z`, chính xác đến giây, để LMS parse vào `DATETIME`.

Timestamp phục vụ incremental; lệch đồng hồ, mốc lọc hoặc mất múi giờ có thể gây bỏ sót/cập nhật dư. Demo cục bộ không đại diện cho đồng bộ phân tán nhiều múi giờ.

> **Điểm cần nắm khi vấn đáp**
> - Connection xác nhận liên lạc; Integration còn yêu cầu hợp đồng, ánh xạ, nghiệp vụ và xử lý lỗi.
> - Academic là Source of Truth của hồ sơ; luồng demo một chiều làm rõ Data Ownership.
> - Phương án triển khai là middleware REST API được chạy theo lô thủ công, không phải queue hay realtime event.
> - `SKIPPED` biểu thị dữ liệu đã khớp hoặc bản ghi không hợp lệ; `FAILED` retryable được lưu để chạy bù.
