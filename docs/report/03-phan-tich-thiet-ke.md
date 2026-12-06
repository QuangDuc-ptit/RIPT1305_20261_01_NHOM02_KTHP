# Chương 3. Phân tích và thiết kế

## 3.1. Các bên tham gia và quyền sở hữu dữ liệu

Mô hình gồm ba thành phần:

1. **Academic API** quản lý hồ sơ gốc trong database `academic_db`.
2. **LMS API** quản lý bản ghi người dùng trong database `lms`.
3. **Sync Service** điều phối việc đọc, kiểm tra, đối chiếu, gửi dữ liệu và ghi log.

Academic sở hữu hồ sơ sinh viên (MSSV, họ tên, email, lớp, trạng thái, thời điểm cập nhật); LMS nhận bản sao cần cho hoạt động học tập. Sync không sở hữu bảng sinh viên hoặc kết nối trực tiếp database mà chỉ gọi API. Theo quy ước đề tài, giá trị Academic được truyền sang LMS khi có khác biệt.

## 3.2. Yêu cầu chức năng

**Bảng 3.1. Yêu cầu chức năng của mô hình**

| Mã | Yêu cầu | Thành phần thực hiện |
|---|---|---|
| FR-01 | Trả danh sách sinh viên và cho phép lọc theo `updated_after` | Academic API |
| FR-02 | Đọc hồ sơ một sinh viên theo MSSV | Academic API và LMS API |
| FR-03 | Cho phép cập nhật một phần hồ sơ tại Academic và tự cập nhật `updated_at` | Academic API |
| FR-04 | Lấy toàn bộ hoặc các hồ sơ thay đổi từ Academic | Sync Service |
| FR-05 | Kiểm tra cấu trúc, trường bắt buộc, email, trạng thái và timestamp trước khi gửi | Sync Service |
| FR-06 | Đối chiếu bản ghi hiện tại ở LMS; bỏ qua bản ghi giống nhau và upsert bản ghi mới/thay đổi | Sync Service và LMS API |
| FR-07 | Ghi trạng thái, lý do, số lần thử và payload phù hợp vào JSONL log | Sync Service |
| FR-08 | Thử lại hữu hạn lỗi mạng/HTTP 5xx và hỗ trợ chạy bù payload lỗi mới nhất | Sync Service |
| FR-09 | Giả lập LMS không sẵn sàng và cho phép bật lại để kiểm thử | LMS API |

## 3.3. Yêu cầu phi chức năng và giới hạn

Các API dùng JSON envelope; LMS yêu cầu `X-API-Key` cho thao tác ghi và điều khiển giả lập outage. Khóa lấy từ môi trường; lỗi database trả thông điệp chung. Sync đặt timeout, retry hữu hạn và lưu kết quả vào tệp.

Đây là mô hình cục bộ: API bind `127.0.0.1`, chưa có triển khai production, secret manager, phân quyền nhiều cấp, lịch tự động hoặc giám sát tập trung. JSONL lưu trên đĩa, không phải kho sự kiện phân tán.

## 3.4. Kiến trúc tổng thể

Academic và LMS là hai tiến trình Flask riêng, chạy mặc định tại cổng 5001 và 5002. Mỗi API truy cập database của chính nó. Sync chạy thành chương trình dòng lệnh trong một lượt riêng; nó gọi Academic để lấy dữ liệu, sau đó gọi LMS để đọc/ghi người dùng. Kết quả từng hồ sơ được append vào `sync/logs/sync.jsonl`; trong mã nguồn không có database SQL riêng tên `sync_log`.

**Hình 3.1. Kiến trúc tích hợp Academic – Sync Service – LMS**

```mermaid
flowchart LR
    A[Academic API<br/>Flask :5001] -->|GET danh sách / updated_after| S[Sync Service<br/>CLI]
    S -->|GET đối chiếu; PUT upsert<br/>X-API-Key| L[LMS API<br/>Flask :5002]
    A --- DA[(MySQL<br/>academic_db.students)]
    L --- DL[(MySQL<br/>lms.lms_users)]
    S -->|SUCCESS / FAILED / SKIPPED| J[(sync/logs/sync.jsonl)]
```

Hai database không có quan hệ khóa ngoại với nhau. MSSV là khóa nghiệp vụ chung để Sync tìm bản ghi tương ứng qua API. Sync không sao chép truy vấn SQL từ database này sang database kia; quy tắc tích hợp nằm ở chương trình trung gian và hợp đồng JSON.

## 3.5. Luồng dữ liệu

**Trước kịch bản đổi email**, mỗi ứng dụng lưu dữ liệu trong database riêng; LMS chỉ nhận thay đổi khi có request. Ảnh cho thấy 12 hồ sơ, nhưng log có lượt sync 12 thành công trước đó nên ảnh không đại diện cho trước lần sync đầu tiên.

**Full sync** lấy `GET /students`, validate/chuẩn hóa từng bản ghi rồi gọi `GET /users/{mssv}`. Nếu LMS trả 404 hoặc dữ liệu khác, Sync gửi PUT với payload đầy đủ và API key; nếu khớp, ghi `SKIPPED`. Lỗi kết nối/5xx được retry hữu hạn; lỗi retryable cuối được lưu cùng payload cho `--retry-failed`.

```mermaid
sequenceDiagram
    participant A as Academic API
    participant S as Sync Service
    participant L as LMS API
    participant J as JSONL log
    S->>A: GET /students [hoặc updated_after]
    A-->>S: JSON envelope chứa danh sách
    loop Mỗi sinh viên
        S->>S: Validate và chuẩn hóa timestamp
        S->>L: GET /users/{mssv}
        alt Bản ghi khớp
            L-->>S: 200 + bản ghi hiện có
            S->>J: SKIPPED
        else Chưa có hoặc khác
            S->>L: PUT /users/{mssv} + X-API-Key
            L-->>S: 201 tạo mới hoặc 200 cập nhật
            S->>J: SUCCESS
        else Đích trả lỗi 5xx sau retry
            L-->>S: 503 / lỗi tạm thời
            S->>J: FAILED + payload retryable
        end
    end
```

## 3.6. Mô hình dữ liệu

Hai schema cùng có `mssv`, `full_name`, `email`, `class`, `status`, `updated_at`, nhưng giới hạn khác nhau. Academic dùng MSSV `VARCHAR(32)`, họ tên 255, email 320, lớp 100 và status `VARCHAR(32)`; LMS dùng MSSV 20, họ tên 100, email 255, lớp 50, status `ENUM('ACTIVE','INACTIVE')`. MSSV là khóa chính ở cả hai; email Academic unique và `updated_at` có index. Payload phải nằm trong giới hạn LMS.

Không có liên kết cơ sở dữ liệu hoặc khóa ngoại giữa hai bảng. Việc khớp bản ghi được thực hiện bằng giá trị MSSV trong URL và payload. Ảnh ERD của từng module và định nghĩa schema đi kèm được giữ tại các thư mục tương ứng.

**Hình 3.2. Mô hình bảng `students` của Academic**

![ERD Academic](<../../academic/academic_erd.png>){ width=62% }

**Hình 3.3. Mô hình bảng `lms_users` của LMS**

![ERD LMS](<../../lms/ERD_LMS_MySQL.png>){ width=62% }

## 3.7. Hợp đồng API

**Bảng 3.2. Các endpoint liên quan trực tiếp đến luồng tích hợp**

| Hệ thống | Phương thức và endpoint | Mục đích | Quyền truy cập/kết quả chính |
|---|---|---|---|
| Academic | `GET /students` | Lấy danh sách toàn bộ hồ sơ | `200`, `data` là mảng |
| Academic | `GET /students?updated_after=<ISO time>` | Lấy hồ sơ cập nhật sau mốc | `200`; thời gian không hợp lệ trả `400` |
| Academic | `GET /students/{mssv}` | Lấy một hồ sơ | `200`; không tồn tại `404` |
| Academic | `PUT /students/{mssv}` | Cập nhật một phần hồ sơ | Body gồm một hoặc nhiều trường cho phép; `updated_at` do Academic đặt |
| LMS | `GET /users/{mssv}` | Đọc hồ sơ để đối chiếu | `200`; không tồn tại `404`; khi giả lập down trả `503` |
| LMS | `PUT /users/{mssv}` | Tạo mới hoặc cập nhật đầy đủ một hồ sơ | Cần `X-API-Key`; trả `201` tạo mới hoặc `200` khi đã tồn tại |
| LMS | `POST /admin/simulate_down` | Bật/tắt giả lập outage | Cần `X-API-Key`; JSON `{"down": true/false}` |

Response thành công có dạng `{"ok": true, "data": ...}`; lỗi dùng `{"ok": false, "error": {"code": ..., "message": ...}}`. Các mã được định nghĩa trong hợp đồng gồm `VALIDATION_ERROR` (400), `UNAUTHORIZED` (401), `NOT_FOUND` (404), `INTERNAL_SERVER_ERROR` (500) và `SERVICE_UNAVAILABLE` (503). LMS `GET /` cung cấp phản hồi thông tin dịch vụ, nhưng không tham gia thao tác đồng bộ hồ sơ.

Một bản ghi gửi tới LMS chứa đủ sáu trường. Academic phát timestamp UTC ISO 8601 có `Z`; Sync chuyển giá trị về UTC dạng `YYYY-MM-DDTHH:MM:SS` để LMS parse thành `DATETIME`. Payload LMS phải có MSSV trùng MSSV trên URL và status là `ACTIVE` hoặc `INACTIVE`. Header API key được gửi ở request header; khóa không nằm trong payload sinh viên.

## 3.8. Thiết kế log và chạy bù

Mỗi sự kiện log JSONL có `timestamp`, `mssv`, `status`, `reason`, `attempts`, `retryable` và `payload`. Một dòng JSON tương ứng một kết quả xử lý. `SUCCESS` ghi nhận một upsert thành công; `SKIPPED` ghi nhận dữ liệu đã khớp hoặc đầu vào không hợp lệ; `FAILED` ghi nhận lỗi xử lý và có thể đánh dấu thử lại. Khi chạy bù, Sync chọn sự kiện mới nhất cho mỗi MSSV và chỉ nạp lại những failure có payload hợp lệ cùng cờ retryable.

Thiết kế này hỗ trợ quan sát và phục hồi trong phạm vi demo, nhưng không bảo đảm các tính chất của hàng đợi bền vững: tệp cục bộ không có cơ chế consumer nhiều tiến trình, phân vùng, chính sách lưu trữ hoặc giao diện cảnh báo. Những giới hạn này được xem xét thêm ở Chương 6.

> **Điểm cần nắm khi vấn đáp**
> - Academic và LMS có database riêng; Sync chỉ đi qua API, không dùng chung bảng.
> - MSSV là định danh chung; Sync so sánh sáu trường trước khi quyết định PUT.
> - Log là tệp JSONL, không phải bảng hay database `sync_log`.
> - `--retry-failed` chọn thất bại retryable mới nhất theo MSSV; dữ liệu validation lỗi không tự được chạy bù.
