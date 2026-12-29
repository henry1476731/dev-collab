---
title: "협업 스킬을 게임 전용에서 모든 개발 프로젝트용으로 넓히고 이름을 dev-collab으로 바꿈"
author: Administrator
date: 2026-12-29
branch: main
cost: { minutes: 14, tokens: 165569 }
id: l-753b6b43
scope: repo
status: active
src: agent
---

## Decided
- 2026-12-29, 만든 사람이 정함: 스킬 이름을 game-collab에서 dev-collab으로 바꾼다. 게임이 아닌 개발에도 쓴다는 것이 이름에서 드러나야 해서다.
- "확인용 빌드"는 "확인용 결과물"로 바꾸고, 프로젝트 설정에 종류를 셋 중 하나로 적는다: 실행 파일·앱(빌드를 Drive에 올림) / 미리보기 주소(주소만 기록에 적음) / 없음(전체 검사 통과가 확인을 대신함). 게임은 예전과 똑같이 움직인다.
- 예전 것은 계속 읽힌다: 프로젝트의 collab/ 폴더와 기록 모양은 그대로, 예전 Drive 폴더 이름과 예전 설정 파일 위치도 받아 준다.

## Tried and ruled out
- 이름을 game-collab 그대로 두기: 이미 받아 간 사람에게는 편하지만 이름만 보면 게임 전용으로 보인다.
- team-collab: 절차가 Git·검사·빌드 중심이라 이름이 내용보다 넓다.
- 빌드 단계를 낱말만 바꿔 그대로 두기: 빌드가 없는 프로젝트가 매번 "빌드 없음"을 설명하고 넘어가야 한다.
- 빌드 단계를 부록으로 빼기: 게임 쪽 절차가 약해진다.

## Watch out
- 글 버전과 스크립트 버전의 SKILL.md는 스크립트 관련 문장만 다르다. 고칠 때는 양쪽을 함께 고치고 양식(assets)은 똑같이 둔다.
- 자동 배포 칸, Drive 폴더의 새 이름, 라이브러리는 함수 이름을 "바뀐 것"에 적어도 된다는 규칙은 Claude가 넣은 것이고 만든 사람의 확인을 아직 받지 않았다.
- 스킬 전체를 연습용 저장소에서 끝까지 돌려 보는 시험은 범용화 뒤에 하지 않았다.

In the code:
- text-version/dev-collab/, script-version/dev-collab/ (SKILL.md의 "확인용 결과물의 종류" 절)
- assets/project-template.md: "확인용 결과물 종류", "main에 올리면 자동 배포"
- scripts/drive_cleanup.py: FOLDER_NAMES = 02_확인용결과물, 02_확인용빌드
- scripts/release_notes.py: TEMPLATE_HINTS (새 안내 줄과 예전 안내 줄)
- 이 컴퓨터 설정: ~/.claude/dev-collab/local.md (예전 ~/.claude/game-collab/local.md)
