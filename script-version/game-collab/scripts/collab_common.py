"""game-collab 스크립트가 함께 쓰는 도우미. 표준 라이브러리만 쓴다."""
import re
import subprocess
import sys


def setup_output():
    """한글이 깨지지 않게 출력을 UTF-8로 맞춘다."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


class GitError(Exception):
    pass


def git_run(repo, *args):
    """git을 실행해 (종료 코드, 출력, 오류 글)을 돌려준다."""
    try:
        proc = subprocess.run(
            ["git", "-C", repo, "-c", "core.quotepath=false", *args],
            capture_output=True,
        )
    except FileNotFoundError:
        raise GitError("git을 찾을 수 없습니다. Git이 설치되어 있는지 확인하세요.")
    return (
        proc.returncode,
        proc.stdout.decode("utf-8", "replace"),
        proc.stderr.decode("utf-8", "replace").strip(),
    )


def git(repo, *args):
    """git을 실행해 출력을 돌려준다. 실패하면 GitError."""
    code, out, err = git_run(repo, *args)
    if code != 0:
        raise GitError("git %s 실패: %s" % (" ".join(args), err))
    return out


def ref_exists(repo, ref):
    code, _, _ = git_run(repo, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
    return code == 0


def list_md(repo, ref, folder):
    """ref 시점의 folder 안에 있는 .md 파일 경로를 이름순으로 돌려준다."""
    code, out, _ = git_run(
        repo, "ls-tree", "-r", "-z", "--name-only", ref, "--", folder.rstrip("/") + "/"
    )
    if code != 0:
        return []
    return sorted(name for name in out.split("\0") if name.endswith(".md"))


def show(repo, ref, path):
    return git(repo, "show", "%s:%s" % (ref, path))


def title(text):
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "(제목 없음)"


def field(text, name):
    """'- 이름: 값' 줄의 값을 돌려준다. 없으면 빈 글."""
    match = re.search(r"^- %s:[ \t]*(.*)$" % re.escape(name), text, re.M)
    return match.group(1).strip() if match else ""


def section(text, heading):
    """'## heading'으로 시작하는 절의 본문을 돌려준다. 없으면 빈 글."""
    lines = text.splitlines()
    body = []
    inside = False
    for line in lines:
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip().startswith(heading)
            continue
        if inside:
            body.append(line)
    return "\n".join(body).strip()


def fail(message):
    print("오류: " + message, file=sys.stderr)
    sys.exit(1)
