# Kiến trúc và luồng dữ liệu

Academic là nguồn dữ liệu gốc. Dữ liệu sinh viên chỉ đồng bộ một chiều qua
Sync Service; Academic và LMS giữ hai database MySQL độc lập.

## Kiến trúc tổng thể

```mermaid
flowchart LR
    A[Academic API<br/>Flask :5001] -->|GET students<br/>full hoặc updated_after| S[Sync Service<br/>TV1]
    S -->|GET user để so sánh<br/>PUT upsert + X-API-Key| L[LMS API<br/>Flask :5002]
    A --- DA[(MySQL<br/>academic)]
    L --- DL[(MySQL<br/>lms)]
    S -->|SUCCESS / FAILED / SKIPPED<br/>payload lỗi để chạy bù| LOG[(sync/logs/sync.jsonl)]
```

Hai database không dùng chung bảng. Sync Service truy cập dữ liệu qua API thay
vì kết nối trực tiếp vào database của Academic hoặc LMS. API key được đọc từ
biến môi trường và không lưu trong Git.

## Luồng đồng bộ và xử lý lỗi

```mermaid
sequenceDiagram
    participant A as Academic API
    participant S as Sync Service
    participant L as LMS API
    participant J as JSONL sync log

    S->>A: GET /students?updated_after=... (hoặc full)
    A-->>S: Danh sách sinh viên
    loop Mỗi sinh viên
        S->>S: Validate trường, email, status, updated_at
        alt Dữ liệu không hợp lệ
            S->>J: Ghi SKIPPED và lý do
        else Hợp lệ
            S->>L: GET /users/{mssv}
            alt LMS đã có dữ liệu giống hệt
                L-->>S: 200 + bản ghi hiện tại
                S->>J: Ghi SKIPPED (không PUT thừa)
            else Chưa có hoặc dữ liệu khác
                S->>L: PUT /users/{mssv} + X-API-Key
                alt Upsert thành công
                    L-->>S: 200 cập nhật hoặc 201 tạo mới
                    S->>J: Ghi SUCCESS
                else Lỗi tạm thời sau số lần retry giới hạn
                    L-->>S: 5xx hoặc không kết nối được
                    S->>J: Ghi FAILED + payload có thể chạy bù
                end
            end
        end
    end
    S->>J: --retry-failed gửi lại lỗi mạng/5xx đã lưu
```

Luồng demo tích hợp: sửa email ở Academic → chạy sync → kiểm tra LMS đã đổi →
chạy sync lần nữa để thấy `SKIPPED` → mô phỏng LMS không sẵn sàng → khôi phục
LMS và chạy bù các bản ghi lỗi. Endpoint giả lập lỗi do module LMS cung cấp;
hãy xác nhận endpoint đó có sẵn trước buổi demo.
