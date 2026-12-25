"""작업을 시작할 때 읽어야 할 것을 한 번에 모아 보여 준다.

내 작업 폴더의 파일은 바꾸지 않는다. 원격의 최신 상태를 받아 오기만 한다.

사용:
  python start_report.py --repo <저장소 경로> [--me 작업자명] [--drive <Drive 공유 폴더 경로>]
"""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collab_common import (
    GitError, fail, field, git, git_run, list_md, ref_exists, section,
    setup_output, show, title,
)


def record_summary(text, path):
    lines = ["### %s" % title(text), "- 파일: %s" % path]
    for name in ("작업자", "날짜", "버전", "상태"):
        value = field(text, name)
        if value:
            lines.append("- %s: %s" % (name, value))
    handoff = section(text, "다음 작업자에게")
    if handoff:
        lines.append("- 다음 작업자에게:")
        lines.extend("  " + line for line in handoff.splitlines())
    return "\n".join(lines)


def main():
    setup_output()
    parser = argparse.ArgumentParser(description="작업 시작 보고에 필요한 것을 모은다.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--main", default="main")
    parser.add_argument("--me", default="", help="작업자명. 내 마지막 기록 뒤의 것을 전부 보여 준다.")
    parser.add_argument("--recent", type=int, default=5)
    parser.add_argument("--drive", default="", help="이 컴퓨터의 Drive 공유 폴더 경로")
    parser.add_argument("--stale-days", type=int, default=3)
    parser.add_argument("--no-fetch", action="store_true")
    args = parser.parse_args()

    repo = args.repo
    main_ref = "%s/%s" % (args.remote, args.main)

    try:
        git(repo, "rev-parse", "--git-dir")
    except GitError as error:
        fail("Git 저장소가 아닙니다. (%s)" % error)

    print("# 작업 시작 보고 자료")
    print()

    if not args.no_fetch:
        code, _, err = git_run(repo, "fetch", "--prune", args.remote)
        if code != 0:
            print("> 주의: 원격에서 새 상태를 받아 오지 못했습니다. 아래는 마지막으로 받아 온 상태입니다.")
            print("> (%s)" % err)
            print()

    if not ref_exists(repo, main_ref):
        fail("%s 를 찾을 수 없습니다. 원격 저장소와 기본 브랜치 이름을 확인하세요." % main_ref)

    # 내 작업 폴더
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    dirty = [line for line in git(repo, "status", "--porcelain", "--untracked-files=all").splitlines() if line.strip()]
    print("## 내 작업 폴더")
    print("- 지금 브랜치: %s" % branch)
    print("- 저장하지 않은 변경: %s" % ("%d개 파일" % len(dirty) if dirty else "없음"))
    print()

    # 새 변경
    behind = int(git(repo, "rev-list", "--count", "HEAD..%s" % main_ref).strip())
    print("## 원격 main에 새로 올라온 변경")
    if behind == 0:
        print("없음")
    else:
        print("%d건 (내 작업 폴더에는 아직 합치지 않았습니다)" % behind)
        log = git(repo, "log", "-n", "30", "--date=short", "--format=- %ad %s", "HEAD..%s" % main_ref)
        print(log.rstrip())
        if behind > 30:
            print("- ... 그 밖에 %d건" % (behind - 30))
    print()

    # 최근 기록
    records = list_md(repo, main_ref, "collab/records")
    chosen = records[-args.recent:] if args.recent > 0 else []
    if args.me:
        mine = [i for i, path in enumerate(records) if "_%s_" % args.me in os.path.basename(path)]
        if mine and len(records) - mine[-1] > len(chosen):
            chosen = records[mine[-1]:]
    print("## 원격 main의 최근 작업 기록 (전체 %d건 가운데 %d건)" % (len(records), len(chosen)))
    if not chosen:
        print("없음")
    for path in reversed(chosen):
        print()
        print(record_summary(show(repo, main_ref, path), path))
    print()

    # 합쳐지지 않은 브랜치
    refs = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/%s" % args.remote).split()
    unmerged = []
    done = []
    for ref in refs:
        if ref == main_ref or ref.endswith("/HEAD") or ref == args.remote:
            continue
        code, _, _ = git_run(repo, "merge-base", "--is-ancestor", ref, main_ref)
        if code != 0:
            unmerged.append(ref)
        elif args.me and ref.startswith("%s/%s/" % (args.remote, args.me)):
            done.append(ref)
    print("## main에 합쳐지지 않은 원격 브랜치 (%d개)" % len(unmerged))
    if not unmerged:
        print("없음")
    for ref in unmerged:
        ahead = git(repo, "rev-list", "--count", "%s..%s" % (main_ref, ref)).strip()
        last = git(repo, "log", "-n", "1", "--date=short", "--format=%ad", ref).strip()
        print()
        print("### 브랜치 %s" % ref)
        print("- main보다 앞선 변경: %s건, 마지막 변경: %s" % (ahead, last))
        _, changed, _ = git_run(repo, "diff", "--name-only", "-z", "%s...%s" % (main_ref, ref), "--", "collab/records/")
        paths = [p for p in changed.split("\0") if p.endswith(".md")]
        if not paths:
            print("- 이 브랜치에만 있는 작업 기록: 없음")
        for path in paths:
            code, text, _ = git_run(repo, "show", "%s:%s" % (ref, path))
            if code != 0:
                continue
            print()
            print(record_summary(text, path).replace("### ", "#### ", 1))
        _, other, _ = git_run(repo, "diff", "--name-only", "-z", "%s...%s" % (main_ref, ref), "--", "collab/")
        extra = [p for p in other.split("\0") if p and not p.startswith("collab/records/")]
        if extra:
            print()
            print("- 이 브랜치가 바꾼 설정·기획 의도·미룬 일 파일 (main에 올라가기 전에는 아래 목록에 나오지 않음):")
            for path in extra:
                print("  - %s" % path)
    print()

    if args.me:
        print("## main에 다 올라간 내 브랜치 (%d개, 지워도 잃는 것이 없음)" % len(done))
        print("\n".join("- %s" % ref for ref in done) if done else "없음")
        print()

    # 미룬 일
    todos = list_md(repo, main_ref, "collab/todo")
    print("## 미룬 일 (%d건)" % len(todos))
    if not todos:
        print("없음")
    for path in todos:
        text = show(repo, main_ref, path)
        again = field(text, "다시 묻기")
        print("- %s (미룬 사람: %s, 미룬 날: %s, 다시 묻기: %s) [%s]" % (
            title(text), field(text, "미룬 사람") or "?", field(text, "미룬 날") or "?",
            again or "?", path))
    print()

    # 책임자 미확인
    code, intent, _ = git_run(repo, "show", "%s:collab/intent.md" % main_ref)
    pending = [line.strip() for line in intent.splitlines()
               if code == 0 and "책임자 미확인(" in line and line.lstrip().startswith("|")]
    print("## 기획 의도에서 책임자가 아직 못 본 항목 (%d건)" % len(pending))
    if not pending:
        print("없음")
    for line in pending:
        print(line)
    print()

    # Drive 작업 중 표시
    print("## Drive 작업 중 표시")
    if not args.drive:
        print("Drive 경로를 받지 않아 확인하지 않았습니다.")
    elif not os.path.isdir(args.drive):
        print("Drive 폴더가 이 컴퓨터에 연결되어 있지 않습니다: %s" % args.drive)
    else:
        folder = os.path.join(args.drive, "00_작업중")
        names = sorted(n for n in os.listdir(folder) if n.endswith(".md")) if os.path.isdir(folder) else []
        shown = 0
        now = datetime.datetime.now()
        for name in names:
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8", errors="replace") as handle:
                content = handle.read().strip()
            if not content:
                continue
            shown += 1
            age = (now - datetime.datetime.fromtimestamp(os.path.getmtime(path))).days
            note = " — %d일 전에 마지막으로 바뀜. 오래된 표시일 수 있으니 당사자에게 확인" % age if age > args.stale_days else ""
            print()
            print("### %s%s" % (name, note))
            print("\n".join(content.splitlines()[:20]))
        if shown == 0:
            print("없음")


if __name__ == "__main__":
    try:
        main()
    except GitError as error:
        fail(str(error))
