# Ánh xạ và chuẩn hóa – Mảng B: tài trợ, dự án, thiết bị

Nguồn: sơ đồ EER `02-design/eer-v2.png` và `01-requirements/mang-b-tai-tro.md`. Kiểu dữ liệu và ràng buộc của từng cột ở `02-design/tu-dien-du-lieu.md`. Quy tắc ánh xạ theo Elmasri và Navathe, chương 9.

Ký hiệu: khóa chính **in đậm**, khóa ngoại ghi `→ bảng`.

## 1. Lược đồ quan hệ

- `sponsor`(**sponsor_id**, name, sponsor_kind, address, email, phone)
- `project`(**project_id**, title, start_date, end_date, planned_budget, lead_lecturer_id → lecturer)
- `funding_grant`(**grant_id**, project_id → project, sponsor_id → sponsor, amount, granted_on, description)
- `equipment`(**equipment_id**, name, equipment_type, serial_no, purchased_on, purchase_price, status, grant_id → funding_grant, lab_id → lab)

Khóa ứng viên khác: `equipment.serial_no` (khi có).

## 2. Quy tắc ánh xạ đã dùng

| Phần của EER | Bước (Elmasri) | Kết quả |
|---|---|---|
| Thực thể Nhà tài trợ, Dự án, Khoản tài trợ, Thiết bị | Bước 1: thực thể thường | `sponsor`, `project`, `funding_grant`, `equipment`. Bảng khoản tài trợ tên là `funding_grant` vì `grant` là từ khóa SQL |
| NHẬN (Dự án 1 – N Khoản tài trợ), Khoản tài trợ toàn phần | Bước 4: liên kết 1:N | Khóa ngoại `project_id` ở `funding_grant`, NOT NULL |
| CẤP (Nhà tài trợ 1 – N Khoản tài trợ), Khoản tài trợ toàn phần | Bước 4 | Khóa ngoại `sponsor_id` ở `funding_grant`, NOT NULL |
| MUA BẰNG (Thiết bị N – 1 Khoản tài trợ), không bên nào toàn phần | Bước 4 | Khóa ngoại `grant_id` ở `equipment`, cho phép NULL (thiết bị mua bằng ngân sách trường) |
| ĐẶT TẠI (Thiết bị N – 1 Phòng lab), Thiết bị toàn phần | Bước 4 | Khóa ngoại `lab_id` ở `equipment`, NOT NULL |
| CHỦ NHIỆM (Giảng viên 1 – N Dự án), Dự án toàn phần | Bước 4 | Khóa ngoại `lead_lecturer_id` ở `project`, trỏ tới `lecturer` (bảng lớp con), NOT NULL. Trỏ tới `lecturer` chứ không tới `person`, để chỉ giảng viên mới làm chủ nhiệm được |
| Liên kết suy diễn "tài trợ" (Nhà tài trợ M:N Dự án) | Không ánh xạ | Không vẽ trên EER và không thành bảng: lấy được bằng truy vấn qua `funding_grant`. Lưu thêm sẽ dư thừa |

**Ràng buộc mà bảng không tự giữ được:** BR-B04 (ngày tài trợ nằm trong thời gian dự án) so sánh hai bảng, nên kiểm tra ở ứng dụng.

## 3. Phụ thuộc hàm và chuẩn hóa

| Bảng | Phụ thuộc hàm (không tầm thường) | Dạng chuẩn |
|---|---|---|
| `sponsor` | sponsor_id → name, sponsor_kind, address, email, phone | BCNF |
| `project` | project_id → title, start_date, end_date, planned_budget, lead_lecturer_id | BCNF |
| `funding_grant` | grant_id → project_id, sponsor_id, amount, granted_on, description | BCNF |
| `equipment` | equipment_id → (mọi cột còn lại); serial_no → equipment_id (khi có) | BCNF |

**Chứng minh:**
- **1NF:** mọi thuộc tính đều nguyên tố. Nhà tài trợ có một số điện thoại và một email, nên không có thuộc tính đa trị.
- **2NF:** mọi bảng có khóa chính một cột, nên không thể có phụ thuộc vào một phần của khóa.
- **3NF và BCNF:** vế trái của mọi phụ thuộc hàm là siêu khóa. Không có phụ thuộc bắc cầu.

**Những chỗ cố ý không lưu để tránh dư thừa:**
- `funding_grant` không lưu tên dự án hay tên nhà tài trợ, chỉ lưu khóa ngoại. Nếu lưu sẽ có project_id → title, một phụ thuộc bắc cầu vi phạm 3NF.
- `equipment` không lưu dự án: dự án lấy qua `grant_id → funding_grant.project_id`. Lưu thêm `project_id` sẽ tạo phụ thuộc bắc cầu grant_id → project_id.
- Không có bảng cho liên kết suy diễn Nhà tài trợ – Dự án (xem mục 2).
