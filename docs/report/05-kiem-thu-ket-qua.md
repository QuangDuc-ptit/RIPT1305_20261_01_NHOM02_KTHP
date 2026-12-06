# Chương 5. Kiểm thử và kết quả

## 5.1. Phương pháp và điều kiện kiểm thử

Kiểm thử kết hợp Postman, MySQL Workbench, terminal và JSONL log. Postman dùng để quan sát request/response và HTTP status; Workbench dùng để đọc dữ liệu đã lưu; terminal ghi summary theo từng lượt Sync; JSONL cung cấp lịch sử kết quả theo MSSV, reason, số lần thử và khả năng retry.

Các bản ghi là dữ liệu giả lập. Ảnh ban đầu được đặt tên baseline cho từng database; nội dung của hai ảnh cho thấy 12 dòng và cùng email/timestamp. Log `sync.jsonl` có một lượt 12 `SUCCESS` tại thời điểm `2026-12-06T02:04:05Z` và lượt 12 `SKIPPED` kế tiếp lúc `02:04:14Z`. `lms/seed.sql` định nghĩa timestamp ban đầu ngày 2026-12-03, trong khi ảnh Workbench hiển thị ngày 2026-12-06. Do đó, báo cáo xem ảnh baseline là trạng thái trước kịch bản cập nhật email được trình bày bên dưới; không dùng chúng để khẳng định trạng thái trước lần đồng bộ đầu tiên.

## 5.2. Tổng hợp kết quả

**Bảng 5.1. Tổng hợp các ca kiểm thử**

| Mã ca | Mô tả | Kết quả mong đợi | Kết quả thực tế quan sát được | Đánh giá | Minh chứng |
|---|---|---|---|---|---|
| TC1 | Trạng thái 12 sinh viên và Academic GET | Hai bảng có 12 dòng; API Academic trả 200 | Hai ảnh Workbench hiển thị SV001–SV012; hai ảnh Postman hiển thị 200 và phần đầu/cuối danh sách. Log cho thấy đã có lượt sync ban đầu trước ảnh baseline. | Đạt cho trạng thái trước kịch bản đổi email; không xác nhận là trước sync đầu | Hình 5.1–5.4 |
| TC2 | Đổi email SV002 tại Academic và đồng bộ | LMS nhận email mới; bản ghi còn khớp không bị PUT thừa | Academic PUT 200; Sync `1 SUCCESS, 11 SKIPPED`; LMS GET 200 với email mới | Đạt | Hình 5.5–5.7 |
| TC3 | Chạy full sync lặp lại | Bản ghi đã khớp được bỏ qua | Lượt lặp hiển thị `0 SUCCESS, 0 FAILED, 12 SKIPPED` | Đạt | Hình 5.8 |
| TC4 | Thêm SV013 | Sync tạo SV013 tại LMS; tổng dữ liệu tăng lên 13 | SELECT Academic có SV013; Sync `1 SUCCESS, 12 SKIPPED`; LMS GET trả 200 | Đạt | Hình 5.9–5.11 |
| TC5 | LMS không sẵn sàng, phục hồi và chạy bù | Lỗi được ghi lại; sau phục hồi, retry cập nhật dữ liệu còn thiếu | LMS trả 503; Sync `0 SUCCESS, 13 FAILED, 0 SKIPPED`; sau phục hồi, retry `1 SUCCESS, 0 FAILED, 12 SKIPPED`; GET SV002 trả email mới | Đạt | Hình 5.12–5.18 |
| TC6 | Đối chiếu cuối | Email được chọn khớp, số lượng bằng nhau | Join xác nhận email SV002 và SV013 khớp; hai database có 13 dòng | Đạt | Hình 5.19–5.20 |

## 5.3. TC1 – Trạng thái trước kịch bản cập nhật email

**Mục tiêu:** Xác nhận dữ liệu giả lập có nhiều hơn 10 sinh viên và Academic có thể trả danh sách qua API.

**Các bước:** Đọc hai bảng trong MySQL Workbench và gửi `GET http://127.0.0.1:5001/students` bằng Postman.

**Kết quả mong đợi:** Mỗi bảng có 12 sinh viên; GET Academic trả `200 OK` và danh sách có các trường hồ sơ.

**Kết quả thực tế:** Ảnh Workbench hiển thị các MSSV SV001–SV012 trong Academic và LMS. Hai ảnh Postman thể hiện cùng request GET với `200 OK`; một ảnh ở phần đầu body có SV001/SV002, ảnh còn lại ở cuối body có SV010–SV012 và `ok: true`.

![Bảng Academic trước kịch bản cập nhật](<../../Ảnh báo cáo tích hợp/01-baseline-academic.png>){ width=62% }

**Hình 5.1:** Truy vấn Workbench hiển thị 12 hồ sơ trong Academic. Ảnh cho thấy các MSSV SV001–SV012 và cột email, `updated_at`; hàng `NULL` cuối bảng là hàng nhập trống của Workbench, không phải sinh viên.

![Bảng LMS trước kịch bản cập nhật](<../../Ảnh báo cáo tích hợp/02-baseline-lms.png>){ width=62% }

**Hình 5.2:** Truy vấn Workbench hiển thị 12 hồ sơ trong LMS. Ảnh cho thấy SV001–SV012 và email; tại thời điểm trạng thái này, email SV002 là `binh.tran@uni.edu.vn`.

![Academic GET – phần đầu response](<../../Ảnh báo cáo tích hợp/03-academic-get-top.png>){ width=62% }

**Hình 5.3:** Postman gọi `GET /students` tại cổng 5001 và nhận `200 OK`. Phần body nhìn thấy các bản ghi đầu danh sách, bao gồm SV001 và SV002.

![Academic GET – phần cuối response](<../../Ảnh báo cáo tích hợp/03-academic-get.png>){ width=62% }

**Hình 5.4:** Phần cuối cùng của response hiển thị SV010, SV011, SV012 và `ok: true`. Kết hợp với kết quả Workbench, ảnh chứng minh API phục vụ danh sách của bộ dữ liệu 12 sinh viên; ảnh API được cuộn nên không hiển thị toàn bộ 12 dòng trên một màn hình.

**Nhận xét:** Bộ dữ liệu ban đầu có 12 hồ sơ, vượt mức tối thiểu 10. Các ảnh baseline dùng làm mốc trước các thay đổi được trình bày ở TC2; log cho thấy chúng không phải bằng chứng trước lượt sync đầu tiên của ngày demo.

## 5.4. TC2 – Thay đổi email và đồng bộ sang LMS

**Mục tiêu:** Chứng minh cập nhật tại nguồn được chuyển qua Sync Service tới LMS.

**Các bước:** Gửi PUT cập nhật email SV002 tại Academic; chạy `python sync\sync_service.py --full`; đọc lại SV002 tại LMS.

**Kết quả mong đợi:** Academic xác nhận cập nhật; Sync cập nhật một bản ghi và bỏ qua các bản ghi đã khớp; LMS trả email mới.

**Kết quả thực tế:** Postman trả `200 OK` cho Academic PUT. Terminal cho kết quả `SUCCESS: 1, FAILED: 0, SKIPPED: 11`. GET LMS SV002 trả `200 OK` và email `binh.tran.demo@uni.edu.vn`, thay cho email cũ thể hiện trong ảnh baseline LMS.

![Cập nhật email SV002 tại Academic](<../../Ảnh báo cáo tích hợp/04-academic-update.png>){ width=62% }

**Hình 5.5:** Request PUT chỉ truyền trường email của SV002 và nhận `200 OK`. Response hiển thị email `binh.tran.demo@uni.edu.vn` cùng envelope thành công.

![Kết quả full sync sau cập nhật email](<../../Ảnh báo cáo tích hợp/05-sync-email-update.png>){ width=62% }

**Hình 5.6:** Terminal hiển thị một bản ghi thành công và 11 bản ghi bị bỏ qua. Kết quả phù hợp với một hồ sơ thay đổi và các hồ sơ còn lại đã khớp.

![Xác minh email SV002 ở LMS](<../../Ảnh báo cáo tích hợp/06-lms-verify-SV002.png>){ width=62% }

**Hình 5.7:** GET LMS SV002 trả `200 OK` và email mới. Đây là bằng chứng dữ liệu đã được lưu ở hệ thống đích sau lượt đồng bộ.

**Nhận xét:** Kịch bản thể hiện rõ vai trò nguồn–đích: sửa tại Academic, Sync quyết định gửi bản ghi cần cập nhật, sau đó đọc lại LMS để xác minh. Ảnh LMS baseline cho thấy giá trị cũ trước kịch bản; ảnh GET sau sync xác nhận giá trị mới.

## 5.5. TC3 – Đồng bộ lặp và tính idempotent

**Mục tiêu:** Kiểm tra lượt chạy lặp khi dữ liệu đã đồng nhất không tiếp tục cập nhật dư.

**Các bước:** Chạy lại `python sync\sync_service.py --full` sau khi SV002 đã được đồng bộ.

**Kết quả mong đợi:** Sync không tạo thêm bản ghi hoặc PUT không cần thiết; các bản ghi giống nhau được tính là `SKIPPED`.

**Kết quả thực tế:** Ảnh terminal có cả kết quả lượt cập nhật trước (`1 SUCCESS, 11 SKIPPED`) và lượt chạy lặp sau đó (`0 SUCCESS, 0 FAILED, 12 SKIPPED`).

![Kết quả chạy lặp full sync](<../../Ảnh báo cáo tích hợp/07-sync-idempotency.png>){ width=62% }

**Hình 5.8:** Lượt thứ hai cho thấy 12 bản ghi được bỏ qua, không có thành công mới hay thất bại. Đây là bằng chứng vận hành của logic đối chiếu; LMS cũng dùng MSSV làm khóa chính và upsert khi cần ghi.

**Nhận xét:** Sync đọc bản ghi đích trước khi ghi. Khi sáu trường sau chuẩn hóa bằng nhau, chương trình không gửi PUT và lưu `SKIPPED`; cách làm giảm cập nhật dư trong các lượt chạy lặp.

## 5.6. TC4 – Thêm sinh viên mới SV013

**Mục tiêu:** Kiểm tra Sync đưa bản ghi mới từ Academic sang LMS.

**Các bước:** Thêm SV013 tại Academic, truy vấn xác nhận, chạy full sync và gửi GET tới LMS.

**Kết quả mong đợi:** Academic có một SV013; Sync tạo bản ghi ở LMS; GET LMS trả 200 với thông tin SV013.

**Kết quả thực tế:** SELECT trong Workbench trả một dòng SV013 với email `sv013.demo@uni.edu.vn`. Ảnh terminal có lượt `SUCCESS: 1, FAILED: 0, SKIPPED: 12`; GET LMS SV013 trả `200 OK` và cùng email.

![Xác nhận SV013 tại Academic](<../../Ảnh báo cáo tích hợp/08-academic-SV013.png>){ width=62% }

**Hình 5.9:** Kết quả SELECT cho thấy một dòng SV013 trong Academic. Hàng `NULL` bên dưới là hàng trống để nhập của Workbench, không phải một bản ghi khác.

![Full sync tạo SV013 tại LMS](<../../Ảnh báo cáo tích hợp/09-sync-SV013.png>){ width=62% }

**Hình 5.10:** Lượt full sync mới nhất hiển thị một `SUCCESS` và 12 `SKIPPED`. Ảnh cũng còn hiển thị output lượt trước với 12 `SKIPPED`; kết quả cần dùng cho việc thêm SV013 là lượt `SUCCESS: 1`.

![GET SV013 tại LMS](<../../Ảnh báo cáo tích hợp/10-lms-SV013.png>){ width=62% }

**Hình 5.11:** GET LMS SV013 trả `200 OK`, MSSV SV013 và email giả lập. Điều này xác nhận bản ghi mới đã có thể đọc qua API đích.

**Nhận xét:** MSSV được dùng làm định danh để xác định bản ghi chưa có tại LMS. Sau khi upsert, lần đọc lại trả thông tin SV013 từ ứng dụng đích.

## 5.7. TC5 – LMS không sẵn sàng và chạy bù

**Mục tiêu:** Kiểm tra hành vi khi hệ thống đích tạm từ chối xử lý và khả năng phục hồi sau đó.

**Các bước:** Đổi email SV002 tại Academic lần nữa; bật `down: true`; gọi GET LMS; chạy full sync; bật `down: false`; chạy `--retry-failed`; xác minh SV002 tại LMS.

**Kết quả mong đợi:** Endpoint người dùng LMS trả 503 khi giả lập outage; Sync ghi nhận lỗi retryable; sau phục hồi, chạy bù cập nhật SV002 và bỏ qua bản ghi đã khớp.

**Kết quả thực tế:** PUT Academic SV002 trả `200 OK` với email `binh.tran.retry@uni.edu.vn`. Request điều khiển LMS trả `200 OK` khi đặt `down: true`; GET `/users/SV002` trả `503 Service Unavailable` và `SERVICE_UNAVAILABLE`. Lệnh full sync kết thúc với `0 SUCCESS, 13 FAILED, 0 SKIPPED`. Sau khi đặt `down: false` và trả `200 OK`, `--retry-failed` cho `1 SUCCESS, 0 FAILED, 12 SKIPPED`; GET cuối tại LMS trả `200 OK` với email retry mới.

![Cập nhật email mới trước outage](<../../Ảnh báo cáo tích hợp/11-academic-retry-change.png>){ width=62% }

**Hình 5.12:** Academic xác nhận email SV002 mới bằng `200 OK`. Ảnh này ghi nhận trạng thái nguồn cần được chuyển sang LMS sau khi hệ thống đích phục hồi.

![Bật chế độ LMS down](<../../Ảnh báo cáo tích hợp/12-lms-simulate-down.png>){ width=62% }

**Hình 5.13:** POST tới endpoint điều khiển trả `200 OK` và `down: true`. Giá trị xác thực không hiển thị trong ảnh báo cáo.

![LMS trả 503 khi down](<../../Ảnh báo cáo tích hợp/13-lms-503.png>){ width=62% }

**Hình 5.14:** GET người dùng SV002 trả HTTP 503 cùng mã `SERVICE_UNAVAILABLE`. Điều này chứng minh trạng thái giả lập ảnh hưởng tới endpoint người dùng LMS.

![Kết quả full sync khi LMS down](<../../Ảnh báo cáo tích hợp/14-sync-failed-lms-down.png>){ width=62% }

**Hình 5.15:** Terminal ghi `SUCCESS: 0, FAILED: 13, SKIPPED: 0`. Mười ba bản ghi tương ứng 12 sinh viên ban đầu và SV013; log chi tiết lý do HTTP 503 và cờ retryable.

![Khôi phục LMS](<../../Ảnh báo cáo tích hợp/15-lms-restored.png>){ width=62% }

**Hình 5.16:** POST điều khiển trả `200 OK` và `down: false`, xác nhận ứng dụng đã rời trạng thái giả lập outage.

![Kết quả chạy bù](<../../Ảnh báo cáo tích hợp/16-sync-retry-recovered.png>){ width=62% }

**Hình 5.17:** Lệnh `--retry-failed` hoàn tất với một bản ghi `SUCCESS` và 12 bản ghi `SKIPPED`. Kết quả cho thấy dữ liệu SV002 khác được cập nhật, còn bản ghi đã khớp không cần ghi lại.

![Xác minh SV002 sau chạy bù](<../../Ảnh báo cáo tích hợp/17-lms-retry-verify-SV002.png>){ width=62% }

**Hình 5.18:** GET LMS SV002 trả `200 OK` và email `binh.tran.retry@uni.edu.vn`. Kết quả đọc lại xác nhận trạng thái cuối ở LMS trùng cập nhật nguồn.

**Nhận xét:** Log chứa lỗi 503 với `attempts: 3` và `retryable: true`, phù hợp cấu hình hai lần retry ngoài lần gửi đầu. Sau khi LMS phục hồi, sự kiện mới hơn cho SV002 chuyển trạng thái sang `SUCCESS`; 12 hồ sơ còn lại được ghi `SKIPPED`. Kiểm thử này minh họa chạy bù theo log, không phải một hàng đợi bền vững.

## 5.8. TC6 – Đối chiếu cuối cùng

**Mục tiêu:** So sánh một số email sau cùng và số lượng bản ghi của hai database.

**Các bước:** Dùng SQL JOIN giữa `academic_db.students` và `lms.lms_users` cho SV002, SV013; chạy truy vấn đếm riêng từng database.

**Kết quả mong đợi:** Các email được đối chiếu bằng nhau và số hàng bằng nhau.

**Kết quả thực tế:** JOIN trả hai dòng SV002/SV013 với giá trị Academic và LMS trùng nhau. Truy vấn count trả Academic 13 và LMS 13.

![Đối chiếu email cuối ở hai database](<../../Ảnh báo cáo tích hợp/18-final-db-match.png>){ width=62% }

**Hình 5.19:** Hai dòng kết quả cho thấy email của SV002 và SV013 giống nhau ở hai phía. Ảnh là đối chiếu các MSSV đã nêu, không phải truy vấn liệt kê mọi trường của cả 13 hồ sơ.

![Đếm số bản ghi cuối](<../../Ảnh báo cáo tích hợp/19-final-record-counts.png>){ width=62% }

**Hình 5.20:** Workbench hiển thị 13 bản ghi trong Academic và 13 trong LMS. Số lượng bằng nhau phù hợp với kết quả đồng bộ; riêng số đếm không tự chứng minh mọi trường của mọi MSSV bằng nhau.

**Nhận xét:** Đối chiếu email theo MSSV và tổng số hàng cung cấp hai dạng kiểm tra bổ sung: so sánh giá trị cụ thể và so sánh quy mô dữ liệu. Báo cáo không suy rộng từ hai bản ghi được JOIN trong ảnh thành khẳng định đã đối chiếu từng trường của cả 13 bản ghi.

## 5.9. Trích log và kiểm thử tự động

Các dòng sau là trích lược từ `sync/logs/sync.jsonl`; chỉ giữ trường cần thiết để minh họa, bỏ payload sinh viên còn lại:

```text
2026-12-06T02:04:05Z | 12 hồ sơ | SUCCESS
2026-12-06T02:04:14Z | 12 hồ sơ | SKIPPED: LMS already contains the same student data
2026-12-06T03:38:29Z | SV002 | SUCCESS: Student synchronized
2026-12-06T06:55:49Z | SV002 | FAILED: LMS GET /users/SV002 returned HTTP 503: LMS unavailable
                            attempts=3, retryable=true
2026-12-06T06:59:56Z | SV002 | SUCCESS: Student synchronized
2026-12-06T06:59:56Z | SV001, SV003–SV013 | SKIPPED
```

Thời gian trong log là UTC. Các lượt 12 `SUCCESS` ban đầu và 12 `SKIPPED` kế tiếp giải thích vì sao baseline Workbench hiển thị dữ liệu đã có cùng timestamp; chúng cũng là lý do báo cáo không gọi ảnh baseline là trước lần sync đầu.

Nhóm kiểm thử tự động bằng lệnh `python -m unittest discover -s sync -p "test_*.py" -v`. Lần chạy trong môi trường hiện tại kết thúc với **5 tests, 5 passed, 0 failed**. Các test bao phủ timestamp và idempotency, retry lỗi LMS, dữ liệu email không hợp lệ, chạy bù payload đã lưu, và response array tương thích. Chưa có ảnh minh chứng riêng cho dữ liệu không hợp lệ; trường hợp này được xác nhận bằng test tự động, còn ảnh demo lỗi tập trung vào LMS trả 503.

> **Điểm cần nắm khi vấn đáp**
> - Demo chứng minh trao đổi HTTP giữa hai tiến trình API và một tiến trình Sync riêng.
> - 503 tạo 13 lỗi retryable; sau phục hồi, retry cho một thành công và 12 bản ghi bỏ qua.
> - Ảnh baseline là trước kịch bản thay đổi email, còn log cho biết đã có lượt sync ban đầu trước đó.
> - Kết quả đếm 13/13 và JOIN hai email là kiểm chứng cuối có phạm vi đúng như truy vấn, không nên diễn giải rộng hơn.
