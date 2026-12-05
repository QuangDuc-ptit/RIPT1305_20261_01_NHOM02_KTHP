# Tích hợp dữ liệu Academic và LMS

Dự án mô phỏng đồng bộ dữ liệu sinh viên một chiều từ hệ thống Academic sang
LMS thông qua Sync Service. Academic là nguồn dữ liệu gốc; các dịch vụ được
xây dựng bằng Flask và Academic, LMS sử dụng hai cơ sở dữ liệu MySQL độc lập.

## Công nghệ

- Python và Flask cho các API Academic, LMS và Sync Service.
- MySQL với một cơ sở dữ liệu riêng cho Academic và một cơ sở dữ liệu riêng
  cho LMS.
- Academic chạy cổng `5001`; LMS chạy cổng `5002`.

## Cấu trúc

- `academic/`: API và dữ liệu hệ thống nguồn (TV2).
- `lms/`: API và dữ liệu hệ thống đích (TV3).
- `sync/`: dịch vụ đồng bộ, kiểm tra dữ liệu và ghi nhật ký (TV1 - nhóm trưởng).
- `docs/`: [hợp đồng API](docs/api-contract.md), [kiến trúc](docs/architecture.md),
  [lý thuyết tích hợp](docs/integration-theory.md), báo cáo và minh chứng.

## Cài môi trường

Yêu cầu Python 3.10+ và Postman. Tạo môi trường ảo rồi cài các thư viện:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Tạo hai database MySQL riêng tên `academic_db` và `lms`. Academic đọc cấu hình
kết nối từ `academic/.env` (tạo từ [academic/.env.example](academic/.env.example));
LMS và Sync đọc cấu hình từ file `.env` ở thư mục gốc (tạo từ
[.env.example](.env.example)). Điền cùng thông tin máy chủ MySQL vào cả hai
file cấu hình. Không commit file `.env` hoặc mật khẩu thật.

## Trạng thái

Đây là khung dự án và hợp đồng API đã thống nhất. Mỗi thành viên phát triển
trong module được giao; thống nhất thay đổi hợp đồng API với cả nhóm trước khi sửa.
