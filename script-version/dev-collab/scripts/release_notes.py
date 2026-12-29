"""작업 기록에서 "바뀐 것"만 뽑아 릴리즈 노트를 만든다.

전체 모음: main에 올린 뒤, main의 기록 전부로 만든다. 최근 것이 위에 온다.
  python release_notes.py --repo <저장소 경로> --out <Drive>/01_릴리즈노트/전체_릴리즈노트.md

한 건의 사본: 방금 쓴 기록 파일 하나에서 뽑는다.
  python release_notes.py --record <기록 파일 경로> --out <Drive>/01_릴리즈노트/<같은 이름>.md

--out을 비우면 화면에 보여 주기만 한다. 저장소는 바꾸지 않는다.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collab_common import (
    GitError, fail, field, list_md, ref_exists, section, setup_output, show, title,
)

# 양식의 안내 줄. 예전 양식(game-collab)으로 쓴 기록도 읽는다.
TEMPLATE_HINTS = ("쓰는 사람이 알아볼 말로", "플레이하는 사람이 알아볼 말로")


def changes_of(text):
    body = section(text, "바뀐 것")
    lines = [line for line in body.splitlines() if not line.strip().startswith(TEMPLATE_HINTS)]
    return "\n".join(lines).strip()


def entry(text, level):
    version = field(text, "버전")
    if version.startswith("(") or version == "미정":
        version = ""
    head = " · ".join(part for part in (version, field(text, "날짜"), title(text)) if part)
    lines = ["%s %s" % ("#" * level, head)]
    worker = field(text, "작업자")
    if worker:
        lines += ["", "작업자: %s" % worker]
    lines += ["", changes_of(text) or "(적힌 내용 없음)"]
    return "\n".join(lines)


def order(item):
    """날짜, 그날의 버전 순번, 파일 이름 순으로 줄 세운다."""
    path, text = item
    match = re.match(r"(\d{4})\.(\d{2})\.(\d{2})-(\d+)$", field(text, "버전"))
    version = tuple(int(part) for part in match.groups()) if match else ()
    return (field(text, "날짜"), version, path)


def main():
    setup_output()
    parser = argparse.ArgumentParser(description="릴리즈 노트를 만든다.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--ref", default="origin/main", help="전체 모음을 만들 기준")
    parser.add_argument("--record", default="", help="기록 파일 하나의 사본만 만든다")
    parser.add_argument("--out", default="", help="저장할 파일. 비우면 화면에 보여 준다")
    args = parser.parse_args()

    if args.record:
        if not os.path.isfile(args.record):
            fail("기록 파일이 없습니다: %s" % args.record)
        with open(args.record, encoding="utf-8") as handle:
            result = entry(handle.read(), 1) + "\n"
    else:
        if not ref_exists(args.repo, args.ref):
            fail("%s 를 찾을 수 없습니다." % args.ref)
        paths = list_md(args.repo, args.ref, "collab/records")
        texts = [(path, show(args.repo, args.ref, path)) for path in paths]
        texts.sort(key=order, reverse=True)
        parts = ["# 전체 릴리즈 노트", "", "%s 기준, 기록 %d건. 최근 것이 위에 있습니다." % (args.ref, len(texts))]
        for _, text in texts:
            parts += ["", entry(text, 2)]
        result = "\n".join(parts) + "\n"

    if not args.out:
        sys.stdout.write(result)
        return
    folder = os.path.dirname(os.path.abspath(args.out))
    if not os.path.isdir(folder):
        fail("저장할 폴더가 없습니다: %s" % folder)
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(result)
    print("저장함: %s" % args.out)


if __name__ == "__main__":
    try:
        main()
    except GitError as error:
        fail(str(error))
