"""main에 올릴 때 붙일 다음 버전 번호를 알려 준다.

원격 저장소의 태그를 직접 읽어서 센다. 아무것도 바꾸지 않는다.

사용:
  python next_version.py --repo <저장소 경로> [--date 2026-12-24]
"""
import argparse
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collab_common import GitError, fail, git_run, setup_output


def main():
    setup_output()
    parser = argparse.ArgumentParser(description="다음 버전 번호(연.월.일-순번)를 알려 준다.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--date", default="", help="연-월-일. 비우면 이 컴퓨터의 오늘 날짜")
    args = parser.parse_args()

    if args.date:
        try:
            day = datetime.datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            fail("날짜는 2026-12-24 같은 모양으로 적어야 합니다: %s" % args.date)
    else:
        day = datetime.date.today()
    stamp = day.strftime("%Y.%m.%d")

    code, out, err = git_run(args.repo, "ls-remote", "--tags", args.remote)
    if code != 0:
        fail("원격 저장소의 태그를 읽지 못했습니다. 번호를 짐작해서 붙이지 마세요. (%s)" % err)

    pattern = re.compile(r"refs/tags/v%s-(\d+)(\^\{\})?$" % re.escape(stamp))
    used = sorted({int(m.group(1)) for m in (pattern.search(line) for line in out.splitlines()) if m})
    number = (used[-1] + 1) if used else 1

    print("버전 번호: %s-%d" % (stamp, number))
    print("태그: v%s-%d" % (stamp, number))
    print("그날 원격에 이미 있는 태그: %s" % (", ".join("v%s-%d" % (stamp, n) for n in used) if used else "없음"))


if __name__ == "__main__":
    try:
        main()
    except GitError as error:
        fail(str(error))
