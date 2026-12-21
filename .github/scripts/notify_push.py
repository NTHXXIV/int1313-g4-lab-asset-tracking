#!/usr/bin/env python3
"""Post a short Zalo message when someone pushes work files to main.

Runs from .github/workflows/notify-push.yml on push. Reads the push payload from
GITHUB_EVENT_PATH. Only files under WORK_DIRS are reported.

  GITHUB_EVENT_PATH=sample.json python3 .github/scripts/notify_push.py --dry-run
  python3 .github/scripts/notify_push.py --commit 262b781 --dry-run   # resend one commit
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from remind import send_zalo  # noqa: E402  (same gate: ZALO_ENABLED)

WORK_DIRS = ("01-requirements/", "02-design/", "03-sql/", "04-app/")
# git author name or GitHub username -> name the team uses
DISPLAY_NAMES = {
    "NTH": "Hiếu", "NTHXXIV": "Hiếu",
    "9bany": "Bươc",
    "dwork1095-pixel": "Điệp",
}
MAX_FILES = 6


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def pushed_commits(event):
    """SHAs of the pushed commits, oldest first, read from git (needs fetch-depth: 0)."""
    before, after = event.get("before", ""), event["after"]
    if not before.strip("0"):  # new branch: no "before" commit
        return [after]
    return git("rev-list", "--reverse", f"{before}..{after}").split()


def changes_by_author(event):
    """Return {display name: [paths]} for work files, in push order.

    File lists come from git, not from the payload: the per-commit added/modified/removed
    lists in the push payload came back empty on Actions, so nothing was ever sent.
    """
    usernames = {c.get("id"): c.get("author", {}).get("username") for c in event.get("commits", [])}
    result = {}
    for sha in pushed_commits(event):
        author = git("show", "-s", "--format=%an", sha).strip()
        name = DISPLAY_NAMES.get(usernames.get(sha)) or DISPLAY_NAMES.get(author) or author
        for path in git("show", "--name-only", "--format=", sha).splitlines():
            if path.startswith(WORK_DIRS):
                files = result.setdefault(name, [])
                if path not in files:
                    files.append(path)
    return result


def push_link(event, repo):
    """(label, url) pointing at what this push brought: the merged PR, the single commit, or the compare view."""
    shas = pushed_commits(event)
    for sha in reversed(shas):
        m = re.match(r"Merge pull request #(\d+)", git("show", "-s", "--format=%s", sha))
        if m:
            title = git("show", "-s", "--format=%b", sha).strip().splitlines()
            label = f"PR #{m.group(1)}" + (f": {title[0]}" if title else "")
            return label, f"https://github.com/{repo}/pull/{m.group(1)}"
    if len(shas) == 1:
        return "", f"https://github.com/{repo}/commit/{shas[0]}"
    if event.get("compare"):
        return "", event["compare"]
    return "", f"https://github.com/{repo}/commits/main"


def build_message(name, paths, link):
    label, url = link
    shown = "\n".join(f"• {p}" for p in paths[:MAX_FILES])
    more = f"\n• … và {len(paths) - MAX_FILES} file khác" if len(paths) > MAX_FILES else ""
    head = f"📥 [CSDL N4] {name} vừa cập nhật" + (f" ({label})" if label else "")
    return f"{head}:\n{shown}{more}\n{url}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="print instead of sending")
    parser.add_argument("--commit", help="announce this one commit instead of the push (manual run)")
    args = parser.parse_args()

    if args.commit:
        event = {"after": args.commit}
    else:
        with open(os.environ["GITHUB_EVENT_PATH"]) as f:
            event = json.load(f)
    repo = os.environ.get("GITHUB_REPOSITORY", "NTHXXIV/int1313-g4-lab-asset-tracking")

    changes = changes_by_author(event)
    if not changes:
        print("No work files changed, nothing to send")
        return
    link = push_link(event, repo)
    for name, paths in changes.items():
        text = build_message(name, paths, link)
        if args.dry_run:
            print(f"ZALO:\n{text}\n")
        else:
            send_zalo(text)


if __name__ == "__main__":
    main()
