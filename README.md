# INT1313 – Đồ án nhóm G4

**Đề tài #4: Hệ thống theo dõi tài sản nghiên cứu & phòng thí nghiệm đại học**
Môn Cơ sở Dữ liệu (INT1313, TX), Học viện Công nghệ Bưu chính Viễn thông – Cơ sở TP.HCM, Học kỳ 1, 2026-2027.

Thành viên: Nguyễn Trung Hiếu, Nguyễn Anh Điệp, Y Bươc ÊBan.

## Đọc trước

1. `01-requirements/quy-dinh-do-an.md` – quy định, chấm điểm, tiêu chuẩn, định dạng báo cáo.
2. `progress/ke-hoach-nhom.md` – phân công, kế hoạch 5 tuần, quy tắc nhóm.
3. `progress/tuan-N-nhiem-vu.md` – nhiệm vụ của tuần.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `00-course-docs/` | Tài liệu gốc của giảng viên. **Không sửa.** |
| `01-requirements/` | Quy định đồ án, yêu cầu hệ thống, quy tắc nghiệp vụ |
| `02-design/` | Sơ đồ EER, ánh xạ lược đồ, chuẩn hóa, từ điển dữ liệu |
| `03-sql/` | Script PostgreSQL: DDL, dữ liệu mẫu, truy vấn, trigger, view, phân quyền, kiểm thử |
| `04-app/` | Giao diện và backend |
| `report/` | Báo cáo Word theo phiên bản (v1, v2.1, …) |
| `progress/` | Kế hoạch nhóm và báo cáo tiến độ hằng tuần (`tuan-N.md`) |

## Quy ước

- Mã nguồn, tên bảng/cột, chú thích code: tiếng Anh. Báo cáo và ghi chú: tiếng Việt.
- SQL: tên `snake_case`, từ khóa viết HOA.
- Không commit mật khẩu CSDL. Dùng file `.env` (đã bị `.gitignore` bỏ qua).

## Reminders (GitHub Actions + Zalo)

`.github/workflows/reminders.yml` runs `.github/scripts/remind.py`: Sunday 08:07 Vietnam time it posts one message per member with their tasks for the week; Wednesday 20:07 it names members whose mid-week files (`MIDWEEK` in `remind.py`) are not on `main` yet; Friday 20:07 it opens a GitHub issue with the week's checklist and posts the reminder for the Saturday 23:59 deadline (a day early, because GitHub often starts scheduled runs hours late). `.github/workflows/notify-push.yml` posts a short message when someone pushes files under `01-requirements/`, `02-design/`, `03-sql/` or `04-app/`. Secrets: `ZALO_BOT_TOKEN`, `ZALO_CHAT_ID`. Repo variable `ZALO_ENABLED=true` turns Zalo on. The schedule in `remind.py` mirrors `progress/ke-hoach-nhom.md`: update both together.
