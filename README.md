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

## Reminders (GitHub Actions + Zalo)

`.github/workflows/reminders.yml` runs `.github/scripts/remind.py` every Thursday and Saturday at 20:07 Vietnam time. It opens a GitHub issue (Thursday status check, Saturday weekly deadline) and posts it to the team's Zalo group. Run it by hand from the Actions tab ("Run workflow"). Test locally with `python3 .github/scripts/remind.py checkin --dry-run --date 2026-12-03`.

Zalo setup (once, by TV1):

1. In Zalo, open the **Zalo Bot Manager** OA → *Create bot* (the name must start with `Bot`). The bot token arrives as a Zalo message.
2. Add the bot to the group: open the **Zalo Bot Creator** mini app → the bot → share its link into the group. The group owner taps the link and confirms "Add bot to group".
3. In the group, mention the bot once (`@BotName hi`). Then read the group's `chat.id` from `https://bot-api.zaloplatforms.com/bot<TOKEN>/getUpdates`.
4. Save both values as repository secrets: `gh secret set ZALO_BOT_TOKEN` and `gh secret set ZALO_CHAT_ID`.

Zalo sending is **off** until the repo variable `ZALO_ENABLED` is `true` (Settings → Secrets and variables → Actions → Variables). While off, the run log shows a preview of the message. Without these secrets, the workflow still opens the issues and skips Zalo. The schedule in `remind.py` mirrors `progress/ke-hoach-nhom.md`: update both together.
