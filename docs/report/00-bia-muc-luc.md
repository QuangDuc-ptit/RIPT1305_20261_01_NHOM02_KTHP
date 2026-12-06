# [CẦN XÁC NHẬN: Tên trường]

## [CẦN XÁC NHẬN: Tên khoa]

### BÁO CÁO BÀI TẬP LỚN

**Học phần:** Nhập môn Tích hợp hệ thống<br>
**Giảng viên:** TS. Nguyễn Huy Trung<br>
**Chủ đề 01:** Tích hợp dữ liệu giữa các hệ thống độc lập nhằm khắc phục Data Silos

**Nhóm:** [CẦN XÁC NHẬN: Tên nhóm]

| Thành viên | Họ tên | MSSV | Phần phụ trách |
|---|---|---|---|
| TV1 – Nhóm trưởng | [CẦN XÁC NHẬN] | [CẦN XÁC NHẬN] | Sync Service |
| TV2 | [CẦN XÁC NHẬN] | [CẦN XÁC NHẬN] | Academic |
| TV3 | [CẦN XÁC NHẬN] | [CẦN XÁC NHẬN] | LMS, kiểm thử và đóng gói |

[CẦN XÁC NHẬN: Lớp, địa điểm và thời gian nộp]

---

# Mục lục

1. [Giới thiệu và bài toán](01-gioi-thieu.md)
2. [Cơ sở lý thuyết](02-co-so-ly-thuyet.md)
3. [Phân tích và thiết kế](03-phan-tich-thiet-ke.md)
4. [Triển khai](04-trien-khai.md)
5. [Kiểm thử và kết quả](05-kiem-thu-ket-qua.md)
6. [Đánh giá, hạn chế và hướng mở rộng](06-danh-gia.md)
7. [Hướng dẫn cài đặt và chạy lại demo](07-huong-dan-chay.md)
8. [Kết luận](08-ket-luan.md)
9. [Tài liệu tham khảo](09-tai-lieu-tham-khao.md)
10. [Phụ lục](10-phu-luc.md)

> Số trang, mục lục tự động, danh mục hình và danh mục bảng sẽ được tạo/cập nhật khi xuất DOCX. Các trường thông tin nhóm còn thiếu được để dấu `[CẦN XÁC NHẬN]`.

# Danh mục hình

| Số hình | Tên hình |
|---|---|
| 5.1 | Bảng Academic trước kịch bản cập nhật |
| 5.2 | Bảng LMS trước kịch bản cập nhật |
| 5.3 | Academic GET – phần đầu response |
| 5.4 | Academic GET – phần cuối response |
| 5.5 | Cập nhật email SV002 tại Academic |
| 5.6 | Kết quả full sync sau cập nhật email |
| 5.7 | Xác minh email SV002 ở LMS |
| 5.8 | Kết quả chạy lặp full sync |
| 5.9 | Xác nhận SV013 tại Academic |
| 5.10 | Full sync tạo SV013 tại LMS |
| 5.11 | GET SV013 tại LMS |
| 5.12 | Cập nhật email mới trước outage |
| 5.13 | Bật chế độ LMS down |
| 5.14 | LMS trả 503 khi down |
| 5.15 | Kết quả full sync khi LMS down |
| 5.16 | Khôi phục LMS |
| 5.17 | Kết quả chạy bù |
| 5.18 | Xác minh SV002 sau chạy bù |
| 5.19 | Đối chiếu email cuối ở hai database |
| 5.20 | Đếm số bản ghi cuối |

# Danh mục bảng

| Số bảng | Tên bảng |
|---|---|
| 2.1 | So sánh các phương án tích hợp cho bài toán |
| 3.1 | Yêu cầu chức năng của mô hình |
| 3.2 | Các endpoint liên quan trực tiếp đến luồng tích hợp |
| 4.1 | Cấu trúc các thành phần liên quan đến báo cáo |
| 5.1 | Tổng hợp các ca kiểm thử |
| 6.1 | Đối chiếu kết quả với yêu cầu đề tài |
