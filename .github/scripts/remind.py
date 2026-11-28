#!/usr/bin/env python3
"""Saturday deadline reminder: open a GitHub issue and post it to the Zalo group.

  python3 .github/scripts/remind.py --dry-run --date 2026-12-05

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
PLAN_DAY = WEEK1_START - timedelta(days=1)  # week 0: the day the plan was agreed

MEMBERS = [
    ("Hiếu", "con người, chứng chỉ an toàn, ra vào lab"),
    ("Điệp", "tài trợ, dự án, thiết bị"),
    ("Bươc", "phòng lab, hóa chất, tồn kho"),
]

# week -> (phase, shared tasks due this week)
WEEKS = {
    1: ("Xác định cần lưu gì, ràng buộc gì, vẽ sơ đồ EER", [
        "Điệp: sơ đồ EER chung",
        "Hiếu: ghép và nộp v1 + v2.1",
    ]),
    2: ("Chuyển sơ đồ thành bảng, chuẩn hóa", [
        "Điệp: từ điển dữ liệu, Phụ lục Ánh xạ",
        "Hiếu: ghép và nộp v2.2",
    ]),
    3: ("Viết SQL: dữ liệu mẫu, truy vấn, trigger, view", [
        "Bươc: dữ liệu mẫu, chạy thử toàn bộ SQL",
        "Hiếu: ghép và nộp v3",
    ]),
    4: ("Làm giao diện, tập bảo vệ, nộp bản cuối", [
        "Bươc: chạy thử toàn bộ lần cuối",
        "Hiếu: ghép và nộp bản cuối",
        "Cả nhóm: đánh giá chéo",
    ]),
}


def week_of(day):
    week = (day - WEEK1_START).days // 7 + 1
    return week if week in WEEKS else None


def build_plan_day(stamp):
    title = f"[Tuần 0] Chốt phân công {stamp}"
    body = (
        "Tuần 1 bắt đầu Chủ nhật 29/11.\n\n"
        "- [ ] Góp ý và chốt phân công (`progress/ke-hoach-nhom.md`)\n"
        "- [ ] Điệp, Bươc gửi tên tài khoản GitHub\n"
        "- [ ] Gửi câu hỏi cho giảng viên (`01-requirements/quy-dinh-do-an.md` mục 7)\n"
        "- [ ] Đọc qua chương 3–4 sách Elmasri (ER/EER)"
    )
    zalo = "📋 [CSDL N4] Tuần 1 bắt đầu từ mai (CN 29/11). Hôm nay chốt phân công và gửi tên GitHub."
    return title, body, zalo


def build_deadline(week, stamp):
    phase, shared = WEEKS[week]
    title = f"[Tuần {week}] Hạn nộp Thứ Bảy {stamp}"
    own = "\n".join(f"- [ ] {name}: phần mảng {area} đã đẩy lên" for name, area in MEMBERS)
    tasks = "\n".join(f"- [ ] {t}" for t in shared)
    body = (
        f"**Giai đoạn:** {phase}\n\n"
        "Hạn chót **23h59 hôm nay**. Chủ nhật để bù, ai trễ thì người rảnh làm giúp.\n\n"
        f"**Phần riêng**\n{own}\n\n"
        f"**Việc chung**\n{tasks}\n"
        f"- [ ] Hiếu: báo cáo tiến độ `progress/tuan-{week}.md` (ai làm phần nào, ai làm giúp)\n\n"
        "Phần của ai thì người đó phải giải thích được, vì lúc bảo vệ sẽ bị hỏi riêng từng người.\n"
        "Đánh giá chéo (15%) xét phần đóng góp của từng người vào điểm nhóm, nên báo cáo tiến độ cần ghi rõ ai làm gì."
    )
    zalo = (
        f"📝 [CSDL N4] Tuần {week}: {phase}\n"
        "Hạn chót 23h59 hôm nay. Làm xong phần nào đẩy lên phần đó, CN để bù."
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
    if os.environ.get("ZALO_ENABLED", "").strip().lower() != "true":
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
    parser.add_argument("--date", help="YYYY-MM-DD, default: today in Vietnam")
    parser.add_argument("--dry-run", action="store_true", help="print instead of sending")
    args = parser.parse_args()

    day = date.fromisoformat(args.date) if args.date else datetime.now(VN_TZ).date()
    stamp = day.strftime("%d/%m")
    week = week_of(day)
    if day == PLAN_DAY:
        title, body, zalo = build_plan_day(stamp)
    elif week:
        title, body, zalo = build_deadline(week, stamp)
    else:
        print(f"{day}: outside the project schedule, nothing to send")
        return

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
