# Từ điển dữ liệu

Sinh tự động từ `02-design/schema.py` (`python3 02-design/schema.py dict`). Sửa ở schema.py, không sửa file này.

19 bảng. Cột theo ISO/IEC 11179 như giảng viên yêu cầu. Loại khóa: PK = khóa chính, FK = khóa ngoại, UQ = khóa ứng viên (UNIQUE).

## Mảng A – con người, chứng chỉ, ra vào lab

### `person` (Người)

Lớp cha của phân lớp chồng lấn, toàn phần.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Khóa thay thế |
| `cccd` | CHAR(12) | UQ | Không |  | Số CCCD, 12 chữ số, duy nhất; mã hóa khi lưu (NFR-A02) |
| `full_name` | VARCHAR(100) |  | Không |  | Họ tên |
| `birth_date` | DATE |  | Không |  | Ngày sinh |
| `email` | VARCHAR(255) |  | Có |  | Email |

### `person_phone` (Người: số điện thoại (đa trị))

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK, FK → `person` | Không |  |  |
| `phone` | VARCHAR(15) | PK | Không |  | Chỉ chữ số, có thể bắt đầu bằng + |

### `student` (Sinh viên)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK, FK → `person` | Không |  | Lớp con của Người |
| `student_code` | VARCHAR(12) | UQ | Không |  | Mã sinh viên |
| `class_name` | VARCHAR(20) |  | Không |  | Lớp |
| `major` | VARCHAR(100) |  | Không |  | Ngành |

### `lecturer` (Giảng viên)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK, FK → `person` | Không |  | Lớp con của Người |
| `lecturer_code` | VARCHAR(12) | UQ | Không |  | Mã giảng viên |
| `academic_degree` | VARCHAR(30) |  | Không |  | Học vị |

### `staff` (Nhân viên)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK, FK → `person` | Không |  | Lớp con của Người |
| `staff_code` | VARCHAR(12) | UQ | Không |  | Mã nhân viên |
| `position` | VARCHAR(30) |  | Không |  | Chức vụ: 'kỹ thuật viên', 'quản lý lab' |

### `certificate` (Chứng chỉ)

"Còn hạn" là thuộc tính dẫn xuất, không lưu.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `certificate_no` | VARCHAR(20) | PK | Không |  | Số chứng chỉ |
| `person_id` | INTEGER | FK → `person` | Không |  | Người sở hữu (liên kết SỞ HỮU) |
| `hazard_type_id` | VARCHAR(10) | FK → `hazard_type` | Không |  | Loại nguy hiểm được phép tiếp cận (CHO PHÉP TIẾP CẬN) |
| `issued_on` | DATE |  | Không |  | Ngày cấp |
| `expires_on` | DATE |  | Không |  | CHECK expires_on > issued_on (BR-A05) |

### `access_log` (Nhật ký ra vào (thực thể yếu))

Một người không có hai lượt chưa ra cùng lúc (BR-A02): chỉ mục duy nhất trên person_id WHERE exited_at IS NULL.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `person_id` | INTEGER | PK, FK → `person` | Không |  | Chủ của thực thể yếu (CÓ LƯỢT VÀO) |
| `entered_at` | TIMESTAMP | PK | Không |  | Khóa riêng phần: thời điểm vào |
| `lab_id` | VARCHAR(10) | FK → `lab` | Không |  | Phòng (liên kết TẠI) |
| `exited_at` | TIMESTAMP |  | Có |  | CHECK exited_at > entered_at (BR-A01); trống = còn trong phòng |
| `exit_mode` | VARCHAR(20) |  | Có |  | 'bình thường' hoặc 'quên đăng xuất'; trống khi và chỉ khi exited_at trống (BR-A06) |

## Mảng B – tài trợ, dự án, thiết bị

### `sponsor` (Nhà tài trợ)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `sponsor_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã nhà tài trợ |
| `name` | VARCHAR(200) |  | Không |  | Tên |
| `sponsor_kind` | VARCHAR(10) |  | Không |  | 'cơ quan' hoặc 'cá nhân' |
| `address` | VARCHAR(255) |  | Có |  | Địa chỉ |
| `email` | VARCHAR(255) |  | Có |  | Email |
| `phone` | VARCHAR(15) |  | Có |  | Số điện thoại |

### `project` (Dự án nghiên cứu)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `project_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã dự án |
| `title` | VARCHAR(255) |  | Không |  | Tên dự án |
| `start_date` | DATE |  | Không |  | Ngày bắt đầu |
| `end_date` | DATE |  | Có |  | CHECK end_date > start_date |
| `planned_budget` | NUMERIC(15,2) |  | Có |  | Kinh phí dự kiến, CHECK >= 0 |
| `lead_lecturer_id` | INTEGER | FK → `lecturer` | Không |  | Giảng viên chủ nhiệm (CHỦ NHIỆM) |

### `funding_grant` (Khoản tài trợ)

Tên bảng không dùng "grant" vì đó là từ khóa SQL.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `grant_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã tài trợ |
| `project_id` | INTEGER | FK → `project` | Không |  | Dự án nhận (NHẬN, BR-B02) |
| `sponsor_id` | INTEGER | FK → `sponsor` | Không |  | Nhà tài trợ cấp (CẤP, BR-B03) |
| `amount` | NUMERIC(15,2) |  | Không |  | CHECK amount > 0 (BR-B01) |
| `granted_on` | DATE |  | Không |  | Ngày tài trợ; nằm trong thời gian dự án (BR-B04, ứng dụng) |
| `description` | VARCHAR(255) |  | Có |  | Nội dung tài trợ |

### `equipment` (Thiết bị)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `equipment_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã thiết bị |
| `name` | VARCHAR(200) |  | Không |  | Tên thiết bị |
| `equipment_type` | VARCHAR(50) |  | Không |  | Loại thiết bị |
| `serial_no` | VARCHAR(50) | UQ | Có |  | Số serial |
| `purchased_on` | DATE |  | Có |  | Ngày mua |
| `purchase_price` | NUMERIC(15,2) |  | Có |  | Giá mua, CHECK >= 0 |
| `status` | VARCHAR(10) |  | Không | 'tốt' | 'tốt', 'hỏng' hoặc 'thanh lý' |
| `grant_id` | INTEGER | FK → `funding_grant` | Có |  | Khoản tài trợ đã mua (MUA BẰNG); trống = ngân sách trường |
| `lab_id` | VARCHAR(10) | FK → `lab` | Không |  | Phòng đặt thiết bị (ĐẶT TẠI) |

## Mảng C – phòng lab, hóa chất, tồn kho

### `lab` (Phòng lab)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `lab_id` | VARCHAR(10) | PK | Không |  | Mã phòng, ví dụ 'A2-301' |
| `name` | VARCHAR(100) |  | Không |  | Tên phòng |
| `building` | VARCHAR(20) |  | Không |  | Tòa nhà |
| `floor` | SMALLINT |  | Không |  | Tầng |
| `capacity` | SMALLINT |  | Không |  | Sức chứa, CHECK capacity > 0 |
| `manager_id` | INTEGER | FK → `staff` | Không |  | Nhân viên phụ trách (PHỤ TRÁCH) |

### `hazard_type` (Loại nguy hiểm)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `hazard_type_id` | VARCHAR(10) | PK | Không |  | Mã loại nguy hiểm theo GHS, ví dụ 'GHS02' |
| `name` | VARCHAR(100) |  | Không |  | Tên loại, ví dụ 'Dễ cháy' |
| `severity_level` | SMALLINT |  | Không |  | CHECK severity_level BETWEEN 1 AND 4 (1 = cao nhất) |
| `description` | VARCHAR(255) |  | Có |  | Mô tả |

### `lab_hazard` (PHÒNG CÓ NGUY CƠ (M:N))

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `lab_id` | VARCHAR(10) | PK, FK → `lab` | Không |  |  |
| `hazard_type_id` | VARCHAR(10) | PK, FK → `hazard_type` | Không |  |  |

### `chemical` (Hóa chất)

Lớp cha của phân lớp một phần.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `chemical_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã hóa chất |
| `name` | VARCHAR(200) |  | Không |  | Tên hóa chất |
| `formula` | VARCHAR(50) |  | Có |  | Công thức |
| `cas_no` | VARCHAR(12) | UQ | Có |  | Số CAS; hỗn hợp tự pha có thể không có |
| `physical_state` | VARCHAR(5) |  | Không |  | 'rắn', 'lỏng' hoặc 'khí' |
| `unit` | VARCHAR(10) |  | Không |  | Đơn vị tính (g, ml, …) cho lô và phiếu xuất |

### `hazardous_chemical` (Hóa chất nguy hiểm)

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `chemical_id` | INTEGER | PK, FK → `chemical` | Không |  | Lớp con của Hóa chất |
| `un_number` | VARCHAR(6) |  | Không |  | Số UN, ví dụ 'UN1830' |
| `storage_condition` | VARCHAR(255) |  | Không |  | Điều kiện bảo quản |
| `max_issue_qty` | NUMERIC(10,3) |  | Không |  | Lượng xuất tối đa mỗi lần, CHECK > 0 (BR-C06) |

### `chemical_hazard` (HÓA CHẤT CÓ NGUY CƠ (M:N))

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `chemical_id` | INTEGER | PK, FK → `hazardous_chemical` | Không |  |  |
| `hazard_type_id` | VARCHAR(10) | PK, FK → `hazard_type` | Không |  |  |

### `chemical_lot` (Lô hóa chất)

"Số lượng còn lại" là thuộc tính dẫn xuất, tính từ chemical_issue.

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `lot_id` | INTEGER | PK | Không | tự tăng (IDENTITY) | Mã lô |
| `chemical_id` | INTEGER | FK → `chemical` | Không |  | Hóa chất của lô (CỦA) |
| `lab_id` | VARCHAR(10) | FK → `lab` | Không |  | Phòng cất lô (CẤT TẠI) |
| `received_on` | DATE |  | Không |  | Ngày nhập |
| `expires_on` | DATE |  | Không |  | CHECK expires_on > received_on (BR-C01) |
| `quantity_in` | NUMERIC(10,3) |  | Không |  | Số lượng nhập, CHECK > 0 (BR-C02) |

### `chemical_issue` (Phiếu xuất hóa chất)

Không sửa hay xóa sau khi lập (NFR-C02).

| Tên thuộc tính | Kiểu dữ liệu | Loại khóa | Cho phép NULL? | Giá trị mặc định | Quy tắc nghiệp vụ / Ràng buộc |
|---|---|---|---|---|---|
| `issue_no` | INTEGER | PK | Không | tự tăng (IDENTITY) | Số phiếu |
| `lot_id` | INTEGER | FK → `chemical_lot` | Không |  | Lô xuất (XUẤT TỪ) |
| `person_id` | INTEGER | FK → `person` | Không |  | Người nhận (LẤY) |
| `project_id` | INTEGER | FK → `project` | Có |  | Dự án dùng (DÙNG CHO); trống = thực hành môn học |
| `issued_at` | TIMESTAMP |  | Không | CURRENT_TIMESTAMP | Thời điểm xuất |
| `quantity` | NUMERIC(10,3) |  | Không |  | CHECK quantity > 0 (BR-C02); BR-C03 đến BR-C06 kiểm tra bằng trigger |
| `purpose` | VARCHAR(255) |  | Có |  | Mục đích |
