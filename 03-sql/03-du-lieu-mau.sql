-- 03-du-lieu-mau.sql: dữ liệu mẫu chung của nhóm.
-- Chạy sau 01-tao-bang.sql và 02-trigger.sql, nên mọi phiếu xuất ở đây đều đã qua trigger.
-- Chạy: psql -d lab_assets -v ON_ERROR_STOP=1 -f 03-sql/03-du-lieu-mau.sql
--
-- Dữ liệu được chọn để các truy vấn có kết quả đáng xem: người có hai vai trò, chứng chỉ đã
-- hết hạn và sắp hết hạn, lô đã hết hạn còn hàng, lô sắp hết hạn, người đang ở trong phòng,
-- lượt "quên đăng xuất", dự án chưa có khoản tài trợ, thiết bị mua bằng ngân sách trường.
-- Mã tự tăng được ghi rõ (OVERRIDING SYSTEM VALUE) để dễ đọc các khóa ngoại; cuối file đặt lại bộ đếm.

BEGIN;

-- ===================== Mảng A: con người, chứng chỉ, ra vào lab =====================

INSERT INTO person (person_id, cccd, full_name, birth_date, email) OVERRIDING SYSTEM VALUE VALUES
    (1,  '079085001234', 'Trần Văn Kỹ',       '1985-03-12', 'ky.tv@ptit.edu.vn'),
    (2,  '079090002345', 'Phạm Thị Hoa',      '1990-07-25', 'hoa.pt@ptit.edu.vn'),
    (3,  '079088003456', 'Đỗ Minh Tuấn',      '1988-11-02', 'tuan.dm@ptit.edu.vn'),
    (4,  '079078004567', 'Nguyễn Văn An',     '1978-01-30', 'an.nv@ptit.edu.vn'),
    (5,  '079082005678', 'Lê Thị Bình',       '1982-05-14', 'binh.lt@ptit.edu.vn'),
    (6,  '079070006789', 'Hoàng Quốc Cường',  '1970-09-09', 'cuong.hq@ptit.edu.vn'),
    (7,  '079084007890', 'Vũ Thị Dung',       '1984-12-21', 'dung.vt@ptit.edu.vn'),
    (8,  '079001008901', 'Nguyễn Minh Khoa',  '2001-04-18', 'khoa.nm@stu.ptit.edu.vn'),
    (9,  '079004009012', 'Trần Thu Hà',       '2004-02-07', 'ha.tt@stu.ptit.edu.vn'),
    (10, '079004010123', 'Lê Quang Huy',      '2004-08-29', 'huy.lq@stu.ptit.edu.vn'),
    (11, '079005011234', 'Phan Ngọc Lan',     '2005-01-15', 'lan.pn@stu.ptit.edu.vn'),
    (12, '079004012345', 'Bùi Đức Long',      '2004-06-03', 'long.bd@stu.ptit.edu.vn'),
    (13, '079005013456', 'Đặng Thảo My',      '2005-10-10', 'my.dt@stu.ptit.edu.vn'),
    (14, '079005014567', 'Ngô Gia Nam',       '2005-03-22', NULL),
    (15, '079004015678', 'Võ Hồng Nhung',     '2004-11-30', 'nhung.vh@stu.ptit.edu.vn'),
    (16, '079005016789', 'Huỳnh Tấn Phát',    '2005-07-07', 'phat.ht@stu.ptit.edu.vn'),
    (17, '079004017890', 'Mai Anh Quân',      '2004-09-16', NULL),
    (18, '079093018901', 'Lý Bảo Sơn',        '1993-02-28', 'son.lb@ptit.edu.vn'),
    (19, '079005019012', 'Trịnh Kim Thoa',    '2005-12-01', 'thoa.tk@stu.ptit.edu.vn'),
    (20, '079087020123', 'Cao Văn Tùng',      '1987-06-19', 'tung.cv@ptit.edu.vn');

INSERT INTO person_phone (person_id, phone) VALUES
    (1, '0903123456'), (1, '02838123456'), (2, '0912345678'), (3, '0987654321'),
    (4, '0938111222'), (6, '0909333444'), (6, '+84909333445'), (8, '0977555666'),
    (9, '0966777888'), (12, '0355999000'), (18, '0944123123'), (20, '0911222333');

-- Phân lớp chồng lấn: Khoa (8) vừa là sinh viên vừa là kỹ thuật viên; Sơn (18) vừa là giảng viên vừa là nghiên cứu sinh.
INSERT INTO student (person_id, student_code, class_name, major) VALUES
    (8,  'B21DCHH008', 'D21CQHH01', 'Kỹ thuật hóa học'),
    (9,  'B22DCHH019', 'D22CQHH01', 'Kỹ thuật hóa học'),
    (10, 'B22DCHH027', 'D22CQHH01', 'Kỹ thuật hóa học'),
    (11, 'B23DCSH011', 'D23CQSH01', 'Công nghệ sinh học'),
    (12, 'B22DCHH033', 'D22CQHH02', 'Kỹ thuật hóa học'),
    (13, 'B23DCSH024', 'D23CQSH01', 'Công nghệ sinh học'),
    (14, 'B23DCVL005', 'D23CQVL01', 'Khoa học vật liệu'),
    (15, 'B22DCVL017', 'D22CQVL01', 'Khoa học vật liệu'),
    (16, 'B23DCHH041', 'D23CQHH01', 'Kỹ thuật hóa học'),
    (17, 'B22DCSH030', 'D22CQSH01', 'Công nghệ sinh học'),
    (18, 'NCS24VL002', 'NCS2024',   'Khoa học vật liệu'),
    (19, 'B23DCHH052', 'D23CQHH02', 'Kỹ thuật hóa học');

INSERT INTO lecturer (person_id, lecturer_code, academic_degree) VALUES
    (4,  'GV001', 'Tiến sĩ'),
    (5,  'GV002', 'Thạc sĩ'),
    (6,  'GV003', 'Phó giáo sư'),
    (7,  'GV004', 'Tiến sĩ'),
    (18, 'GV005', 'Thạc sĩ');

INSERT INTO staff (person_id, staff_code, position) VALUES
    (1,  'NV001', 'quản lý lab'),
    (2,  'NV002', 'kỹ thuật viên'),
    (3,  'NV003', 'quản lý lab'),
    (8,  'NV004', 'kỹ thuật viên'),
    (20, 'NV005', 'kỹ thuật viên');

-- ===================== Mảng C (phần cần trước): phòng lab, loại nguy hiểm =====================

INSERT INTO hazard_type (hazard_type_id, name, severity_level, description) VALUES
    ('GHS01', 'Chất nổ',            1, 'Có thể nổ khi va đập, nhiệt hoặc ma sát'),
    ('GHS02', 'Dễ cháy',            2, 'Chất lỏng, rắn hoặc khí dễ bắt lửa'),
    ('GHS03', 'Chất oxy hóa',       2, 'Gây cháy hoặc làm cháy mạnh hơn'),
    ('GHS05', 'Ăn mòn',             2, 'Gây bỏng da, tổn thương mắt, ăn mòn kim loại'),
    ('GHS06', 'Độc cấp tính',       1, 'Gây độc hoặc tử vong khi nuốt, hít hoặc tiếp xúc'),
    ('GHS08', 'Nguy hại sức khỏe',  2, 'Gây ung thư, đột biến hoặc tổn thương cơ quan');

INSERT INTO lab (lab_id, name, building, floor, capacity, manager_id) VALUES
    ('A2-301', 'Phòng thí nghiệm Hóa vô cơ',      'A2', 3, 24, 1),
    ('A2-302', 'Phòng thí nghiệm Hóa hữu cơ',     'A2', 3, 20, 3),
    ('B1-105', 'Phòng thí nghiệm Sinh học phân tử', 'B1', 1, 16, 1),
    ('C3-210', 'Phòng thí nghiệm Vật liệu',       'C3', 2, 12, 3);

INSERT INTO lab_hazard (lab_id, hazard_type_id) VALUES
    ('A2-301', 'GHS03'), ('A2-301', 'GHS05'), ('A2-301', 'GHS06'), ('A2-301', 'GHS08'),
    ('A2-302', 'GHS02'), ('A2-302', 'GHS06'), ('A2-302', 'GHS08'),
    ('B1-105', 'GHS08');
-- C3-210 không khai báo loại nguy hiểm nào: ai cũng vào được.

-- Chứng chỉ: có cái đã hết hạn (CC-011, CC-017) và cái sắp hết hạn trong tháng 1/2027 (CC-004, CC-014).
INSERT INTO certificate (certificate_no, person_id, hazard_type_id, issued_on, expires_on) VALUES
    ('CC-001', 1,  'GHS03', '2025-03-01', '2027-03-01'),
    ('CC-002', 1,  'GHS05', '2025-03-01', '2027-03-01'),
    ('CC-003', 1,  'GHS06', '2025-03-01', '2027-03-01'),
    ('CC-004', 2,  'GHS05', '2026-01-10', '2027-01-10'),
    ('CC-005', 2,  'GHS02', '2026-01-10', '2027-06-30'),
    ('CC-006', 3,  'GHS02', '2025-09-01', '2027-09-01'),
    ('CC-007', 3,  'GHS06', '2025-09-01', '2027-09-01'),
    ('CC-008', 3,  'GHS08', '2025-09-01', '2027-09-01'),
    ('CC-009', 4,  'GHS05', '2025-11-15', '2027-11-15'),
    ('CC-010', 4,  'GHS06', '2025-11-15', '2027-11-15'),
    ('CC-011', 8,  'GHS05', '2025-06-01', '2026-06-01'),
    ('CC-012', 8,  'GHS02', '2026-02-20', '2028-02-20'),
    ('CC-013', 9,  'GHS05', '2026-02-01', '2027-08-01'),
    ('CC-014', 9,  'GHS06', '2026-01-15', '2027-01-15'),
    ('CC-015', 10, 'GHS02', '2026-03-05', '2027-09-05'),
    ('CC-016', 11, 'GHS08', '2026-04-01', '2027-10-01'),
    ('CC-017', 12, 'GHS05', '2025-11-30', '2026-11-30'),
    ('CC-018', 18, 'GHS02', '2026-05-10', '2028-05-10'),
    ('CC-019', 18, 'GHS08', '2026-05-10', '2028-05-10'),
    ('CC-020', 20, 'GHS03', '2026-02-01', '2028-02-01'),
    ('CC-021', 20, 'GHS05', '2026-02-01', '2028-02-01'),
    ('CC-022', 20, 'GHS06', '2026-02-01', '2028-02-01'),
    ('CC-023', 20, 'GHS08', '2026-02-01', '2028-02-01'),
    ('CC-024', 6,  'GHS02', '2025-08-01', '2027-08-01'),
    ('CC-025', 6,  'GHS06', '2025-08-01', '2027-08-01'),
    ('CC-026', 6,  'GHS08', '2025-08-01', '2027-08-01'),
    ('CC-027', 1,  'GHS08', '2025-03-01', '2027-03-01'),
    ('CC-028', 4,  'GHS03', '2025-11-15', '2027-11-15'),
    ('CC-029', 4,  'GHS08', '2025-11-15', '2027-11-15'),
    ('CC-030', 2,  'GHS06', '2026-01-10', '2027-06-30'),
    ('CC-031', 2,  'GHS08', '2026-01-10', '2027-06-30'),
    ('CC-032', 8,  'GHS06', '2026-02-20', '2028-02-20'),
    ('CC-033', 8,  'GHS08', '2026-02-20', '2028-02-20'),
    ('CC-034', 10, 'GHS06', '2026-03-05', '2027-09-05'),
    ('CC-035', 10, 'GHS08', '2026-03-05', '2027-09-05'),
    ('CC-036', 13, 'GHS08', '2026-09-01', '2027-09-01');

-- Nhật ký ra vào: lượt đã ra, lượt "quên đăng xuất" (đóng lúc 22h00), và 4 người đang ở trong phòng.
-- BR-A04 (vào phòng cần chứng chỉ cho mọi loại nguy hiểm) kiểm tra ở ứng dụng. Hai người cố ý vi phạm để truy vấn
-- kiểm tra có kết quả: Trần Thu Hà (9) vào A2-301 thiếu GHS03, GHS08; Lý Bảo Sơn (18) vào A2-302 thiếu GHS06.
INSERT INTO access_log (person_id, entered_at, lab_id, exited_at, exit_mode) VALUES
    (1,  '2026-12-14 07:30', 'A2-301', '2026-12-14 17:00', 'bình thường'),
    (9,  '2026-12-14 08:05', 'A2-301', '2026-12-14 11:30', 'bình thường'),
    (10, '2026-12-14 08:10', 'A2-302', '2026-12-14 11:45', 'bình thường'),
    (4,  '2026-12-14 13:00', 'A2-301', '2026-12-14 16:20', 'bình thường'),
    (11, '2026-12-15 09:00', 'B1-105', '2026-12-15 12:00', 'bình thường'),
    (13, '2026-12-15 09:00', 'C3-210', '2026-12-15 11:00', 'bình thường'),
    (18, '2026-12-15 14:00', 'A2-302', '2026-12-15 22:00', 'quên đăng xuất'),
    (3,  '2026-12-16 07:45', 'A2-302', '2026-12-16 17:15', 'bình thường'),
    (8,  '2026-12-16 08:30', 'A2-302', '2026-12-16 12:00', 'bình thường'),
    (9,  '2026-12-16 13:30', 'A2-301', '2026-12-16 16:00', 'bình thường'),
    (12, '2026-12-17 08:00', 'C3-210', '2026-12-17 22:00', 'quên đăng xuất'),
    (6,  '2026-12-17 09:00', 'A2-302', '2026-12-17 11:30', 'bình thường'),
    (20, '2026-12-17 07:30', 'A2-301', '2026-12-17 16:30', 'bình thường'),
    (14, '2026-12-18 09:15', 'C3-210', '2026-12-18 10:45', 'bình thường'),
    (15, '2026-12-18 13:00', 'C3-210', '2026-12-18 15:30', 'bình thường'),
    (2,  '2026-12-21 07:40', 'A2-302', '2026-12-21 16:50', 'bình thường'),
    (10, '2026-12-21 08:20', 'A2-302', '2026-12-21 11:00', 'bình thường'),
    (11, '2026-12-22 08:30', 'B1-105', '2026-12-22 11:30', 'bình thường'),
    (16, '2026-12-22 09:00', 'C3-210', '2026-12-22 22:00', 'quên đăng xuất'),
    (9,  '2026-12-23 08:00', 'A2-301', '2026-12-23 10:30', 'bình thường'),
    (4,  '2026-12-23 08:00', 'A2-301', '2026-12-23 11:00', 'bình thường'),
    (1,  '2026-12-27 07:30', 'A2-301', NULL, NULL),
    (9,  '2026-12-27 08:15', 'A2-301', NULL, NULL),
    (3,  '2026-12-27 07:50', 'A2-302', NULL, NULL),
    (13, '2026-12-27 09:00', 'B1-105', NULL, NULL);

-- ===================== Mảng B: tài trợ, dự án, thiết bị =====================

INSERT INTO sponsor (sponsor_id, name, sponsor_kind, address, email, phone) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Quỹ Phát triển Khoa học và Công nghệ Quốc gia (NAFOSTED)', 'cơ quan', '39 Trần Hưng Đạo, Hà Nội', 'info@nafosted.gov.vn', '02439368473'),
    (2, 'Bộ Khoa học và Công nghệ',                    'cơ quan', '113 Trần Duy Hưng, Hà Nội', NULL, '02439439655'),
    (3, 'Công ty Cổ phần Hóa chất Đức Giang',          'cơ quan', '18/44 Đức Giang, Hà Nội', 'contact@ducgiangchem.vn', NULL),
    (4, 'Quỹ Đổi mới sáng tạo Vingroup (VINIF)',       'cơ quan', '7 Bằng Lăng 1, Hà Nội', 'vinif@vingroup.net', NULL),
    (5, 'Nguyễn Văn Hậu',                              'cá nhân', 'Quận 7, TP. Hồ Chí Minh', 'hau.nv@gmail.com', '0908777999');

INSERT INTO project (project_id, title, start_date, end_date, planned_budget, lead_lecturer_id) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Cảm biến phát hiện khí độc chi phí thấp',               '2026-01-15', '2027-12-31', 1200000000, 4),
    (2, 'Vật liệu xúc tác từ phế phẩm nông nghiệp',              '2025-09-01', '2027-08-31', 2000000000, 6),
    (3, 'Phân tích dư lượng thuốc trừ sâu trong rau',            '2026-03-01', '2027-02-28',  600000000, 5),
    (4, 'Chọn giống lúa chịu mặn bằng chỉnh sửa gen',            '2026-06-01', '2028-05-31', 3000000000, 7),
    (5, 'Pin natri-ion cho lưu trữ điện mặt trời',               '2026-10-01', '2028-09-30', 1500000000, 18);
-- Dự án 5 chưa nhận khoản tài trợ nào.

INSERT INTO funding_grant (grant_id, project_id, sponsor_id, amount, granted_on, description) OVERRIDING SYSTEM VALUE VALUES
    (1, 1, 1,  500000000, '2026-02-01', 'Kinh phí đợt 1'),
    (2, 1, 3,  200000000, '2026-07-15', 'Tài trợ mua thiết bị đo khí'),
    (3, 2, 2,  800000000, '2025-10-01', 'Đề tài cấp Bộ, đợt 1'),
    (4, 2, 1,  600000000, '2026-09-01', 'Kinh phí đợt 2'),
    (5, 3, 5,  150000000, '2026-04-10', 'Tài trợ cá nhân'),
    (6, 3, 3,  100000000, '2026-08-20', 'Tài trợ hóa chất phân tích'),
    (7, 4, 4, 1000000000, '2026-07-01', 'Học bổng nghiên cứu VINIF'),
    (8, 4, 2,  900000000, '2026-11-15', 'Đề tài cấp Bộ');

INSERT INTO equipment (equipment_id, name, equipment_type, serial_no, purchased_on, purchase_price, status, grant_id, lab_id) OVERRIDING SYSTEM VALUE VALUES
    (1,  'Máy sắc ký khí GC-2030',          'Sắc ký',        'SH-GC2030-0192', '2026-03-10', 450000000, 'tốt',      1, 'A2-302'),
    (2,  'Đầu dò khí đa kênh MultiRAE',     'Cảm biến',      'RAE-MR-5521',    '2026-08-05', 120000000, 'tốt',      2, 'A2-301'),
    (3,  'Tủ hút khí độc 1,5 m',            'An toàn',       'ESCO-FH15-7781', '2026-08-20',  65000000, 'tốt',      2, 'A2-301'),
    (4,  'Lò nung 1200°C',                  'Gia nhiệt',     'NAB-LT9-3310',   '2025-11-12', 210000000, 'tốt',      3, 'C3-210'),
    (5,  'Máy nhiễu xạ tia X để bàn',        'Phân tích',     'RIG-MINI-0042',  '2026-10-01', 550000000, 'tốt',      4, 'C3-210'),
    (6,  'Máy quang phổ UV-Vis',            'Phân tích',     'SHI-UV1900-118', '2026-05-02',  98000000, 'hỏng',     5, 'A2-302'),
    (7,  'Cân phân tích 0,1 mg',            'Cân',           'SAR-QUI-55102',  '2026-09-01',  45000000, 'tốt',      6, 'A2-301'),
    (8,  'Máy PCR thời gian thực',          'Sinh học',      'BIO-CFX96-2207', '2026-07-20', 720000000, 'tốt',      7, 'B1-105'),
    (9,  'Tủ an toàn sinh học cấp II',      'An toàn',       'ESCO-AC2-9930',  '2026-12-01', 180000000, 'tốt',      8, 'B1-105'),
    (10, 'Máy ly tâm lạnh',                 'Sinh học',      'EPP-5424R-0815', '2026-12-05', 150000000, 'tốt',      8, 'B1-105'),
    (11, 'Máy khuấy từ gia nhiệt',          'Gia nhiệt',     NULL,             '2019-04-01',   8000000, 'thanh lý', NULL, 'A2-301'),
    (12, 'Kính hiển vi quang học',          'Quan sát',      'OLY-CX23-6612',  '2022-10-10',  35000000, 'tốt',      NULL, 'B1-105');
-- Thiết bị 11 và 12 mua bằng ngân sách trường (grant_id trống).

-- ===================== Mảng C: hóa chất, lô, phiếu xuất =====================

INSERT INTO chemical (chemical_id, name, formula, cas_no, physical_state, unit) OVERRIDING SYSTEM VALUE VALUES
    (1,  'Axit sulfuric 98%',       'H2SO4',   '7664-93-9',  'lỏng', 'ml'),
    (2,  'Axit clohidric 37%',      'HCl',     '7647-01-0',  'lỏng', 'ml'),
    (3,  'Natri hidroxit',          'NaOH',    '1310-73-2',  'rắn',  'g'),
    (4,  'Etanol tuyệt đối',        'C2H5OH',  '64-17-5',    'lỏng', 'ml'),
    (5,  'Axeton',                  'C3H6O',   '67-64-1',    'lỏng', 'ml'),
    (6,  'Kali pemanganat',         'KMnO4',   '7722-64-7',  'rắn',  'g'),
    (7,  'Thủy ngân(II) clorua',    'HgCl2',   '7487-94-7',  'rắn',  'g'),
    (8,  'Natri clorua',            'NaCl',    '7647-14-5',  'rắn',  'g'),
    (9,  'Nước cất hai lần',        'H2O',     '7732-18-5',  'lỏng', 'ml'),
    (10, 'Glucozơ',                 'C6H12O6', '50-99-7',    'rắn',  'g'),
    (11, 'Formaldehyt 37%',         'HCHO',    '50-00-0',    'lỏng', 'ml');

INSERT INTO hazardous_chemical (chemical_id, un_number, storage_condition, max_issue_qty) VALUES
    (1,  'UN1830', 'Tủ axit, tránh xa chất hữu cơ và kim loại',        500),
    (2,  'UN1789', 'Tủ axit có thông gió',                             500),
    (3,  'UN1823', 'Hộp kín, nơi khô ráo',                            1000),
    (4,  'UN1170', 'Tủ chống cháy, dưới 25°C',                        2000),
    (5,  'UN1090', 'Tủ chống cháy, tránh nguồn lửa',                  1000),
    (6,  'UN1490', 'Tách riêng khỏi chất dễ cháy',                     200),
    (7,  'UN1624', 'Tủ khóa riêng, sổ theo dõi',                        10),
    (11, 'UN2209', 'Tủ có thông gió, dưới 25°C',                       100);

INSERT INTO chemical_hazard (chemical_id, hazard_type_id) VALUES
    (1, 'GHS05'), (2, 'GHS05'), (3, 'GHS05'),
    (4, 'GHS02'), (5, 'GHS02'),
    (6, 'GHS03'),
    (7, 'GHS05'), (7, 'GHS06'), (7, 'GHS08'),
    (11, 'GHS06'), (11, 'GHS08');

-- Lô 2 đã hết hạn (01/12/2026) mà vẫn còn hàng; lô 5 sắp hết hạn (20/01/2027).
INSERT INTO chemical_lot (lot_id, chemical_id, lab_id, received_on, expires_on, quantity_in) OVERRIDING SYSTEM VALUE VALUES
    (1,  1,  'A2-301', '2026-09-01', '2027-09-01',  2500),
    (2,  1,  'A2-301', '2025-06-01', '2026-12-01',  1000),
    (3,  2,  'A2-301', '2026-10-15', '2027-10-15',  2500),
    (4,  3,  'A2-301', '2026-08-01', '2028-08-01',  5000),
    (5,  4,  'A2-302', '2026-07-01', '2027-01-20', 10000),
    (6,  4,  'A2-302', '2026-11-01', '2028-11-01', 20000),
    (7,  5,  'A2-302', '2026-09-10', '2028-09-10',  5000),
    (8,  6,  'A2-301', '2026-05-01', '2027-05-01',  1000),
    (9,  7,  'A2-301', '2026-03-01', '2027-03-01',   100),
    (10, 8,  'B1-105', '2026-01-10', '2030-01-10',  5000),
    (11, 9,  'B1-105', '2026-11-20', '2027-11-20', 20000),
    (12, 10, 'B1-105', '2026-06-01', '2027-06-01',  2000),
    (13, 11, 'A2-302', '2026-10-01', '2027-04-01',   500),
    (14, 8,  'C3-210', '2026-09-01', '2029-09-01',  3000);

-- Phiếu xuất: mỗi dòng đi qua trigger (lượng còn, hạn lô, lượng tối đa, chứng chỉ của người nhận).
INSERT INTO chemical_issue (lot_id, person_id, project_id, issued_at, quantity, purpose) VALUES
    (2,  9,  1,    '2026-03-10 09:00', 300, 'Chuẩn bị dung dịch hấp thụ khí'),
    (2,  4,  1,    '2026-06-15 14:00', 200, 'Thử nghiệm cảm biến'),
    (1,  9,  1,    '2026-10-05 08:30', 400, 'Chuẩn bị dung dịch hấp thụ khí'),
    (1,  1,  NULL, '2026-11-12 10:00', 250, 'Thực hành môn Hóa vô cơ'),
    (1,  20, 2,    '2026-12-02 09:15', 500, 'Xử lý mẫu xúc tác'),
    (3,  20, 2,    '2026-11-03 13:30', 300, 'Rửa vật liệu'),
    (3,  2,  3,    '2026-11-20 08:00', 150, 'Chiết mẫu rau'),
    (4,  9,  1,    '2026-09-20 10:00', 800, 'Trung hòa dung dịch thải'),
    (4,  4,  NULL, '2026-12-09 15:00', 500, 'Thực hành môn Hóa phân tích'),
    (5,  10, 3,    '2026-07-20 09:00', 1500, 'Dung môi chiết'),
    (5,  2,  3,    '2026-09-25 14:30', 2000, 'Dung môi chiết'),
    (5,  18, 5,    '2026-10-10 10:00', 1000, 'Rửa điện cực'),
    (6,  10, 3,    '2026-12-01 08:45', 1200, 'Dung môi chiết'),
    (7,  8,  2,    '2026-10-01 09:30', 600, 'Rửa dụng cụ thủy tinh'),
    (7,  3,  NULL, '2026-12-14 11:00', 400, 'Vệ sinh phòng thí nghiệm'),
    (8,  1,  NULL, '2026-06-10 10:00', 150, 'Thực hành môn Hóa vô cơ'),
    (8,  20, 2,    '2026-11-25 13:00', 200, 'Oxy hóa mẫu'),
    (9,  20, 1,    '2026-04-15 09:00', 5,   'Mẫu chuẩn phân tích thủy ngân'),
    (9,  20, NULL, '2026-09-08 14:00', 8,   'Thực hành môn Hóa phân tích'),
    (10, 11, 4,    '2026-08-12 09:00', 250, 'Pha môi trường nuôi cấy'),
    (10, 13, NULL, '2026-12-15 09:30', 100, 'Thực hành môn Sinh học'),
    (11, 11, 4,    '2026-12-22 09:00', 3000, 'Pha dung dịch đệm'),
    (12, 17, 4,    '2026-11-05 10:00', 300, 'Môi trường nuôi cấy'),
    (13, 3,  2,    '2026-11-18 10:00', 80,  'Cố định mẫu'),
    (13, 6,  2,    '2026-12-10 15:00', 100, 'Cố định mẫu'),
    (14, 14, NULL, '2026-12-18 09:30', 200, 'Thực hành môn Vật liệu');

-- Đặt lại bộ đếm tự tăng sau khi chèn mã cố định.
SELECT setval(pg_get_serial_sequence('person', 'person_id'), (SELECT MAX(person_id) FROM person));
SELECT setval(pg_get_serial_sequence('sponsor', 'sponsor_id'), (SELECT MAX(sponsor_id) FROM sponsor));
SELECT setval(pg_get_serial_sequence('project', 'project_id'), (SELECT MAX(project_id) FROM project));
SELECT setval(pg_get_serial_sequence('funding_grant', 'grant_id'), (SELECT MAX(grant_id) FROM funding_grant));
SELECT setval(pg_get_serial_sequence('equipment', 'equipment_id'), (SELECT MAX(equipment_id) FROM equipment));
SELECT setval(pg_get_serial_sequence('chemical', 'chemical_id'), (SELECT MAX(chemical_id) FROM chemical));
SELECT setval(pg_get_serial_sequence('chemical_lot', 'lot_id'), (SELECT MAX(lot_id) FROM chemical_lot));

COMMIT;
