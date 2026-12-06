# Chương 7. Hướng dẫn cài đặt và chạy lại demo

## 7.1. Yêu cầu môi trường

README yêu cầu Python 3.10 trở lên và Postman. Cài MySQL local, chuẩn bị `academic_db` và `lms`, cùng Workbench/MySQL client để chạy schema và seed. Hướng dẫn dành cho máy Windows; API bind localhost.

> **Cảnh báo dữ liệu:** Các lệnh schema/seed bên dưới chỉ dùng khi chuẩn bị database mới hoặc database thử nghiệm đã được sao lưu. Academic seed dùng `INSERT` thông thường và sẽ lỗi nếu MSSV/email đã tồn tại. Không chạy seed lại trên database của demo hiện có; lệnh có thể làm thay đổi trạng thái hoặc báo lỗi trùng khóa.

## 7.2. Tạo môi trường Python và cấu hình

Mở PowerShell tại thư mục gốc `project`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Tạo cấu hình cục bộ từ các file mẫu:

```powershell
Copy-Item .env.example .env
Copy-Item academic\.env.example academic\.env
```

Điền cấu hình MySQL vào hai file `.env`: Academic đọc `academic/.env`; LMS và Sync đọc file ở project root. Root cần URL, database LMS, API key, timeout/retry và đường dẫn log; Academic cần `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`. Không commit/chụp `.env`.

## 7.3. Tạo schema và dữ liệu mẫu

Chạy nội dung schema bằng MySQL client hoặc MySQL Workbench. Ví dụ PowerShell nếu `mysql.exe` có trong PATH:

```powershell
Get-Content -Raw .\academic\schema.sql |
  mysql --host=127.0.0.1 --port=3306 --user=YOUR_MYSQL_USER --password
Get-Content -Raw .\lms\schema.sql |
  mysql --host=127.0.0.1 --port=3306 --user=YOUR_MYSQL_USER --password
```

Thay `YOUR_MYSQL_USER` bằng tài khoản local; MySQL sẽ yêu cầu mật khẩu tương tác. Hai schema tự chọn database tương ứng: `academic_db` và `lms`.

Trên database mới, nạp dữ liệu mẫu một lần:

```powershell
Set-Location .\academic
python .\seed.py
Set-Location ..
Get-Content -Raw .\lms\seed.sql |
  mysql --host=127.0.0.1 --port=3306 --user=YOUR_MYSQL_USER --password
```

Academic và LMS seed mỗi bên 12 hồ sơ. LMS seed dùng timestamp 2026-12-03, còn Academic seed đặt thời gian hiện hành; do Sync so sánh cả `updated_at`, full sync đầu có thể upsert cả 12. Không chạy seed để tái tạo ảnh/log demo hiện có.

## 7.4. Khởi chạy hai API

Từ thư mục gốc `project`, mở hai terminal riêng:

```powershell
python academic\app.py
```

```powershell
python lms\app.py
```

Giữ cả hai tiến trình mở trong khi kiểm thử. Academic lắng nghe `http://127.0.0.1:5001`; LMS lắng nghe `http://127.0.0.1:5002`. Có thể gửi `GET /students` tới Academic và `GET /users/{mssv}` tới LMS bằng Postman để xác nhận hoạt động. Không khởi chạy thêm tiến trình trên cùng cổng nếu các API đã chạy.

## 7.5. Chạy Sync và kiểm thử

Mở terminal thứ ba tại thư mục gốc `project`:

```powershell
python sync\sync_service.py --full
python sync\sync_service.py --updated-after "2026-12-03T10:00:00"
python sync\sync_service.py --retry-failed
```

Chạy từng chế độ riêng: `--full` lấy toàn bộ, `--updated-after` lọc theo mốc, `--retry-failed` chạy lại lỗi retryable mới nhất trong JSONL. Sync in số đếm và tự kết thúc; hai API tiếp tục chạy.

Chạy unit test của Sync từ project root:

```powershell
python -m unittest discover -s sync -p "test_*.py" -v
```

Lần chạy đã xác minh cho báo cáo có năm test thành công. Test dùng mock session nên không thay thế bước kiểm tra API/database thật.

## 7.6. Trình tự tái hiện kịch bản minh chứng

Trên database thử nghiệm mới, sau khi chạy schema, seed và hai API:

1. Truy vấn hai bảng, lưu ảnh mốc và gọi GET Academic.
2. PUT email SV002 tại Academic; chạy `--full`, rồi GET SV002 ở LMS.
3. Chạy lại `--full`; xác nhận bản ghi khớp được `SKIPPED`.
4. Thêm MSSV mới tại Academic với `UTC_TIMESTAMP()`; chạy `--full` và GET tại LMS.
5. Đổi email SV002; bật `/admin/simulate_down` bằng `X-API-Key`, xác nhận LMS trả 503 rồi chạy `--full`.
6. Tắt simulate-down; chạy `--retry-failed` và GET SV002 để xác minh.
7. JOIN theo MSSV và đếm bản ghi ở cả hai database.

Request điều khiển LMS cần `X-API-Key` trong Headers, không đặt key trong URL hay ảnh. Dùng database thử nghiệm riêng; demo không tự hoàn nguyên dữ liệu. Dừng API bằng `Ctrl+C`.

> **Điểm cần nắm khi vấn đáp**
> - Schema và seed chỉ chạy trên database thử nghiệm mới; không chạy seed lại trên dữ liệu đã dùng.
> - Chạy hai API trong hai terminal và Sync trong terminal thứ ba, đều từ project root.
> - `.env` tách biệt theo module và không được commit/chụp lộ.
> - Lệnh Sync chạy một lượt rồi kết thúc; APIs là các tiến trình cần giữ mở.
