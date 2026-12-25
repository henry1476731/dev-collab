"""Drive의 확인용 빌드 가운데 정리 대상을 찾아 목록으로 보여 준다.

이 스크립트는 아무것도 지우지 않는다. 지우는 것은 사용자가 목록을 보고 승인한 뒤에 따로 한다.

사용:
  python drive_cleanup.py --drive <Drive 공유 폴더 경로> [--keep 5] [--days 14]
"""
import argparse
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collab_common import fail, setup_output

VERSION = re.compile(r"^v(\d{4})\.(\d{2})\.(\d{2})-(\d+)")
DATED = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")


def size_of(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def human(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return "%.1f%s" % (size, unit) if unit != "B" else "%dB" % size
        size /= 1024.0


def main():
    setup_output()
    parser = argparse.ArgumentParser(description="정리 대상 빌드를 찾는다. 지우지 않는다.")
    parser.add_argument("--drive", required=True)
    parser.add_argument("--keep", type=int, default=5, help="main에 올라간 빌드를 몇 개 남길지")
    parser.add_argument("--days", type=int, default=14, help="브랜치 빌드를 며칠 뒤 정리 대상으로 볼지")
    args = parser.parse_args()

    folder = os.path.join(args.drive, "02_확인용빌드")
    if not os.path.isdir(args.drive):
        fail("Drive 폴더가 이 컴퓨터에 연결되어 있지 않습니다: %s" % args.drive)
    if not os.path.isdir(folder):
        fail("확인용 빌드 폴더가 없습니다: %s" % folder)

    today = datetime.date.today()
    released, others = [], []
    for name in sorted(os.listdir(folder)):
        match = VERSION.match(name)
        if match:
            released.append((tuple(int(part) for part in match.groups()), name))
            continue
        dated = DATED.match(name)
        day = None
        if dated:
            try:
                day = datetime.date(*(int(part) for part in dated.groups()))
            except ValueError:
                day = None
        if day is None:
            day = datetime.date.fromtimestamp(os.path.getmtime(os.path.join(folder, name)))
        others.append(((today - day).days, name))

    released.sort(reverse=True)
    old_released = [name for _, name in released[args.keep:]]
    old_others = [(age, name) for age, name in others if age > args.days]

    print("# Drive 정리 대상 (이 목록은 아무것도 지우지 않았습니다)")
    print()
    print("## main에 올라간 빌드: 전체 %d개, 최근 %d개를 남김" % (len(released), args.keep))
    if not old_released:
        print("정리 대상 없음")
    for name in old_released:
        print("- %s (%s)" % (name, human(size_of(os.path.join(folder, name)))))
    print()
    print("## 올라가지 않은 브랜치 빌드: 전체 %d개, %d일이 지난 것" % (len(others), args.days))
    if not old_others:
        print("정리 대상 없음")
    for age, name in sorted(old_others, reverse=True):
        print("- %s (%d일 지남, %s)" % (name, age, human(size_of(os.path.join(folder, name)))))
    print()
    print("03_백업지점은 정리 대상으로 찾지 않습니다.")


if __name__ == "__main__":
    main()
