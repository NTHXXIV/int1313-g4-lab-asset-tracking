#!/usr/bin/env python3
"""Weekly reminders for the Zalo group.

  deadline (Friday):   open a GitHub issue with the week's checklist and post it to Zalo;
                       the deadline itself is Saturday 23:59, a day later, so a late run still lands before it
  start    (Sunday):   post one message per member with their tasks for the week
  check    (Wednesday): name members whose mid-week files are not on main yet

  python3 .github/scripts/remind.py deadline --dry-run --date 2026-12-11
  python3 .github/scripts/remind.py start --dry-run --date 2026-11-29
  python3 .github/scripts/remind.py check --dry-run --date 2026-12-02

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
WEDNESDAY, FRIDAY, SUNDAY = 2, 4, 6  # date.weekday()
KIND_DAYS = {"start": SUNDAY, "check": WEDNESDAY, "deadline": FRIDAY}

MEMBERS = [
    ("Hiếu", "con người, chứng chỉ an toàn, ra vào lab"),
    ("Điệp", "tài trợ, dự án, thiết bị"),
    ("Bươc", "phòng lab, hóa chất, tồn kho"),
]
AREA = dict(MEMBERS)  # full scope of each member's area, used in TASKS

# week -> (phase, shared tasks due this week)
# Week 1 only covered the area files; the plan moved everything else one week later (05/12).
WEEKS = {
    1: ("Viết file mảng: cần lưu gì, ràng buộc gì", []),
    2: ("Góp ý chéo, sửa file mảng, vẽ sơ đồ EER", [
        "Điệp: sơ đồ EER chung",
        "Hiếu: ghép báo cáo v1 + v2.1",
    ]),
    3: ("Chuyển sơ đồ thành bảng, chuẩn hóa", [
        "Điệp: từ điển dữ liệu, Phụ lục Ánh xạ",
        "Bươc: hướng dẫn cài PostgreSQL",
        "Hiếu: ghép báo cáo v2.2",
    ]),
    4: ("Viết SQL: dữ liệu mẫu, truy vấn, trigger, view", [
        "Bươc: dữ liệu mẫu, chạy thử toàn bộ SQL",
        "Hiếu: ghép báo cáo v3",
    ]),
    5: ("Làm giao diện, tập bảo vệ, hoàn thiện bản cuối", [
        "Bươc: chạy thử toàn bộ lần cuối",
        "Hiếu: ghép bản cuối",
        "Cả nhóm: đánh giá chéo",
    ]),
}


# week -> member -> tasks (who / what / where only; how is up to the member)
TASKS = {
    1: {
        "Hiếu": [f"Viết file mảng {AREA['Hiếu']}: 01-requirements/mang-a-con-nguoi.md"],
        "Điệp": [f"Viết file mảng {AREA['Điệp']}: 01-requirements/mang-b-tai-tro.md"],
        "Bươc": [f"Viết file mảng {AREA['Bươc']}: 01-requirements/mang-c-phong-lab.md"],
    },
    2: {
        "Hiếu": ["Đọc và góp ý file mảng của Điệp",
                 "Ghép báo cáo v1 + v2.1"],
        "Điệp": ["Đọc và góp ý file mảng của Bươc",
                 "Vẽ sơ đồ EER chung: 02-design/ (xong tối Thứ Sáu)"],
        "Bươc": [f"Viết file mảng {AREA['Bươc']}: 01-requirements/mang-c-phong-lab.md",
                 "Đọc và góp ý file mảng của Hiếu",
                 "Xem lại sơ đồ EER của Điệp (Thứ Bảy)"],
    },
    3: {
        "Hiếu": [f"Ánh xạ và chuẩn hóa các bảng mảng {AREA['Hiếu']}",
                 "Ghép báo cáo v2.2"],
        "Điệp": [f"Ánh xạ và chuẩn hóa các bảng mảng {AREA['Điệp']}",
                 "Từ điển dữ liệu chung, Phụ lục Ánh xạ"],
        "Bươc": [f"Ánh xạ và chuẩn hóa các bảng mảng {AREA['Bươc']}",
                 "Cài PostgreSQL, viết hướng dẫn cài: 03-sql/"],
    },
    4: {
        "Hiếu": [f"Lệnh tạo bảng mảng {AREA['Hiếu']}, ít nhất 4 truy vấn có dùng bảng mảng khác",
                 "View lịch sử ra vào, phân quyền GRANT/REVOKE, kiểm tra hiệu năng",
                 "Khung ứng dụng, ghép báo cáo v3"],
        "Điệp": [f"Lệnh tạo bảng mảng {AREA['Điệp']}, ít nhất 4 truy vấn có dùng bảng mảng khác",
                 "View ngân sách theo khoản tài trợ"],
        "Bươc": ["Dữ liệu mẫu chung (đầu tuần)",
                 f"Lệnh tạo bảng mảng {AREA['Bươc']}, ít nhất 4 truy vấn có dùng bảng mảng khác",
                 "Trigger chặn xuất hóa chất, chạy thử toàn bộ SQL, kiểm tra ràng buộc"],
    },
    5: {
        "Hiếu": [f"Màn hình cho mảng {AREA['Hiếu']}", "Ghép ứng dụng và bản cuối"],
        "Điệp": [f"Màn hình cho mảng {AREA['Điệp']}"],
        "Bươc": [f"Màn hình cho mảng {AREA['Bươc']}", "Chạy thử toàn bộ lần cuối"],
    },
}
EVERYONE = {
    2: "Cả nhóm: sửa file mảng của mình theo góp ý, trước tối Thứ Tư",
    5: "Cả nhóm: tập bảo vệ, đánh giá chéo",
}

# week -> one group message sent before the members' tasks on that week's Sunday
ANNOUNCE = {
    2: ("📢 [CSDL N4] Đổi kế hoạch: tuần 1 chỉ làm file mảng. "
        "Góp ý chéo, vẽ EER, báo cáo v1 + v2.1 dời sang tuần 2; cài PostgreSQL sang tuần 3. "
        "Các tuần sau lùi 1 tuần, bản cuối ở tuần 5 (27/12–02/01).\n"
        "Chi tiết: https://github.com/NTHXXIV/int1313-g4-lab-asset-tracking/blob/main/progress/ke-hoach-nhom.md"),
}

# week -> (reviewer, author): cross-reviews that get a checkbox in the deadline issue.
# Keep in sync with the "Đọc và góp ý" lines in TASKS.
REVIEWS = {2: [("Hiếu", "Điệp"), ("Điệp", "Bươc"), ("Bươc", "Hiếu")]}

# week -> (member -> file due on main by Wednesday evening, who waits for them).
# Copy the paths from progress/tuan-N-nhiem-vu.md when each week's sheet is written.
MIDWEEK = {
    2: ({"Hiếu": "01-requirements/mang-a-con-nguoi.md",
         "Điệp": "01-requirements/mang-b-tai-tro.md",
         "Bươc": "01-requirements/mang-c-phong-lab.md"},
        "Điệp cần đủ 3 file mới vẽ được sơ đồ EER chung."),
    3: ({"Hiếu": "02-design/anh-xa-mang-a.md",
         "Điệp": "02-design/anh-xa-mang-b.md",
         "Bươc": "02-design/anh-xa-mang-c.md"},
        "Điệp cần đủ 3 file để làm từ điển dữ liệu và Phụ lục Ánh xạ."),
}


def scheduled_day(day, weekday):
    """The date a run is meant for, or None when `day` doesn't fit `weekday`.

    GitHub can start a scheduled run hours late (the Saturday 20:07 run once started
    after midnight Vietnam time), so the day after `weekday` still counts as `weekday`.
    """
    if day.weekday() == weekday:
        return day
    if day.weekday() == (weekday + 1) % 7:
        return day - timedelta(days=1)
    return None


def week_of(day):
    week = (day - WEEK1_START).days // 7 + 1
    return week if week in WEEKS else None


def build_plan_day(stamp):
    title = f"[Tuần 0] Chốt phân công {stamp}"
    body = (
        "Tuần 1 bắt đầu Chủ nhật 29/11.\n\n"
        "- Phân công: `progress/ke-hoach-nhom.md`\n"
        "- Nhiệm vụ tuần 1: `progress/tuan-1-nhiem-vu.md`"
    )
    zalo = "📋 [CSDL N4] Tuần 1 bắt đầu từ mai (CN 29/11)."
    return title, body, zalo


def build_deadline(week, stamp):
    phase, shared = WEEKS[week]
    title = f"[Tuần {week}] Hạn chót Thứ Bảy {stamp}"
    own = [f"- [ ] {name}: phần mảng {area} đã đẩy lên" for name, area in MEMBERS]
    own += [f"- [ ] {who}: góp ý file mảng của {author}" for who, author in REVIEWS.get(week, [])]
    own = "\n".join(own)
    tasks = "\n".join(f"- [ ] {t}" for t in shared)
    body = (
        f"**Giai đoạn:** {phase}\n\n"
        f"Hạn chót **23h59 Thứ Bảy {stamp}**. Chủ nhật để bù, ai trễ thì người rảnh làm giúp.\n\n"
        f"**Phần riêng**\n{own}\n\n"
        f"**Việc chung**\n{tasks}\n"
        f"- [ ] Hiếu: báo cáo tiến độ `progress/tuan-{week}.md` (ai làm phần nào, ai làm giúp)\n\n"
        "Phần của ai thì người đó phải giải thích được, vì lúc bảo vệ sẽ bị hỏi riêng từng người.\n"
        "Đánh giá chéo (15%) xét phần đóng góp của từng người vào điểm nhóm, nên báo cáo tiến độ cần ghi rõ ai làm gì."
    )
    zalo = (
        f"📝 [CSDL N4] Tuần {week}: {phase}\n"
        f"Hạn chót 23h59 Thứ Bảy {stamp}. Làm xong phần nào đẩy lên phần đó, CN để bù."
    )
    return title, body, zalo


def build_midweek(week, day):
    """Zalo text naming members whose mid-week file is missing, or None when all are in."""
    files, why = MIDWEEK[week]
    missing = [f"• {name}: {path}" for name, path in files.items() if not os.path.exists(path)]
    if not missing:
        return None
    deadline = (day + timedelta(days=3)).strftime("%d/%m")
    return (
        f"⏰ [CSDL N4] Giữa tuần {week}: còn thiếu\n" + "\n".join(missing) + "\n"
        f"Nên đẩy lên trong tối nay. {why} Hạn chót 23h59 T7 {deadline}."
    )


def build_week_start(week, day):
    """One Zalo message per member, so each person sees only their own tasks."""
    phase, _ = WEEKS[week]
    end = (day + timedelta(days=6)).strftime("%d/%m")
    repo = os.environ.get("GITHUB_REPOSITORY", "NTHXXIV/int1313-g4-lab-asset-tracking")
    sheet = f"progress/tuan-{week}-nhiem-vu.md"
    detail = sheet if os.path.exists(sheet) else "progress/ke-hoach-nhom.md"
    messages = []
    for name, _area in MEMBERS:
        lines = "\n".join(f"• {t}" for t in TASKS[week][name])
        extra = f"\n• {EVERYONE[week]}" if week in EVERYONE else ""
        messages.append(
            f"📋 [CSDL N4] Tuần {week} – {name}\n"
            f"Giai đoạn: {phase}\n{lines}{extra}\n"
            f"Hạn chót 23h59 T7 {end}. Chi tiết: https://github.com/{repo}/blob/main/{detail}"
        )
    return messages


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
    """Return (url, state): state is "created", "open" or "closed".

    Reuses an issue with the same title, so a rerun opens no duplicate issue. An issue
    can exist before the scheduled run (opened early by hand); its body is left as is,
    because members may already have ticked boxes in it.
    """
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    api = f"https://api.github.com/repos/{repo}/issues"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    req = urllib.request.Request(f"{api}?state=all&per_page=100", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        for issue in json.load(resp):
            if issue["title"] == title:
                return issue["html_url"], issue["state"]

    issue = post_json(api, {"title": title, "body": body}, headers)
    return issue["html_url"], "created"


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
    parser.add_argument("kind", choices=list(KIND_DAYS))
    parser.add_argument("--date", help="YYYY-MM-DD, default: today in Vietnam")
    parser.add_argument("--dry-run", action="store_true", help="print instead of sending")
    args = parser.parse_args()

    today = date.fromisoformat(args.date) if args.date else datetime.now(VN_TZ).date()
    weekday = KIND_DAYS[args.kind]
    day = scheduled_day(today, weekday)
    if not day:
        name = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][weekday]
        sys.exit(f"{today}: '{args.kind}' runs on {name} (or the day after, for a late run); "
                 "pass --date to choose the week")
    stamp = day.strftime("%d/%m")
    week = week_of(day)
    if args.kind == "start":
        if not week:
            print(f"{day}: outside the project schedule, nothing to send")
            return
        texts = ([ANNOUNCE[week]] if week in ANNOUNCE else []) + build_week_start(week, day)
        for text in texts:
            if args.dry_run:
                print(f"ZALO:\n{text}\n")
            else:
                send_zalo(text)
        return

    if args.kind == "check":
        text = build_midweek(week, day) if week in MIDWEEK else None
        if not text:
            print(f"{day}: no mid-week files missing (or none set for this week), nothing to send")
        elif args.dry_run:
            print(f"ZALO:\n{text}")
        else:
            send_zalo(text)
        return

    stamp = (day + timedelta(days=1)).strftime("%d/%m")  # the deadline is the next day, Saturday
    if day + timedelta(days=1) == PLAN_DAY:
        title, body, zalo = build_plan_day(stamp)
    elif week:
        title, body, zalo = build_deadline(week, stamp)
    else:
        print(f"{day}: outside the project schedule, nothing to send")
        return

    if args.dry_run:
        print(f"ISSUE: {title}\n{body}\n\nZALO:\n{zalo}\n<issue link>")
        return

    url, state = create_issue(title, body)
    if state == "closed":
        print(f"Issue already closed, nothing sent: {url}")
        return
    # An open issue still gets the Zalo reminder; a manual rerun may send it twice.
    print(f"Issue ({state}): {url}")
    send_zalo(f"{zalo}\n{url}")


if __name__ == "__main__":
    main()
