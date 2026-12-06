# Chương 4. Triển khai

## 4.1. Môi trường và cấu trúc repository

Mô hình chạy trên Windows với Python, Flask và MySQL [4][5]. Academic dùng cổng 5001, LMS cổng 5002; MySQL mẫu dùng cổng 3306. Workbench phục vụ truy vấn, Postman gửi HTTP. `requirements.txt` khai báo Flask, requests, mysql-connector-python, python-dotenv và PyMySQL. README yêu cầu Python 3.10 trở lên; terminal minh chứng hiển thị Python 3.13.

**Bảng 4.1. Cấu trúc các thành phần liên quan đến báo cáo**

| Thư mục/tệp | Vai trò |
|---|---|
| `academic/` | Academic Flask API, schema, seed, cấu hình mẫu và tài liệu module |
| `lms/` | LMS Flask API, kết nối MySQL, schema và seed |
| `sync/` | Sync Service, kiểm thử tự động và `logs/sync.jsonl` |
| `docs/` | API contract, kiến trúc và cơ sở lý thuyết |
| `docs/evidence/` | 33 ảnh chụp các bước thiết lập, baseline và kịch bản demo |
| `.env.example` | Mẫu cấu hình chung cho MySQL, API key, URL, retry và vị trí log |
| `academic/.env.example` | Mẫu cấu hình MySQL riêng cho Academic |

File `.env` thật ở thư mục gốc và `academic/.env` chứa thông tin cấu hình cục bộ, được loại khỏi phạm vi tài liệu nộp và không được đưa vào báo cáo. Báo cáo chỉ nêu tên biến cần thiết, không nêu giá trị API key, tên người dùng hoặc mật khẩu.

## 4.2. Academic API

Academic kết nối database `academic_db` bằng PyMySQL. Bảng `students` lưu MSSV, họ tên, email, lớp, trạng thái và `updated_at`. `GET /students` trả danh sách theo MSSV; nếu có `updated_after`, API lọc bản ghi có thời gian cập nhật lớn hơn mốc. `GET /students/{mssv}` đọc một hồ sơ. `PUT /students/{mssv}` nhận một hoặc nhiều trường được phép, cập nhật `updated_at` tại Academic và commit transaction.

Response thành công dùng envelope chung:

```python
def success_response(data, status=200):
    return jsonify({"ok": True, "data": data}), status
```

Đoạn mã trích từ `academic/app.py`; API chuyển datetime thành chuỗi ISO 8601 UTC có hậu tố `Z`.

## 4.3. LMS API

LMS kết nối database `lms` qua mysql-connector-python. `GET /users/{mssv}` trả bản ghi theo MSSV; `PUT /users/{mssv}` yêu cầu payload đầy đủ, kiểm tra dữ liệu, xác thực `X-API-Key`, sau đó ghi mới hoặc cập nhật. API trả `201` cho bản ghi mới và `200` khi MSSV đã tồn tại. Header key được đọc từ biến môi trường `LMS_API_KEY`.

Phần ghi sử dụng upsert theo khóa chính:

```sql
INSERT INTO lms_users
(mssv, full_name, email, class, status, updated_at)
VALUES (%s, %s, %s, %s, %s, %s)
AS new
ON DUPLICATE KEY UPDATE
    full_name = new.full_name,
    email = new.email,
    class = new.class,
    status = new.status,
    updated_at = new.updated_at
```

SQL trích từ `lms/app.py`; upsert theo MSSV tránh tạo hàng trùng, còn API chọn HTTP status theo việc bản ghi đã tồn tại hay chưa [5]. `POST /admin/simulate_down` bật/tắt chế độ 503 trên `/users`, trong khi endpoint điều khiển vẫn dùng được để phục hồi.

## 4.4. Sync Service

Sync Service là chương trình Python chạy theo từng lượt từ thư mục gốc dự án. Các chế độ mutually exclusive gồm:

- `--full`: lấy toàn bộ danh sách Academic.
- `--updated-after "<ISO timestamp>"`: lấy các bản ghi sau mốc thời gian.
- `--retry-failed`: đọc JSONL và chạy lại lỗi mạng/5xx retryable mới nhất theo MSSV.

Sync kiểm tra trường bắt buộc, status, email và timestamp trước khi gửi. Ví dụ:

```python
if student["status"] not in VALID_STATUSES:
    raise ValueError("status must be ACTIVE or INACTIVE")
if not EMAIL_PATTERN.fullmatch(student["email"]):
    raise ValueError("email is not valid")

student["updated_at"] = normalize_updated_at(student["updated_at"])
```

Nếu dữ liệu nguồn không hợp lệ, bản ghi được ghi `SKIPPED` với lý do và không được gửi sang LMS. Với dữ liệu hợp lệ, Sync gọi GET LMS để đối chiếu; nếu khác hoặc chưa tồn tại thì gọi PUT có header xác thực. Timestamp có múi giờ được quy về UTC và chuẩn hóa đến giây, phù hợp định dạng LMS parse vào `DATETIME`.

Timeout, retry, backoff, URL API và đường dẫn log lấy từ môi trường. `.env.example` đặt timeout 5 giây, tối đa 2 lần retry và backoff 0,5 giây; tổng số lần gửi tối đa là 3. Mỗi kết quả được append vào JSONL với timestamp, MSSV, status, reason, attempts, retryable và payload.

## 4.5. Cấu hình và nguyên tắc an toàn

Hai ứng dụng và Sync không lấy thông tin cấu hình từ cùng một tệp: Academic đọc `academic/.env`; LMS và Sync đọc `.env` ở thư mục project. Các file `.env.example` chứa tên biến và giá trị mẫu, giúp tạo cấu hình local mà không đưa mật khẩu thật vào Git. Khi báo cáo hoặc trình chiếu ảnh Postman, nhóm không hiển thị giá trị `X-API-Key`.

**Lưu ý về tài liệu cũ:** một số tài liệu module Academic còn nhắc TiDB và nội dung mô phỏng bốn email. Mã `academic/app.py` và `academic/schema.sql` hiện tại dùng MySQL local; ảnh/log của kịch bản báo cáo chứng minh cập nhật SV002 qua API. Vì vậy nội dung triển khai trong báo cáo lấy mã và schema hiện tại làm căn cứ, không mô tả script đổi bốn email như một bước đã chạy.

## 4.6. Kiểm thử tự động của Sync

Repository có `sync/test_sync_service.py` với năm test: chuẩn hóa timestamp và bỏ qua bản ghi giống nhau; retry lỗi LMS tạm thời; bỏ qua sinh viên có email không hợp lệ; chạy bù payload lỗi đã lưu; và chấp nhận response array trực tiếp từ Academic trong một trường hợp tương thích. Các test được thực thi bằng framework `unittest` của Python [6]; kết quả lần chạy hiện tại được trình bày tại Chương 5.

> **Điểm cần nắm khi vấn đáp**
> - Academic dùng PyMySQL; LMS dùng mysql-connector-python; cả hai nối tới hai database riêng.
> - Sync là CLI một lượt, gọi HTTP và ghi JSONL; nó không phải service nền.
> - LMS bảo vệ thao tác ghi và điều khiển giả lập bằng `X-API-Key`.
> - Cấu hình thật nằm trong `.env` bị loại khỏi báo cáo; chỉ tên biến và mẫu cấu hình được trình bày.
