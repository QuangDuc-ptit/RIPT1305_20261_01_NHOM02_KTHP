# Hợp đồng API

Academic là nguồn dữ liệu gốc. Sync Service đồng bộ một chiều từ Academic sang
LMS; hai ứng dụng kết nối tới hai database MySQL độc lập (`academic` và `lms`).

## Môi trường và dữ liệu

| Mục | Giá trị |
|---|---|
| Cổng Academic | `5001` |
| Cổng LMS | `5002` |
| Database nguồn | MySQL `academic` |
| Database đích | MySQL `lms` |
| Header xác thực LMS | `X-API-Key` |
| Biến môi trường cho API key | `LMS_API_KEY` |

JSON sinh viên thống nhất giữa hai hệ thống:

```json
{
  "mssv": "SV001",
  "full_name": "Nguyen Van A",
  "email": "a@uni.edu.vn",
  "class": "KTPM01",
  "status": "ACTIVE",
  "updated_at": "2026-12-03T10:00:00"
}
```

- `status` chỉ nhận `ACTIVE` hoặc `INACTIVE`.
- `updated_at` dùng chuỗi ngày giờ ISO, ví dụ `2026-12-03T10:00:00`.
- API key demo phải được cấu hình qua biến môi trường `LMS_API_KEY`, không
  hard-code trong mã nguồn. Giá trị demo chia sẻ trong tài liệu nhóm chỉ dùng
  khi chạy local.

## Academic API

Base URL: `http://localhost:5001`

| Phương thức | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/students?updated_after=<ISO time>` | Trả sinh viên có `updated_at` mới hơn mốc; bỏ tham số để lấy tất cả |
| `GET` | `/students/{mssv}` | Đọc một sinh viên |
| `PUT` | `/students/{mssv}` | Cập nhật sinh viên và tự cập nhật `updated_at` |

## LMS API

Base URL: `http://localhost:5002`

| Phương thức | Endpoint | Mô tả |
|---|---|---|
| `PUT` | `/users/{mssv}` | Upsert; cần header `X-API-Key` |
| `GET` | `/users/{mssv}` | Đọc một người dùng để đối chiếu |
| `POST` | `/admin/simulate_down` | Bật/tắt chế độ giả lập LMS không sẵn sàng |

| Mã HTTP | Ý nghĩa |
|---|---|
| `200` | Cập nhật thành công |
| `201` | Tạo mới thành công |
| `400` | Dữ liệu không hợp lệ |
| `401` | Thiếu hoặc sai API key |
| `503` | LMS đang ở chế độ không sẵn sàng |
