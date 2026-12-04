# Tích hợp dữ liệu Academic và LMS

Dự án mô phỏng đồng bộ dữ liệu sinh viên một chiều từ hệ thống Academic sang
LMS thông qua Sync Service. Academic là nguồn dữ liệu gốc; các dịch vụ được
xây dựng bằng Flask và Academic, LMS sử dụng hai cơ sở dữ liệu MySQL độc lập.

## Công nghệ

- Python và Flask cho các API Academic, LMS và Sync Service.
- MySQL với một cơ sở dữ liệu riêng cho Academic và một cơ sở dữ liệu riêng
  cho LMS.

## Cấu trúc

- `academic/`: API và dữ liệu hệ thống nguồn (TV2).
- `lms/`: API và dữ liệu hệ thống đích (TV3).
- `sync/`: dịch vụ đồng bộ, kiểm tra dữ liệu và ghi nhật ký (TV1 - nhóm trưởng).
- `docs/`: hợp đồng API, sơ đồ kiến trúc, báo cáo và minh chứng.

## Hợp đồng API

- Academic: `GET /students`, `GET /students/{mssv}`,
  `PUT /students/{mssv}`.
- LMS: `PUT /users/{mssv}` (upsert, cần header `X-API-Key`),
  `GET /users/{mssv}`.
- LMS kiểm tra dữ liệu và có thể trả `400`, `401`, `201` hoặc `200`;
  chế độ mô phỏng ngừng hoạt động trả `503`.
- Dữ liệu sinh viên dùng các trường `mssv`, `full_name`, `email`, `class`,
  `status`, `updated_at`.

## Trạng thái

Đây là khung thư mục ban đầu. Mỗi thành viên phát triển trong module được giao;
thống nhất thay đổi hợp đồng API với cả nhóm trước khi sửa.
