# Hợp đồng API

Academic là nguồn dữ liệu gốc. Sync Service đồng bộ một chiều từ Academic sang
LMS; hai ứng dụng kết nối tới hai database MySQL độc lập (`academic_db` và
`lms`).

## Môi trường và dữ liệu

| Mục | Giá trị |
|---|---|
| Cổng Academic | `5001` |
| Cổng LMS | `5002` |
| Database nguồn | MySQL `academic_db` |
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
  "updated_at": "2026-12-03T10:00:00Z"
}
```

- `status` chỉ nhận `ACTIVE` hoặc `INACTIVE`.
- Academic trả `updated_at` ở UTC theo ISO 8601 có hậu tố `Z`, ví dụ
  `2026-12-03T10:00:00Z`. Trước khi gửi LMS, Sync chuẩn hóa timestamp về UTC
  dạng `YYYY-MM-DDTHH:MM:SS` không có hậu tố `Z`, theo định dạng LMS nhận.
- Bản ghi sinh viên gồm `mssv`, `full_name`, `email`, `class`, `status`,
  `updated_at`. Với LMS `PUT`, MSSV trong URL phải trùng `mssv` trong JSON.
- API key demo phải được cấu hình qua biến môi trường `LMS_API_KEY`, không
  hard-code trong mã nguồn. Giá trị demo chia sẻ trong tài liệu nhóm chỉ dùng
  khi chạy local.

## Quy ước JSON

Các response thành công dùng chung envelope:

```json
{
  "ok": true,
  "data": {}
}
```

`data` là một object cho thao tác trên một sinh viên, hoặc một array cho danh
sách. Lỗi dùng chung envelope:

```json
{
  "ok": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Trường email không hợp lệ"
  }
}
```

Không trả stack trace hoặc thông tin kết nối database trong response lỗi.

## Academic API

Base URL: `http://localhost:5001`

| Phương thức | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/students?updated_after=<ISO time>` | Trả sinh viên có `updated_at` mới hơn mốc; bỏ tham số để lấy tất cả |
| `GET` | `/students/{mssv}` | Đọc một sinh viên |
| `PUT` | `/students/{mssv}` | Cập nhật sinh viên và tự tạo `updated_at` mới |

- `GET /students` trả `200` với `data` là danh sách.
- `GET /students/{mssv}` trả `200` với `data` là sinh viên; không có MSSV thì
  trả `404 NOT_FOUND`.
- `PUT /students/{mssv}` nhận một hoặc nhiều trường cần cập nhật trong
  `full_name`, `email`, `class`, `status`; đây là cập nhật một phần. MSSV lấy
  từ URL, không cần gửi trong body. `updated_at` do Academic quản lý và không
  nhận từ client. Trả `200` với `data` là bản ghi sau cập nhật.

## LMS API

Base URL: `http://localhost:5002`

| Phương thức | Endpoint | Mô tả |
|---|---|---|
| `PUT` | `/users/{mssv}` | Upsert; cần header `X-API-Key` và JSON sinh viên đầy đủ |
| `GET` | `/users/{mssv}` | Đọc một người dùng để đối chiếu |
| `POST` | `/admin/simulate_down` | Đặt rõ trạng thái giả lập; cần header `X-API-Key` |

`PUT /users/{mssv}` nhận đủ sáu trường JSON sinh viên, bao gồm
`updated_at` từ Academic. Trả `201` khi tạo mới, `200` khi MSSV đã tồn tại
(kể cả gửi lại cùng dữ liệu); `data` chứa bản ghi đã lưu. Gửi lại cùng request
không tạo bản ghi trùng.

`POST /admin/simulate_down` nhận JSON:

```json
{
  "down": true
}
```

`down` phải là boolean. Trả `200` với `{"ok": true, "data": {"down": true}}`.
Gửi `{"down": false}` để bật LMS lại. Endpoint điều khiển này vẫn hoạt động
khi LMS đang giả lập ngừng; chỉ các endpoint `/users` trả `503` trong trạng
thái đó. Dùng `down` tường minh thay vì lệnh toggle để gọi lặp lại luôn cho
cùng một kết quả.

## Mã lỗi

| HTTP | `error.code` | Khi nào dùng |
|---|---|---|
| `400` | `VALIDATION_ERROR` | Request JSON/trường không hợp lệ, email sai định dạng hoặc `status` không hợp lệ |
| `401` | `UNAUTHORIZED` | Thiếu hoặc sai `X-API-Key` trên LMS `PUT`/admin |
| `404` | `NOT_FOUND` | Không tìm thấy MSSV |
| `500` | `INTERNAL_SERVER_ERROR` | Lỗi kết nối hoặc thao tác database; không tiết lộ chi tiết nội bộ |
| `503` | `SERVICE_UNAVAILABLE` | LMS đang giả lập ngừng hoạt động |

Với lỗi `400/401/404/500/503`, response dùng error envelope ở trên; `message`
nêu nguyên nhân ngắn gọn, không bao gồm bí mật hoặc stack trace. Cả Academic
và LMS dùng mã `INTERNAL_SERVER_ERROR` cho lỗi HTTP `500`.
