#!/usr/bin/env python3
"""Post a short Zalo message when someone pushes work files to main.

Runs from .github/workflows/notify-push.yml on push. Reads the push payload from
GITHUB_EVENT_PATH. Only files under WORK_DIRS are reported.

  GITHUB_EVENT_PATH=sample.json python3 .github/scripts/notify_push.py --dry-run
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from remind import send_zalo  # noqa: E402  (same gate: ZALO_ENABLED)

WORK_DIRS = ("01-requirements/", "02-design/", "03-sql/", "04-app/")
# git author name or GitHub username -> name the team uses
DISPLAY_NAMES = {"NTH": "Hiếu", "NTHXXIV": "Hiếu"}
MAX_FILES = 6


def changes_by_author(event):
    """Return {display name: [paths]} for work files, in push order."""
    result = {}
    for commit in event.get("commits", []):
        author = commit.get("author", {})
        name = DISPLAY_NAMES.get(author.get("username")) or DISPLAY_NAMES.get(author.get("name")) or author.get("name", "?")
        for key in ("added", "modified", "removed"):
            for path in commit.get(key, []):
                if path.startswith(WORK_DIRS):
                    files = result.setdefault(name, [])
                    if path not in files:
                        files.append(path)
    return result


def build_message(name, paths, repo):
    shown = "\n".join(f"• {p}" for p in paths[:MAX_FILES])
    more = f"\n• … và {len(paths) - MAX_FILES} file khác" if len(paths) > MAX_FILES else ""
    return f"📥 [CSDL N4] {name} vừa cập nhật:\n{shown}{more}\nhttps://github.com/{repo}/commits/main"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="print instead of sending")
    args = parser.parse_args()

    with open(os.environ["GITHUB_EVENT_PATH"]) as f:
        event = json.load(f)
    repo = os.environ.get("GITHUB_REPOSITORY", "NTHXXIV/int1313-g4-lab-asset-tracking")

    changes = changes_by_author(event)
    if not changes:
        print("No work files changed, nothing to send")
        return
    for name, paths in changes.items():
        text = build_message(name, paths, repo)
        if args.dry_run:
            print(f"ZALO:\n{text}\n")
        else:
            send_zalo(text)


if __name__ == "__main__":
    main()
