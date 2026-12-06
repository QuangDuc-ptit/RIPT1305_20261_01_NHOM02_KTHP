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
5. 33 ảnh minh chứng trong `docs/evidence/`.
6. Log JSONL của lượt demo; cần xác nhận chính sách nộp log vì log chứa payload dữ liệu giả lập.

## Phụ lục D. Phạm vi diễn giải minh chứng

- Ảnh 05–08 ghi nhận baseline database và API; ảnh 09 ghi nhận lượt baseline sync đầu tiên với 12 `SUCCESS`, ảnh 10 xác nhận không còn email lệch.
- Ảnh 11–17 ghi đủ chuỗi Data Silos cho SV003: thay đổi tại Academic, email lệch trước sync, LMS còn giá trị cũ, sync, log, đối chiếu sau sync và GET giá trị mới.
- Ảnh 32 đối chiếu email SV002 và SV013; ảnh 33 đếm 13 dòng mỗi database. Không diễn giải hai truy vấn này thành so sánh từng trường của tất cả hồ sơ.
- Email không hợp lệ chỉ được kiểm thử tự động; chưa có lần chạy live bằng SQL cho SV006. Kịch bản 503 trong ảnh là giả lập bằng endpoint điều khiển; chưa tắt tiến trình LMS thật.
