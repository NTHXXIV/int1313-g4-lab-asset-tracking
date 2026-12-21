# Ánh xạ và chuẩn hóa – Mảng A: con người, chứng chỉ, ra vào lab

Nguồn: sơ đồ EER `02-design/eer-v2.png` và `01-requirements/mang-a-con-nguoi.md`. Kiểu dữ liệu và ràng buộc của từng cột ở `02-design/tu-dien-du-lieu.md`. Quy tắc ánh xạ theo Elmasri và Navathe, chương 9.

Ký hiệu: khóa chính **in đậm**, khóa ngoại ghi `→ bảng`.

## 1. Lược đồ quan hệ

- `person`(**person_id**, cccd, full_name, birth_date, email)
- `person_phone`(**person_id** → person, **phone**)
- `student`(**person_id** → person, student_code, class_name, major)
- `lecturer`(**person_id** → person, lecturer_code, academic_degree)
- `staff`(**person_id** → person, staff_code, position)
- `certificate`(**certificate_no**, person_id → person, hazard_type_id → hazard_type, issued_on, expires_on)
- `access_log`(**person_id** → person, **entered_at**, lab_id → lab, exited_at, exit_mode)

Khóa ứng viên khác: `person.cccd`, `student.student_code`, `lecturer.lecturer_code`, `staff.staff_code`.

## 2. Quy tắc ánh xạ đã dùng

| Phần của EER | Bước (Elmasri) | Kết quả |
|---|---|---|
| Thực thể Người | Bước 1: thực thể thường | `person`. Thêm khóa thay thế `person_id`; số CCCD thành khóa ứng viên (UNIQUE) để mã hóa được và không bị chép sang các bảng khác (NFR-A02) |
| Thuộc tính đa trị "các số điện thoại" | Bước 6 | Bảng riêng `person_phone`, khóa = `person_id` + `phone` |
| Phân lớp Người → {Sinh viên, Giảng viên, Nhân viên}, chồng lấn, toàn phần | Bước 8A: một bảng cho lớp cha, một bảng cho mỗi lớp con | `student`, `lecturer`, `staff`, mỗi bảng có khóa chính `person_id` đồng thời là khóa ngoại tới `person`. Chọn 8A vì mỗi lớp con có thuộc tính riêng và liên kết riêng (giảng viên chủ nhiệm dự án, nhân viên phụ trách phòng), và vì chồng lấn nên một người có thể có dòng ở nhiều bảng con |
| Thực thể Chứng chỉ | Bước 1 | `certificate`. "Còn hạn" là thuộc tính dẫn xuất, không lưu |
| SỞ HỮU (Người 1 – N Chứng chỉ), Chứng chỉ tham gia toàn phần | Bước 4: liên kết 1:N | Khóa ngoại `person_id` đặt ở bên N (`certificate`), NOT NULL vì tham gia toàn phần |
| CHO PHÉP TIẾP CẬN (Chứng chỉ N – 1 Loại nguy hiểm), toàn phần | Bước 4 | Khóa ngoại `hazard_type_id` ở `certificate`, NOT NULL |
| Thực thể yếu Nhật ký ra vào, liên kết xác định CÓ LƯỢT VÀO | Bước 2: thực thể yếu | `access_log`, khóa chính = khóa của chủ (`person_id`) + khóa riêng phần (`entered_at`) |
| TẠI (Nhật ký N – 1 Phòng lab), toàn phần | Bước 4 | Khóa ngoại `lab_id` ở `access_log`, NOT NULL |

**Ràng buộc của EER mà bảng không tự giữ được:**
- Phân lớp toàn phần: mọi người phải có ít nhất một dòng ở `student`, `lecturer` hoặc `staff`. Kiểm tra ở ứng dụng khi thêm người (thêm người và vai trò trong cùng một giao dịch).
- BR-A02 (không có hai lượt chưa ra cùng lúc): chỉ mục duy nhất có điều kiện `UNIQUE (person_id) WHERE exited_at IS NULL`.
- BR-A04 (vào phòng cần chứng chỉ cho mọi loại nguy hiểm của phòng): kiểm tra ở ứng dụng trước khi ghi lượt vào.

## 3. Phụ thuộc hàm và chuẩn hóa

| Bảng | Phụ thuộc hàm (không tầm thường) | Dạng chuẩn |
|---|---|---|
| `person` | person_id → cccd, full_name, birth_date, email; cccd → person_id, full_name, birth_date, email | BCNF |
| `person_phone` | Không có (mọi thuộc tính đều thuộc khóa) | BCNF |
| `student` | person_id → student_code, class_name, major; student_code → person_id, class_name, major | BCNF |
| `lecturer` | person_id → lecturer_code, academic_degree; lecturer_code → person_id, academic_degree | BCNF |
| `staff` | person_id → staff_code, position; staff_code → person_id, position | BCNF |
| `certificate` | certificate_no → person_id, hazard_type_id, issued_on, expires_on | BCNF |
| `access_log` | person_id, entered_at → lab_id, exited_at, exit_mode | BCNF |

**Chứng minh:**
- **1NF:** mọi thuộc tính đều nguyên tố. Thuộc tính đa trị "số điện thoại" đã tách sang `person_phone`; không có thuộc tính phức hợp.
- **2NF:** chỉ `person_phone` và `access_log` có khóa nhiều cột. `person_phone` không có thuộc tính ngoài khóa. Ở `access_log`, lab_id, exited_at, exit_mode phụ thuộc vào cả cặp (person_id, entered_at): cùng một người có nhiều lượt vào ở nhiều phòng, nên person_id một mình không xác định được phòng; và entered_at một mình cũng không, vì nhiều người có thể vào cùng lúc.
- **3NF và BCNF:** trong mọi phụ thuộc hàm ở bảng trên, vế trái là siêu khóa (khóa chính hoặc khóa ứng viên cccd, student_code, lecturer_code, staff_code). Không có phụ thuộc bắc cầu qua thuộc tính ngoài khóa.

**Những chỗ cố ý không lưu để tránh dư thừa:**
- `access_log` không lưu tên người hay trạng thái chứng chỉ: tên lấy qua `person`, trạng thái tính từ `certificate` và `entered_at`. Lưu thêm sẽ tạo phụ thuộc bắc cầu person_id → full_name.
- `certificate` không lưu "còn hạn", vì nó phụ thuộc vào ngày hôm nay, không phụ thuộc vào khóa.
- exit_mode và exited_at không có phụ thuộc hàm với nhau: quy tắc BR-A06 (cùng trống hoặc cùng có giá trị) là ràng buộc CHECK, không phải phụ thuộc hàm.
