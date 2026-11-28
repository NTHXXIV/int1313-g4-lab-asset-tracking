#!/usr/bin/env python3
"""Weekly team reminders: open a GitHub issue and post it to the Zalo group.

  python3 .github/scripts/remind.py checkin --dry-run --date 2026-12-03
  python3 .github/scripts/remind.py deadline --dry-run --date 2026-12-05

Env (set by the workflow):
  GITHUB_TOKEN, GITHUB_REPOSITORY   create the issue
  ZALO_BOT_TOKEN, ZALO_CHAT_ID      optional; skip Zalo when missing
  ZALO_ENABLED                      must be "true" to send; otherwise only print a preview

Messages are in Vietnamese because the team works in Vietnamese.
The schedule mirrors progress/ke-hoach-nhom.md; update both together.
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

VN_TZ = timezone(timedelta(hours=7))
WEEK1_START = date(2026, 11, 29)  # Sunday; weeks run Sunday to Saturday

MEMBERS = [
    ("TV1", "Nguyễn Trung Hiếu", "Khu A – Con người, chứng chỉ, ra vào phòng"),
    ("TV2", "Nguyễn Anh Điệp", "Khu B – Tài trợ & dự án nghiên cứu"),
    ("TV3", "Y Bươc ÊBan", "Khu C – Phòng thí nghiệm, thiết bị, hóa chất"),
]

# week -> (phase, lead code, report version due on Saturday)
WEEKS = {
    0: ("Chuẩn bị: chốt kế hoạch, hỏi giảng viên", "TV1", None),
    1: ("Thiết kế khái niệm", "TV1", "v1 + v2.1"),
    2: ("Thiết kế logic & chuẩn hóa", "TV2", "v2.2"),
    3: ("Cài đặt & truy vấn", "TV3", "v3"),
    4: ("Tích hợp ứng dụng & bảo vệ", "TV1", "bản cuối"),
}


def week_of(day):
    if day < WEEK1_START:
        return 0 if day == WEEK1_START - timedelta(days=1) else None
    week = (day - WEEK1_START).days // 7 + 1
    return week if week in WEEKS else None


def name_of(code):
    return next(name for c, name, _ in MEMBERS if c == code)


def build(kind, week, day):
    phase, lead_code, version = WEEKS[week]
    lead = f"{name_of(lead_code)} ({lead_code})"
    stamp = day.strftime("%d/%m")

    if kind == "checkin":
        title = f"[Tuần {week}] Kiểm tra tiến độ Thứ Năm {stamp}"
        rows = "\n".join(f"- [ ] {c} {n} ({area}): xong / đang làm __% / bị kẹt" for c, n, area in MEMBERS)
        body = (
            f"**Giai đoạn:** {phase}\n**Trưởng tuần:** {lead}\n\n"
            f"Trước **21:00 hôm nay**, mỗi người comment trạng thái việc của mình:\n\n{rows}\n\n"
            "Việc dưới khoảng 70%, hoặc người phụ trách không trả lời, "
            "sẽ được trưởng tuần giao cho người ít việc nhất (quy tắc nhận thay, `progress/ke-hoach-nhom.md` mục 5)."
        )
        zalo = (
            f"⏰ [G4] Tuần {week} – {phase}\n"
            f"Kiểm tra tiến độ lúc 21:00 hôm nay. Trưởng tuần: {lead}.\n"
            "Mỗi người comment vào issue: xong / đang làm (%) / bị kẹt."
        )
    elif week == 0:
        title = f"[Tuần 0] Chốt kế hoạch nhóm Thứ Bảy {stamp}"
        body = (
            f"**Trưởng tuần:** {lead}\n\nTrước khi tuần 1 bắt đầu (Chủ nhật 29/11):\n\n"
            "- [ ] Cả 3 người đọc `01-requirements/quy-dinh-do-an.md` và `progress/ke-hoach-nhom.md`\n"
            "- [ ] Đồng ý cách chia khu và lịch trưởng tuần (hoặc đề xuất sửa)\n"
            "- [ ] Gửi tên tài khoản GitHub cho TV1\n"
            "- [ ] Chọn backend (Python/Flask, Node.js hoặc Java)\n"
            "- [ ] Gửi câu hỏi cho giảng viên (`quy-dinh-do-an.md` mục 7)"
        )
        zalo = (
            "📋 [G4] Tuần 1 bắt đầu ngày mai, Chủ nhật 29/11.\n"
            "Hôm nay mọi người đọc quy định + kế hoạch nhóm trong repo, "
            "góp ý cách chia việc, gửi tên GitHub và chọn backend."
        )
    else:
        title = f"[Tuần {week}] Báo cáo tiến độ Thứ Bảy {stamp}"
        due = f"nộp báo cáo **{version}**"
        body = (
            f"**Giai đoạn:** {phase}\n**Trưởng tuần:** {lead}\n\n"
            f"Hạn **23:59 hôm nay**:\n\n"
            f"- [ ] Trưởng tuần {due}\n"
            f"- [ ] Trưởng tuần viết `progress/tuan-{week}.md`: đã xong, chưa xong, việc nhận thay, phần nào dùng AI, kế hoạch tuần sau\n"
            "- [ ] Buổi kiểm tra hiểu bài: mỗi người giải thích một phần **của người khác** trong 3–5 phút"
        )
        zalo = (
            f"📝 [G4] Tuần {week} – {phase}\n"
            f"Hạn 23:59 hôm nay. Trưởng tuần {lead}: {due.replace('**', '')}, viết progress/tuan-{week}.md.\n"
            "Nhớ buổi kiểm tra hiểu bài: mỗi người giải thích phần của bạn khác."
        )
    return title, body, zalo


def post_json(url, payload, headers=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def create_issue(title, body):
    """Return (url, created). Reuses an issue with the same title, so a rerun sends no duplicate."""
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    api = f"https://api.github.com/repos/{repo}/issues"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    req = urllib.request.Request(f"{api}?state=all&per_page=100", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        for issue in json.load(resp):
            if issue["title"] == title:
                return issue["html_url"], False

    issue = post_json(api, {"title": title, "body": body}, headers)
    return issue["html_url"], True


def send_zalo(text):
    if os.environ.get("ZALO_ENABLED") != "true":
        print("Zalo: disabled (repo variable ZALO_ENABLED is not 'true'). Preview:\n" + text)
        return
    token, chat_id = os.environ.get("ZALO_BOT_TOKEN"), os.environ.get("ZALO_CHAT_ID")
    if not token or not chat_id:
        print("Zalo: ZALO_BOT_TOKEN or ZALO_CHAT_ID not set, skipped")
        return
    # The token is part of the URL path: never print the URL.
    resp = post_json(
        f"https://bot-api.zaloplatforms.com/bot{token}/sendMessage",
        {"chat_id": chat_id, "text": text[:2000]},
    )
    if not resp.get("ok"):
        sys.exit(f"Zalo: sendMessage failed: error_code={resp.get('error_code')} {resp.get('description')}")
    print("Zalo: sent")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=["checkin", "deadline"])
    parser.add_argument("--date", help="YYYY-MM-DD, default: today in Vietnam")
    parser.add_argument("--dry-run", action="store_true", help="print instead of sending")
    args = parser.parse_args()

    day = date.fromisoformat(args.date) if args.date else datetime.now(VN_TZ).date()
    week = week_of(day)
    if week is None:
        print(f"{day}: outside the project schedule, nothing to send")
        return

    title, body, zalo = build(args.kind, week, day)
    if args.dry_run:
        print(f"ISSUE: {title}\n{body}\n\nZALO:\n{zalo}\n<issue link>")
        return

    url, created = create_issue(title, body)
    if not created:
        print(f"Issue already exists, nothing sent: {url}")
        return
    print(f"Issue: {url}")
    send_zalo(f"{zalo}\n{url}")


if __name__ == "__main__":
    main()
