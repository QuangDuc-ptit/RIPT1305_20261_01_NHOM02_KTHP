# Phụ lục

## Phụ lục A. Phân công và đóng góp

| Thành viên | Vai trò theo phân công | Họ tên/MSSV |
|---|---|---|
| TV1 – Nhóm trưởng | Sync Service, tích hợp và log | [CẦN XÁC NHẬN: Họ tên – MSSV] |
| TV2 | Academic API và database nguồn | [CẦN XÁC NHẬN: Họ tên – MSSV] |
| TV3 | LMS API, kiểm thử và đóng gói | [CẦN XÁC NHẬN: Họ tên – MSSV] |

Nhóm cần rà soát và điều chỉnh bảng theo đóng góp thực tế của từng thành viên trước khi nộp. Phân công không thay thế yêu cầu mỗi thành viên hiểu được kiến trúc và luồng tích hợp tổng thể.

## Phụ lục B. Công cụ hỗ trợ

Trong quá trình thực hiện, nhóm sử dụng Python, Flask, MySQL, MySQL Workbench, Postman, Git/GitHub và trợ lý AI tích hợp trong môi trường VS Code để hỗ trợ khảo sát, gỡ lỗi và soạn thảo bản nháp. Nhóm chịu trách nhiệm kiểm tra nội dung với repository, chạy thử lệnh/test, xác nhận ảnh minh chứng và chỉnh sửa báo cáo trước khi nộp.

> [CẦN XÁC NHẬN: Ghi chính xác tên công cụ AI và phạm vi sử dụng theo thực tế của nhóm.]

## Phụ lục C. Danh sách tệp nộp

1. Các tệp Markdown của báo cáo trong `docs/report/`.
2. Tệp báo cáo DOCX và PDF sau khi xuất, nếu công cụ trên máy hỗ trợ.
3. Mã nguồn Academic, LMS và Sync Service trong các thư mục tương ứng.
4. Schema, dữ liệu seed và các file `.env.example`.
5. 19 ảnh minh chứng trong `Ảnh báo cáo tích hợp/`.
6. Log JSONL của lượt demo; cần xác nhận chính sách nộp log vì log chứa payload dữ liệu giả lập.

## Phụ lục D. Phạm vi diễn giải minh chứng

- Ảnh 01–02 được dùng làm mốc dữ liệu trước kịch bản đổi email; log có một lượt sync 12 thành công trước đó nên không mô tả hai ảnh này là trạng thái trước lần sync đầu.
- Kịch bản thay đổi email có minh chứng theo request Postman cho SV002. Script `academic/make_inconsistency.py` có khả năng thay đổi bốn email nhưng không có bằng chứng trong log/ảnh cho thấy đã chạy trong phiên demo.
- Ảnh 18 đối chiếu email của SV002 và SV013; ảnh 19 đếm 13 dòng mỗi database. Không diễn giải hai truy vấn này thành so sánh từng trường của tất cả hồ sơ.
- Unit tests có trường hợp email không hợp lệ; không có ảnh Postman riêng cho trường hợp này. Kịch bản lỗi live được chứng minh bằng LMS trả 503.
