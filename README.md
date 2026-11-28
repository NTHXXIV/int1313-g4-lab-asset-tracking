# INT1313 – Đồ án nhóm G4

**Đề tài #4: Hệ thống theo dõi tài sản nghiên cứu & phòng thí nghiệm đại học**
Môn Cơ sở Dữ liệu (INT1313, TX), Học viện Công nghệ Bưu chính Viễn thông – Cơ sở TP.HCM, Học kỳ 1, 2026-2027.

Thành viên: Nguyễn Trung Hiếu, Nguyễn Anh Điệp, Y Bươc ÊBan.

## Đọc trước

1. `01-requirements/quy-dinh-do-an.md` – quy định, chấm điểm, tiêu chuẩn, định dạng báo cáo.
2. `progress/ke-hoach-nhom.md` – kế hoạch 4 tuần, chia việc, quy tắc nhóm, cách dùng AI.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `00-course-docs/` | Tài liệu gốc của giảng viên. **Không sửa.** |
| `01-requirements/` | Quy định đồ án, yêu cầu hệ thống, quy tắc nghiệp vụ |
| `02-design/` | Sơ đồ EER, ánh xạ lược đồ, chuẩn hóa, từ điển dữ liệu |
| `03-sql/` | Script PostgreSQL: DDL, dữ liệu mẫu, truy vấn, trigger, view, phân quyền, kiểm thử |
| `04-app/` | Giao diện và backend |
| `report/` | Báo cáo theo phiên bản: `INT1313_TX_G4_BaoCao_v1.docx`, `..._v2.1.docx`, … |
| `progress/` | Kế hoạch nhóm và báo cáo tiến độ hằng tuần (`tuan-N.md`) |

## Quy ước

- Mã nguồn, tên bảng/cột, chú thích code: tiếng Anh. Báo cáo và ghi chú: tiếng Việt.
- SQL: tên `snake_case`, từ khóa viết HOA.
- Không commit mật khẩu CSDL. Dùng file `.env` (đã bị `.gitignore` bỏ qua).
