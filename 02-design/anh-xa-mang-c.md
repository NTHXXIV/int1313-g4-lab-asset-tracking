# Ánh xạ và chuẩn hóa – Mảng C: phòng lab, hóa chất, tồn kho

Nguồn: sơ đồ EER `02-design/eer-v2.png` và `01-requirements/mang-c-phong-lab.md`. Kiểu dữ liệu và ràng buộc của từng cột ở `02-design/tu-dien-du-lieu.md`. Quy tắc ánh xạ theo Elmasri và Navathe, chương 9.

Ký hiệu: khóa chính **in đậm**, khóa ngoại ghi `→ bảng`.

## 1. Lược đồ quan hệ

- `lab`(**lab_id**, name, building, floor, capacity, manager_id → staff)
- `hazard_type`(**hazard_type_id**, name, severity_level, description)
- `lab_hazard`(**lab_id** → lab, **hazard_type_id** → hazard_type)
- `chemical`(**chemical_id**, name, formula, cas_no, physical_state, unit)
- `hazardous_chemical`(**chemical_id** → chemical, un_number, storage_condition, max_issue_qty)
- `chemical_hazard`(**chemical_id** → hazardous_chemical, **hazard_type_id** → hazard_type)
- `chemical_lot`(**lot_id**, chemical_id → chemical, lab_id → lab, received_on, expires_on, quantity_in)
- `chemical_issue`(**issue_no**, lot_id → chemical_lot, person_id → person, project_id → project, issued_at, quantity, purpose)

Khóa ứng viên khác: `chemical.cas_no` (khi có).

## 2. Quy tắc ánh xạ đã dùng

| Phần của EER | Bước (Elmasri) | Kết quả |
|---|---|---|
| Thực thể Phòng lab, Loại nguy hiểm, Hóa chất, Lô hóa chất, Phiếu xuất | Bước 1: thực thể thường | `lab`, `hazard_type`, `chemical`, `chemical_lot`, `chemical_issue`. "Số lượng còn lại" của lô là thuộc tính dẫn xuất, không lưu |
| Phân lớp Hóa chất → {Hóa chất nguy hiểm}, một phần | Bước 8A: một bảng cho lớp cha, một bảng cho lớp con | `hazardous_chemical`, khóa chính `chemical_id` đồng thời là khóa ngoại tới `chemical`. Chọn 8A vì phân lớp một phần (8C, 8D sẽ để nhiều cột NULL cho phần lớn hóa chất không nguy hiểm), và lớp con có liên kết riêng với Loại nguy hiểm |
| PHÒNG CÓ NGUY CƠ (Phòng lab M:N Loại nguy hiểm) | Bước 5: liên kết M:N | Bảng nối `lab_hazard`, khóa = hai khóa ngoại |
| HÓA CHẤT CÓ NGUY CƠ (Hóa chất nguy hiểm M:N Loại nguy hiểm), hóa chất nguy hiểm toàn phần | Bước 5 | Bảng nối `chemical_hazard`, khóa ngoại trỏ tới `hazardous_chemical` (lớp con), không tới `chemical` |
| PHỤ TRÁCH (Nhân viên 1 – N Phòng lab), Phòng toàn phần | Bước 4: liên kết 1:N | Khóa ngoại `manager_id` ở `lab`, trỏ tới `staff` (lớp con), NOT NULL |
| CỦA (Lô N – 1 Hóa chất), CẤT TẠI (Lô N – 1 Phòng lab), Lô toàn phần | Bước 4 | Khóa ngoại `chemical_id`, `lab_id` ở `chemical_lot`, NOT NULL |
| XUẤT TỪ (Phiếu N – 1 Lô), LẤY (Người 1 – N Phiếu), Phiếu toàn phần | Bước 4 | Khóa ngoại `lot_id`, `person_id` ở `chemical_issue`, NOT NULL |
| DÙNG CHO (Phiếu N – 1 Dự án), không bên nào toàn phần | Bước 4 | Khóa ngoại `project_id` ở `chemical_issue`, cho phép NULL (xuất cho thực hành môn học) |

**Ràng buộc mà bảng không tự giữ được:**
- Hóa chất nguy hiểm phải có ít nhất một loại nguy hiểm (tham gia toàn phần ở liên kết M:N): kiểm tra ở ứng dụng khi thêm hóa chất nguy hiểm.
- BR-C03 đến BR-C06 (không xuất quá lượng còn lại, không xuất từ lô hết hạn, chứng chỉ của người nhận, lượng xuất tối đa): một trigger `BEFORE INSERT` trên `chemical_issue`.
- BR-C07 (hóa chất nguy hiểm chỉ cất ở phòng có khai báo loại nguy hiểm tương ứng): kiểm tra ở ứng dụng.

## 3. Phụ thuộc hàm và chuẩn hóa

| Bảng | Phụ thuộc hàm (không tầm thường) | Dạng chuẩn |
|---|---|---|
| `lab` | lab_id → name, building, floor, capacity, manager_id | BCNF |
| `hazard_type` | hazard_type_id → name, severity_level, description | BCNF |
| `lab_hazard` | Không có (mọi thuộc tính đều thuộc khóa) | BCNF |
| `chemical` | chemical_id → name, formula, cas_no, physical_state, unit; cas_no → chemical_id (khi có) | BCNF |
| `hazardous_chemical` | chemical_id → un_number, storage_condition, max_issue_qty | BCNF |
| `chemical_hazard` | Không có | BCNF |
| `chemical_lot` | lot_id → chemical_id, lab_id, received_on, expires_on, quantity_in | BCNF |
| `chemical_issue` | issue_no → lot_id, person_id, project_id, issued_at, quantity, purpose | BCNF |

**Chứng minh:**
- **1NF:** mọi thuộc tính đều nguyên tố; không có thuộc tính đa trị (đã bỏ "các tên gọi khác" khi rút gọn phạm vi).
- **2NF:** các bảng có khóa nhiều cột (`lab_hazard`, `chemical_hazard`) không có thuộc tính ngoài khóa. Các bảng còn lại có khóa một cột.
- **3NF và BCNF:** vế trái của mọi phụ thuộc hàm là siêu khóa. Không có phụ thuộc bắc cầu.

**Những chỗ cố ý không lưu để tránh dư thừa:**
- `chemical_lot` không lưu đơn vị tính: đơn vị thuộc hóa chất (chemical_id → unit). Lưu ở lô sẽ tạo phụ thuộc bắc cầu lot_id → chemical_id → unit.
- `chemical_issue` không lưu `chemical_id` hay `lab_id`: hai giá trị này lấy qua lô (lot_id → chemical_id, lab_id). Lưu thêm sẽ vi phạm 3NF và có thể lệch với lô.
- Không có bảng tồn kho và không lưu "số lượng còn lại": tồn kho = số lượng nhập của lô trừ tổng số lượng các phiếu xuất của lô. Nếu tuần 4 cần lưu để truy vấn nhanh, trigger phải cập nhật nó, và phải ghi rõ đây là phi chuẩn hóa có chủ ý.
