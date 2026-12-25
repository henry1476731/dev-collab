# game-collab 설치 안내 (스크립트 버전)

여러 사람이 서로 다른 컴퓨터에서 한 게임 프로젝트를 함께 만들 때, Claude가 같은 절차로 일하게 하는 스킬입니다.

이 묶음은 **스크립트 버전**입니다. 버전 번호 정하기, 릴리즈 노트 모으기처럼 세고 모으는 일을 Python 스크립트로 합니다. 글로만 된 버전(`game-collab.zip`)과 스킬 이름이 같으니 **둘 중 하나만 설치**합니다. 저장소에 남는 기록의 모양은 두 버전이 같아서, 팀 안에서 섞어 써도 기록은 서로 읽힙니다.

## 필요한 것

- Claude Code
- Python 3.8 이상 (터미널에서 `python --version` 또는 `python3 --version`으로 확인합니다. 따로 설치할 꾸러미는 없습니다)
- 원격 저장소가 연결된 Git 저장소 (게임 프로젝트)
- Google Drive 데스크톱 앱 (선택. 빌드와 릴리즈 노트를 공유 폴더로 나눌 때만 필요합니다)

## 설치

압축을 풀면 `game-collab` 폴더가 나옵니다. 이 폴더를 아래 두 곳 가운데 한 곳에 통째로 넣습니다.

### 방법 1: 내 컴퓨터에 설치 (나만 씀)

- Windows: `C:\Users\사용자이름\.claude\skills\game-collab\`
- Mac: `~/.claude/skills/game-collab/`

`skills` 폴더가 없으면 만듭니다. 이 컴퓨터의 모든 프로젝트에서 쓸 수 있습니다.

### 방법 2: 프로젝트에 설치 (팀 전체가 씀)

게임 저장소 안의 `.claude/skills/game-collab/`에 넣고 커밋해서 올립니다. 다른 작업자는 저장소를 받기만 하면 같은 절차를 쓰게 됩니다. 팀으로 쓴다면 이 방법을 권합니다. 모두가 같은 판을 쓰게 되기 때문입니다.

### 넣은 뒤 폴더 모양

`SKILL.md`가 `game-collab` 폴더 바로 아래에 있어야 합니다.

```
skills/
└── game-collab/
    ├── SKILL.md
    ├── LICENSE.txt
    ├── assets/
    │   ├── project-template.md
    │   ├── intent-template.md
    │   ├── record-template.md
    │   ├── todo-template.md
    │   └── local-template.md
    └── scripts/
        ├── collab_common.py
        ├── start_report.py
        ├── next_version.py
        ├── release_notes.py
        └── drive_cleanup.py
```

`game-collab/game-collab/SKILL.md`처럼 폴더가 한 겹 더 들어가면 인식되지 않습니다. 이 안내 파일(`INSTALL.md`)은 옮기지 않아도 됩니다.

## 설치 확인

Claude Code를 새로 시작하고 게임 프로젝트 폴더에서 이렇게 말합니다.

> 작업 시작하자

Claude가 작업자명을 묻거나 최근 기록을 읽기 시작하면 설치된 것입니다. `/game-collab`이라고 입력해도 됩니다.

## 처음 쓸 때 묻는 것

처음 한 번만 묻고 저장합니다.

| 묻는 것 | 저장되는 곳 |
|---|---|
| 작업자명, 이 컴퓨터의 Drive 공유 폴더 경로 | 이 컴퓨터의 `~/.claude/game-collab/local.md` |
| 책임자 이름, Drive를 쓸지, 검사와 빌드 방법 | 저장소의 `collab/project.md` |

저장하기 전에 Claude가 이해한 내용을 보여 주고 맞는지 묻습니다. 맞으면 "맞아, 진행해"를 고릅니다.

## 이렇게 말하면 됩니다

- 시작: "작업 시작하자", "이어서 하자"
- 점검: "점검해줘", "밸런스 봐줘"
- 수정: "수정 들어가자"
- 마무리: "기록 남겨", "메인에 올려", "오늘은 여기까지"

## Drive를 쓰지 않으려면

처음 설정할 때 Drive를 쓰지 않는다고 답하면 됩니다. 확인용 빌드는 각자 컴퓨터에서만 만들고, 릴리즈 노트는 저장소의 작업 기록으로 대신합니다.

## 스크립트가 하는 일

| 스크립트 | 하는 일 |
|---|---|
| `start_report.py` | 작업을 시작할 때 읽을 것(새 변경, 최근 기록, 남의 진행 중 작업, 미룬 일)을 한 번에 모읍니다 |
| `next_version.py` | 원격 저장소의 태그를 읽어 다음 버전 번호를 알려 줍니다 |
| `release_notes.py` | 작업 기록에서 "바뀐 것"만 뽑아 릴리즈 노트를 만듭니다 |
| `drive_cleanup.py` | 오래된 확인용 빌드를 찾아 목록으로 보여 줍니다. 지우지는 않습니다 |

스크립트는 Claude가 필요할 때 실행합니다. 직접 실행할 일은 없습니다. 저장소의 파일과 Drive에 이미 있는 파일을 바꾸거나 지우지 않습니다. Python이 없는 컴퓨터에서는 Claude가 같은 일을 직접 합니다.

## 지우기

넣었던 `game-collab` 폴더를 지웁니다. 프로젝트의 `collab/` 폴더와 기록은 그대로 남습니다.

## 사용 조건

무료로 쓰고 고칠 수 있고, 돈을 버는 게임을 만드는 데 써도 됩니다. 이 스킬 자체를 팔거나 자기가 만든 것처럼 내놓을 수는 없습니다. 전체 조건은 `game-collab/LICENSE.txt`에 있습니다.

만든 사람: KGB_henry · https://github.com/henry1476731
