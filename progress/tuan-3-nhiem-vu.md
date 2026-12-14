# Tuần 3 (13/12 – 19/12): Nhiệm vụ

Giai đoạn: **Thiết kế logic và chuẩn hóa** – chuyển sơ đồ EER (`02-design/eer-v2.png`) thành các bảng, rồi chứng minh các bảng đạt 3NF/BCNF.
Phiên bản báo cáo: **v2.2** (mục 2.2, 2.3, 3). Hạn chót 23h59 Thứ Bảy 19/12.

## Ai cũng làm

**Ánh xạ và chuẩn hóa các bảng của mảng mình**, theo quy tắc ánh xạ của Elmasri (chương 9). Mỗi người một file:
- Hiếu: `02-design/anh-xa-mang-a.md`
- Điệp: `02-design/anh-xa-mang-b.md`
- Bươc: `02-design/anh-xa-mang-c.md`

Mỗi file có 3 phần:
1. **Lược đồ quan hệ:** mỗi bảng một dòng, khóa chính gạch chân, khóa ngoại ghi rõ trỏ tới bảng nào. Ví dụ (đề tài thư viện, không phải đề của nhóm): `loan(loan_id, reader_id → reader, book_id → book, borrowed_on, due_on)`.
2. **Quy tắc ánh xạ đã dùng** cho từng phần của EER: thực thể thường, thực thể yếu, liên kết 1:N, liên kết M:N, thuộc tính đa trị, phân lớp.
3. **Phụ thuộc hàm và chứng minh** mỗi bảng đạt 3NF hoặc BCNF.

> Đẩy file ánh xạ lên **trước tối Thứ Tư 16/12**, vì Điệp cần đủ 3 file để làm từ điển dữ liệu và Phụ lục Ánh xạ.

## Việc chung

| Người | Việc | Để ở đâu |
|---|---|---|
| Điệp | Từ điển dữ liệu chung: mỗi bảng một bảng mô tả với các cột Tên thuộc tính, Kiểu dữ liệu, Loại khóa, Cho phép NULL?, Giá trị mặc định, Quy tắc nghiệp vụ / Ràng buộc (ISO/IEC 11179) | `02-design/tu-dien-du-lieu.md` |
| Điệp | Phụ lục Ánh xạ: sơ đồ các bảng theo ký hiệu Crow's Foot (công cụ tự chọn, ví dụ dbdiagram.io, draw.io) | `02-design/phu-luc-anh-xa.*` và ảnh `.png` |
| Bươc | Cài PostgreSQL trên máy mình, viết hướng dẫn cài ngắn cho cả nhóm (dùng từ tuần 4) | `03-sql/HUONG-DAN-CAI-DAT.md` |
| Hiếu | Ghép mục 2.2, 2.3, 3 vào báo cáo (v2.2), viết `progress/tuan-3.md` | `report/`, `progress/` |

## Tên bảng và khóa chính dùng chung

Khóa ngoại trỏ sang bảng của mảng khác, nên cả nhóm dùng chung tên dưới đây: tiếng Anh, `snake_case`, theo quy ước của repo. Bảng nào có trong cách ánh xạ của bạn thì dùng đúng tên và khóa chính ở đây. Ai thấy cần đổi thì báo nhóm trước khi đổi.

| Mảng | Thực thể / liên kết | Bảng | Khóa chính |
|---|---|---|---|
| A | Người | `person` | `person_id` (khóa thay thế; số CCCD giữ duy nhất) |
| A | Số điện thoại (đa trị) | `person_phone` | `person_id`, `phone` |
| A | Sinh viên, Giảng viên, Nhân viên | `student`, `lecturer`, `staff` | `person_id` |
| A | Chứng chỉ | `certificate` | `certificate_no` |
| A | Nhật ký ra vào (thực thể yếu) | `access_log` | `person_id`, `entered_at` |
| B | Nhà tài trợ | `sponsor` | `sponsor_id` |
| B | Dự án nghiên cứu | `project` | `project_id` |
| B | Khoản tài trợ | `funding_grant` (`grant` là từ khóa SQL) | `grant_id` |
| B | Thiết bị | `equipment` | `equipment_id` |
| C | Phòng lab | `lab` | `lab_id` |
| C | Loại nguy hiểm | `hazard_type` | `hazard_type_id` |
| C | Phòng có nguy cơ (M:N) | `lab_hazard` | `lab_id`, `hazard_type_id` |
| C | Hóa chất | `chemical` | `chemical_id` |
| C | Hóa chất nguy hiểm | `hazardous_chemical` | `chemical_id` |
| C | Hóa chất có nguy cơ (M:N) | `chemical_hazard` | `chemical_id`, `hazard_type_id` |
| C | Lô hóa chất | `chemical_lot` | `lot_id` |
| C | Phiếu xuất hóa chất | `chemical_issue` | `issue_no` |

Cách ánh xạ (ví dụ phân lớp thành một bảng hay nhiều bảng, khóa ngoại của liên kết 1:N đặt ở đâu) và các cột còn lại do người làm mảng tự quyết, miễn đúng quy tắc của Elmasri và giải thích được khi bảo vệ.
