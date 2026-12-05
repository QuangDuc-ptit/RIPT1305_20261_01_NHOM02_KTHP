# Sync Service (TV1)

Đồng bộ một chiều từ Academic sang LMS qua HTTP API. Sync không sở hữu bảng
sinh viên; log và payload lỗi để chạy bù được lưu ở `sync/logs/sync.jsonl`.

## Cấu hình và chạy

Tạo `.env` từ `.env.example`, đặt `LMS_API_KEY`, cài dependencies tại thư mục
gốc, sau đó chạy từ thư mục gốc project:

```powershell
python -m pip install -r requirements.txt
python sync/sync_service.py --full
python sync/sync_service.py --updated-after "2026-12-03T10:00:00"
python sync/sync_service.py --retry-failed
```

Mặc định Academic/LMS chạy ở `http://127.0.0.1:5001` và
`http://127.0.0.1:5002`. Có thể cấu hình `ACADEMIC_BASE_URL`, `LMS_BASE_URL`,
`SYNC_TIMEOUT_SECONDS`, `SYNC_MAX_RETRIES`, `SYNC_RETRY_BACKOFF_SECONDS` và
`SYNC_LOG_FILE` qua biến môi trường.

Sync thử đọc bản ghi LMS trước khi upsert. Nếu dữ liệu đã giống Academic, nó
ghi `SKIPPED` và không gửi PUT. Lỗi mạng/HTTP 5xx được retry giới hạn; lỗi
cuối có thể chạy lại bằng `--retry-failed`. Bản ghi không hợp lệ bị `SKIPPED`
để tránh gửi dữ liệu sai.

Để tương thích với Academic hiện tại, bộ đọc chấp nhận cả JSON array trực tiếp
và envelope `{"ok": true, "data": [...]}`. Timestamp có timezone được chuẩn
hóa về UTC dạng `YYYY-MM-DDTHH:MM:SS` trước khi gửi LMS.

## Kiểm thử

```powershell
python -m unittest discover -s sync -p "test_*.py" -v
```
