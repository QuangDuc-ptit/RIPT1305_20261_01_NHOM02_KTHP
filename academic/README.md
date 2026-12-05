# Academic – TV2

Academic là dịch vụ quản lý hồ sơ sinh viên của dự án. Dữ liệu được lưu trong MySQL local, database `academic_db`. API chạy tại cổng `5001`.

## Công nghệ

- Python và Flask
- MySQL local, kết nối bằng PyMySQL
- Cấu hình trong `.env`, được nạp bằng `python-dotenv`

Dữ liệu Academic cũ đã được chuyển sang MySQL local. Nếu có file `academic.db`, đó là file SQLite cũ; ứng dụng, seed và script mô phỏng không đọc file này.

## Cấu trúc thư mục

```text
academic/
├── app.py
├── schema.sql
├── seed.py
├── make_inconsistency.py
├── requirements.txt
├── .env.example          # file mẫu cấu hình
├── .env                  # thông tin cấu hình riêng; không commit
└── docs/
    ├── API_CONTRACT.md
    └── ERD.md
```

## Cài đặt và chạy

1. Cài đặt và khởi động MySQL local. Tài khoản MySQL cần có quyền tạo và sử dụng database `academic_db`, đồng thời đọc và ghi bảng trong database này.
2. Tạo và kích hoạt môi trường ảo Python theo cách bạn thường dùng.
3. Từ thư mục `academic`, cài các thư viện cần thiết:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Sao chép file `.env.example` thành `.env` trong thư mục này:

   ```powershell
   Copy-Item .env.example .env
   ```

   Điền cấu hình MySQL local vào `.env`: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`. Tên database được cố định là `academic_db`. Không chia sẻ hoặc commit `.env`.

5. Khởi tạo bảng bằng MySQL client từ thư mục `academic`. Ví dụ trong PowerShell:

   ```powershell
   Get-Content -Raw .\schema.sql | mysql --host=127.0.0.1 --port=3306 --user=YOUR_MYSQL_USER --password
   ```

   MySQL sẽ yêu cầu nhập mật khẩu. Kiểm tra đúng máy chủ trước khi chạy. Schema tạo database và bảng nếu chưa có; không tự sao chép dữ liệu cũ.

6. Chạy Academic từ thư mục `academic`:

   ```powershell
   python app.py
   ```

   API lắng nghe tại `http://127.0.0.1:5001`.

## API

- `GET /students` – lấy danh sách sinh viên.
- `GET /students?updated_after=2026-12-04T10:00:00Z` – lấy các bản ghi được cập nhật sau thời điểm chỉ định.
- `GET /students/{mssv}` – lấy thông tin một sinh viên.
- `PUT /students/{mssv}` – cập nhật một hoặc nhiều trường `full_name`, `email`, `class`, `status`.

Chi tiết request, response và mã trạng thái nằm trong [docs/API_CONTRACT.md](docs/API_CONTRACT.md). Việc chuyển cấu hình database không thay đổi API contract.

## Dữ liệu mẫu và mô phỏng không nhất quán

`python seed.py` chèn 12 bản ghi demo. Đây là thao tác chỉ thêm dữ liệu; script sẽ lỗi nếu MSSV hoặc email đã tồn tại và không tự chạy khi khởi động ứng dụng.

Sau khi có dữ liệu demo, `python make_inconsistency.py` đổi email của bốn sinh viên SV002, SV004, SV006 và SV008 trong một transaction, đồng thời cập nhật thời gian sửa đổi. Script không đổi dữ liệu đã có trên LMS. Chỉ chạy các script này khi chủ động muốn thay đổi dữ liệu trong database đang cấu hình.

## Ghi chú

- Ứng dụng, seed và script mô phỏng cùng dùng cấu hình MySQL local qua `app.get_db()`.
- `schema.sql` dùng cú pháp MySQL, InnoDB và `utf8mb4`.
- `.env`, file database và dump được bỏ qua trong Git theo `academic/.gitignore`. Không đưa thông tin đăng nhập thật vào mã nguồn.
