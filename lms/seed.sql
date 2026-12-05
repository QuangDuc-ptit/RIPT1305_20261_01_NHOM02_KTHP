USE lms;

START TRANSACTION;

SET @seed_time = UTC_TIMESTAMP();

INSERT INTO lms_users
(mssv, full_name, email, `class`, status, updated_at)
VALUES
('SV001', 'Nguyen Van An', 'an.updated@uni.edu.vn', 'KTPM01', 'ACTIVE', @seed_time),
('SV002', 'Tran Thi Binh', 'binh.tran@uni.edu.vn', 'KTPM01', 'ACTIVE', @seed_time),
('SV003', 'Le Quang Cuong', 'cuong.le@uni.edu.vn', 'KTPM02', 'ACTIVE', @seed_time),
('SV004', 'Pham Minh Duc', 'duc.pham@uni.edu.vn', 'KTPM02', 'ACTIVE', @seed_time),
('SV005', 'Hoang Thi Dung', 'dung.hoang@uni.edu.vn', 'HTTT01', 'ACTIVE', @seed_time),
('SV006', 'Vu Thanh Giang', 'giang.vu@uni.edu.vn', 'HTTT01', 'ACTIVE', @seed_time),
('SV007', 'Dang Hoang Hai', 'hai.dang@uni.edu.vn', 'KTPM03', 'ACTIVE', @seed_time),
('SV008', 'Bui Ngoc Hanh', 'hanh.bui@uni.edu.vn', 'KTPM03', 'ACTIVE', @seed_time),
('SV009', 'Nguyen Thi Thu Huong', 'huong.nguyen@uni.edu.vn', 'HTTT02', 'ACTIVE', @seed_time),
('SV010', 'Tran Nguyen Hoang Long', 'long.tran@uni.edu.vn', 'KTPM01', 'ACTIVE', @seed_time),
('SV011', 'Le Thi Minh Chau', 'chau.le@uni.edu.vn', 'HTTT02', 'ACTIVE', @seed_time),
('SV012', 'Pham Nguyen Thi Thanh Thuy', 'thuy.pham@uni.edu.vn', 'KTPM02', 'ACTIVE', @seed_time)
AS new
ON DUPLICATE KEY UPDATE
    full_name = new.full_name,
    email = new.email,
    `class` = new.class,
    status = new.status,
    updated_at = new.updated_at;

COMMIT;

SELECT * FROM lms_users ORDER BY mssv;

SELECT COUNT(*) AS total_students
FROM lms_users;