# Chương 5. Kiểm thử và kết quả

## 5.1. Phương pháp và điều kiện kiểm thử

Kiểm thử kết hợp Postman, MySQL Workbench, terminal và JSONL log. Postman dùng để quan sát request/response và HTTP status; Workbench dùng để đọc dữ liệu đã lưu; terminal ghi summary theo từng lượt Sync; JSONL lưu trạng thái theo MSSV, reason, số lần thử và khả năng retry.

Các bản ghi là dữ liệu giả lập. Bộ minh chứng gồm 33 ảnh trong `docs/evidence/`, từ cấu trúc repository và baseline đến các kịch bản Data Silos, bản ghi mới, idempotency, lỗi 503 giả lập, retry và đối chiếu cuối. Lượt baseline sync đầu tiên có 12 `SUCCESS`; truy vấn sau đó cho thấy không còn email lệch.

## 5.2. Tổng hợp kết quả

**Bảng 5.1. Tổng hợp các ca kiểm thử**

| Mã ca | Mô tả | Kết quả mong đợi | Kết quả thực tế quan sát được | Đánh giá | Minh chứng |
|---|---|---|---|---|---|
| TC1 | Khởi động hệ thống và baseline 12 sinh viên | Hai API hoạt động; mỗi database có 12 hồ sơ; baseline sync thành công | Hai tiến trình API chạy; hai database riêng; full sync `12 SUCCESS`; truy vấn email lệch trả 0 | Đạt | Hình 5.1–5.10 |
| TC2 | Data Silos với SV003 | Trước Sync LMS giữ email cũ; sau Sync email hai bên khớp | Truy vấn trước sync có 1 dòng lệch; GET LMS trả email cũ; Sync `1 SUCCESS, 11 SKIPPED`; sau sync số dòng lệch bằng 0 | Đạt | Hình 5.11–5.17 |
| TC3 | Chạy full sync lặp | Hồ sơ đã khớp được bỏ qua | Lượt lặp `0 SUCCESS, 0 FAILED, 12 SKIPPED`; log ghi đủ 12 `SKIPPED` | Đạt | Hình 5.18–5.19 |
| TC4 | Thêm SV013 | Sync nhận ra hồ sơ mới và tạo ở LMS | Academic có SV013; trước Sync LMS trả 404; full sync `1 SUCCESS, 12 SKIPPED`; đối chiếu cuối xác nhận email SV013 khớp | Đạt | Hình 5.20–5.22, 5.32 |
| TC5 | LMS không sẵn sàng theo chế độ giả lập, phục hồi và retry | Lỗi được ghi retryable; sau phục hồi retry cập nhật dữ liệu còn thiếu | LMS trả 503; full sync `0 SUCCESS, 13 FAILED, 0 SKIPPED`; log ghi `attempts=3`, `retryable=True`; sau phục hồi retry `1 SUCCESS, 12 SKIPPED`; GET SV002 trả email mới | Đạt | Hình 5.23–5.31 |
| TC6 | Đối chiếu cuối | Email được chọn khớp; số lượng bản ghi hai bên bằng nhau | Join xác nhận email SV002 và SV013 khớp; mỗi database có 13 dòng | Đạt | Hình 5.32–5.33 |

## 5.3. TC1 – Khởi động hệ thống và baseline

**Mục tiêu:** Xác nhận cấu trúc triển khai, hai API hoạt động, hai database tách biệt và bộ dữ liệu ban đầu có 12 sinh viên.

**Các bước:** Khởi động Academic và LMS; kiểm tra database bằng Workbench; gửi GET tới hai API; chạy full sync đầu tiên và đối chiếu email.

**Kết quả thực tế:** Hai tiến trình chạy trên các cổng 5001 và 5002. Workbench thể hiện hai database riêng, mỗi database có SV001–SV012. Hai API trả dữ liệu thành công; lượt baseline sync có 12 `SUCCESS`. Truy vấn email lệch sau sync trả 0.

![Cấu trúc repository](<../evidence/01-repo-structure.png>){ width=62% }

**Hình 5.1:** Cấu trúc repository của mô hình tích hợp.

![Academic API đang chạy](<../evidence/02-academic-server-running.png>){ width=62% }

**Hình 5.2:** Terminal hiển thị tiến trình Academic API.

![LMS API đang chạy](<../evidence/03-lms-server-running.png>){ width=62% }

**Hình 5.3:** Terminal hiển thị tiến trình LMS API.

![Hai database tách biệt](<../evidence/04-databases-separate.png>){ width=62% }

**Hình 5.4:** MySQL Workbench cho thấy Academic và LMS sử dụng hai database riêng.

![Baseline Academic](<../evidence/05-baseline-academic-db.png>){ width=62% }

**Hình 5.5:** Academic có 12 hồ sơ SV001–SV012.

![Baseline LMS](<../evidence/06-baseline-lms-db.png>){ width=62% }

**Hình 5.6:** LMS có 12 hồ sơ SV001–SV012 trước kịch bản cập nhật.

![Academic GET API](<../evidence/07-baseline-academic-api.png>){ width=62% }

**Hình 5.7:** Postman gọi API Academic và nhận phản hồi thành công.

![LMS GET API](<../evidence/08-baseline-lms-api.png>){ width=62% }

**Hình 5.8:** Postman gọi API LMS và nhận phản hồi thành công.

![Lượt baseline sync đầu tiên](<../evidence/09-baseline-sync-first-run.png>){ width=62% }

**Hình 5.9:** Full sync đầu tiên hoàn tất với 12 `SUCCESS`, không có `FAILED` hoặc `SKIPPED`.

![Không có email lệch ở baseline](<../evidence/10-baseline-mismatch-zero.png>){ width=62% }

**Hình 5.10:** Truy vấn baseline cho thấy không có email lệch và hai database có 12 hồ sơ.

## 5.4. TC2 – Data Silos: email SV003 lệch trước và khớp sau Sync

**Mục tiêu:** Thể hiện trực tiếp tình trạng LMS giữ dữ liệu cũ sau khi email tại Academic đã thay đổi, rồi xác nhận Sync khắc phục bất nhất.

**Các bước:** Cập nhật email SV003 ở Academic; truy vấn email giữa hai database trước Sync; GET SV003 từ LMS; chạy full sync; đọc log, chạy lại truy vấn và GET LMS lần nữa.

**Kết quả thực tế:** Trước Sync, Workbench tìm thấy một dòng lệch: Academic có `cuong.le.new@uni.edu.vn`, còn LMS giữ `cuong.le@uni.edu.vn`. GET LMS cũng trả email cũ. Sync hoàn tất với `1 SUCCESS, 11 SKIPPED`; log ghi SV003 `SUCCESS`. Truy vấn sau Sync trả 0 dòng lệch và GET LMS trả email mới.

![Cập nhật email SV003 tại Academic](<../evidence/11-silo-academic-update.png>){ width=62% }

**Hình 5.11:** Academic xác nhận cập nhật email SV003 thành `cuong.le.new@uni.edu.vn`.

![SV003 lệch dữ liệu trước Sync](<../evidence/12-silo-mismatch-before.png>){ width=62% }

**Hình 5.12:** Truy vấn Workbench cho thấy một dòng lệch giữa email Academic và LMS trước Sync.

![LMS vẫn giữ email SV003 cũ](<../evidence/13-silo-lms-still-old.png>){ width=62% }

**Hình 5.13:** GET LMS SV003 trả email cũ trong khi Academic đã có giá trị mới.

![Sync cập nhật email SV003](<../evidence/14-sync-email-update.png>){ width=62% }

**Hình 5.14:** Lượt full sync ghi nhận một `SUCCESS` và 11 `SKIPPED`.

![Log đồng bộ email SV003](<../evidence/15-sync-log-success.png>){ width=62% }

**Hình 5.15:** JSONL log cho thấy SV003 được đồng bộ thành công, kèm trạng thái và lý do.

![Không còn email lệch sau Sync](<../evidence/16-sync-mismatch-after.png>){ width=62% }

**Hình 5.16:** Truy vấn sau Sync trả 0 dòng lệch.

![Xác minh email SV003 mới tại LMS](<../evidence/17-sync-lms-new-email.png>){ width=62% }

**Hình 5.17:** GET LMS SV003 trả `200 OK` và email mới.

**Nhận xét:** Đây là chuỗi minh chứng trực tiếp cho vấn đề Data Silos: cập nhật ở hệ thống nguồn chưa tự thay đổi bản sao trong LMS; Sync Service chuyển thay đổi sang hệ thống đích.

## 5.5. TC3 – Đồng bộ lặp và tính idempotent

**Mục tiêu:** Kiểm tra lượt chạy lặp khi dữ liệu đã đồng nhất không tiếp tục cập nhật dư.

**Các bước:** Chạy lại `python sync\sync_service.py --full` sau khi SV003 đã được đồng bộ.

**Kết quả thực tế:** Lượt lặp hiển thị `0 SUCCESS, 0 FAILED, 12 SKIPPED`. Log có 12 sự kiện `SKIPPED` với lý do LMS đã chứa dữ liệu sinh viên giống nhau.

![Kết quả chạy lặp full sync](<../evidence/18-idempotency-second-run.png>){ width=62% }

**Hình 5.18:** Kết quả lượt full sync lặp cho thấy toàn bộ 12 hồ sơ được bỏ qua.

![Log idempotency](<../evidence/19-idempotency-log.png>){ width=62% }

**Hình 5.19:** Log ghi timestamp, MSSV, trạng thái `SKIPPED`, số lần thử và lý do.

**Nhận xét:** Khi dữ liệu LMS đã khớp với Academic, Sync không gửi PUT thừa mà ghi nhận `SKIPPED`.

## 5.6. TC4 – Thêm sinh viên mới SV013

**Mục tiêu:** Kiểm tra Sync nhận diện hồ sơ mới ở Academic và tạo bản ghi tương ứng tại LMS.

**Các bước:** Thêm SV013 tại Academic; xác nhận bản ghi; GET LMS trước Sync; chạy full sync.

**Kết quả thực tế:** Academic có SV013 với email `sv013.demo@uni.edu.vn`. Trước Sync, GET LMS trả `404 NOT_FOUND`. Sau đó full sync ghi nhận `1 SUCCESS, 12 SKIPPED`. Ảnh đối chiếu cuối xác nhận email SV013 khớp ở hai database; không có ảnh GET 200 riêng sau Sync.

![Thêm SV013 tại Academic](<../evidence/20-academic-SV013.png>){ width=62% }

**Hình 5.20:** Workbench xác nhận một dòng SV013 trong Academic.

![LMS chưa có SV013 trước Sync](<../evidence/21-lms-SV013-absent.png>){ width=62% }

**Hình 5.21:** GET LMS SV013 trả `404 Not Found` trước khi chạy đồng bộ.

![Sync tạo SV013 tại LMS](<../evidence/22-sync-SV013.png>){ width=62% }

**Hình 5.22:** Lượt full sync tạo một hồ sơ mới và bỏ qua 12 hồ sơ đã khớp.

## 5.7. TC5 – LMS không sẵn sàng theo chế độ giả lập và chạy bù

**Mục tiêu:** Kiểm tra xử lý lỗi HTTP 503 và khả năng chạy bù sau khi LMS phục hồi.

**Các bước:** Đổi email SV002 tại Academic; bật `down: true` bằng endpoint điều khiển LMS; GET người dùng LMS; chạy full sync; xem log; đặt `down: false`; chạy `--retry-failed`; xác minh SV002 tại LMS.

**Kết quả thực tế:** Academic xác nhận email `binh.tran.retry@uni.edu.vn`. Endpoint điều khiển bật chế độ down thành công; GET LMS SV002 trả `503 SERVICE_UNAVAILABLE`. Full sync cho kết quả `0 SUCCESS, 13 FAILED, 0 SKIPPED`. Log cho thấy 13 lỗi HTTP 503, mỗi sự kiện có `attempts: 3` và `retryable: True`. Sau khi khôi phục LMS, `--retry-failed` cho `1 SUCCESS, 0 FAILED, 12 SKIPPED`; GET LMS SV002 trả email mới.

![Đổi email SV002 trước khi LMS down](<../evidence/23-academic-SV002-retry-change.png>){ width=62% }

**Hình 5.23:** Academic xác nhận email SV002 cần được chuyển sang LMS sau khi phục hồi.

![Bật chế độ giả lập LMS down](<../evidence/24-lms-down-enabled.png>){ width=62% }

**Hình 5.24:** Endpoint điều khiển trả `200 OK` và `down: true`; ảnh không hiển thị giá trị API key.

![LMS trả HTTP 503](<../evidence/25-lms-503.png>){ width=62% }

**Hình 5.25:** GET LMS SV002 trả `503 Service Unavailable` với mã `SERVICE_UNAVAILABLE`.

![Kết quả full sync khi LMS down](<../evidence/26-sync-failed-lms-down.png>){ width=62% }

**Hình 5.26:** Full sync kết thúc với 13 bản ghi `FAILED`.

![Log lỗi retryable](<../evidence/27-sync-failed-log.png>){ width=62% }

**Hình 5.27:** JSONL log ghi HTTP 503, ba lần thử và `retryable: True` cho từng hồ sơ.

![Khôi phục LMS](<../evidence/28-lms-restored.png>){ width=62% }

**Hình 5.28:** Endpoint điều khiển xác nhận `down: false`.

![Kết quả chạy retry](<../evidence/29-sync-retry-recovered.png>){ width=62% }

**Hình 5.29:** `--retry-failed` cập nhật một hồ sơ và bỏ qua 12 hồ sơ đã khớp.

![Log sau retry](<../evidence/30-sync-retry-log.png>){ width=62% }

**Hình 5.30:** Log sau phục hồi ghi SV002 `SUCCESS` và các hồ sơ còn lại `SKIPPED`.

![Xác minh SV002 sau retry](<../evidence/31-lms-retry-verify-SV002.png>){ width=62% }

**Hình 5.31:** GET LMS SV002 trả `200 OK` và email `binh.tran.retry@uni.edu.vn`.

**Giới hạn:** Đây là outage được mô phỏng trong ứng dụng LMS; tiến trình server không bị tắt. Kịch bản này không phải minh chứng cho sự cố hạ tầng hoặc mất kết nối thật.

## 5.8. TC6 – Đối chiếu cuối cùng

**Mục tiêu:** Đối chiếu email của các MSSV tiêu biểu và xác nhận quy mô dữ liệu sau toàn bộ kịch bản.

**Các bước:** JOIN hai database theo MSSV cho SV002 và SV013; đếm riêng số bản ghi trong Academic và LMS.

**Kết quả thực tế:** Email SV002 và SV013 khớp giữa hai database. Truy vấn đếm cho thấy Academic có 13 hồ sơ và LMS có 13 hồ sơ.

![Đối chiếu email SV002 và SV013](<../evidence/32-final-email-match.png>){ width=62% }

**Hình 5.32:** JOIN trả hai dòng SV002/SV013 với kết quả `MATCH`. Ảnh chỉ chứng minh các MSSV được truy vấn, không phải từng trường của mọi hồ sơ.

![Đếm số bản ghi cuối](<../evidence/33-final-counts.png>){ width=62% }

**Hình 5.33:** Workbench hiển thị 13 bản ghi trong Academic và 13 trong LMS. Số đếm bằng nhau không tự chứng minh mọi trường của mọi MSSV bằng nhau.

## 5.9. Log và kiểm thử tự động

Các ảnh log 15, 19, 27 và 30 lần lượt minh họa đồng bộ SV003, lượt chạy lặp, lỗi 503 có thể retry và kết quả sau retry. Log chứa payload dữ liệu giả lập; cần rà soát chính sách nộp log trước khi chia sẻ file JSONL nguyên bản.

Các kiểm thử tự động được chạy bằng lệnh:

```powershell
python -m unittest discover -s sync -p "test_*.py" -v
```

Kết quả được ghi nhận trong bộ kiểm thử là 5 tests, 5 passed, 0 failed. Bộ test có trường hợp email không hợp lệ; tuy nhiên, email không hợp lệ của SV006 **chưa được thử trực tiếp trên dữ liệu live bằng Workbench trong demo này**. Tương tự, chưa có minh chứng cho việc tắt hẳn tiến trình LMS; outage được kiểm tra bằng chế độ 503 giả lập.

> **Điểm cần nắm khi vấn đáp**
> - Academic là nguồn dữ liệu có thẩm quyền; LMS giữ bản sao phục vụ nghiệp vụ.
> - Ảnh 12–17 minh họa rõ email SV003 lệch trước Sync và khớp sau Sync.
> - Lượt LMS down giả lập tạo 13 lỗi retryable; sau phục hồi, retry cho một thành công và 12 hồ sơ bỏ qua.
> - JOIN cuối chỉ kiểm chứng email SV002/SV013; truy vấn đếm chỉ kiểm chứng số lượng 13/13.
