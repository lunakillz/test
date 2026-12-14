# bakerydemo — 2022년에 멈춘 Wagtail 사이트를 현행으로 올린다

## 목표
- Wagtail 8.1 · Django 6 · Python 3.12로 **한 번에** 올린다. 지금은 Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22(원본 `.venv`).
- 지킬 것: `notes/request.md`(유지할 기능 여덟 줄)와 `notes/keep.md`(화면에서 확인한 체크리스트). 유저 화면 · 외부 연동 API(`/api/v2/pages/`) · DB 데이터가 그대로여야 한다.
- 범위 밖: 관리 화면(`/admin/`).
- 기록: `notes/gap.md`(차이 분석) · `notes/problems.md`(풀 문제 P1~P7) · `harness/CONTRACT.md`(검증 기준) · 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩.

## 실행 명령 (Windows PowerShell, 이 폴더에서. 가상환경은 활성화하지 않고 경로로 부른다)
| 하는 일 | 명령 |
|---|---|
| 원본 앱 Python | `.\.venv\Scripts\python.exe` (3.10.22 · 원본 — **고치지 않는다**) |
| 올린 앱 Python | `.\.venv312\Scripts\python.exe` (올리는 동안 새로 만드는 3.12 가상환경) |
| 서버 | `<python> manage.py runserver 8040` |
| 테스트 | `<python> manage.py test` |
| 점검 | `<python> manage.py check` · `<python> manage.py makemigrations --check --dry-run` |
| 판 확인 | `<python> -m pip show wagtail django` |
- 올린 뒤에는 이 표의 「앱 Python」을 `.venv312`로 쓴다. 실제 DB는 `bakerydemodb`(git이 무시한다). 올리기 전 `..\bakerydemodb.before`에 복사해 둔다.
- 답과 보고는 한국어.

## 폴더 규칙
| 폴더 | Claude가 해도 되는 일 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트를 쓴다. `tests/expected/`는 기준점 태그 이후 **고치지 않는다** |
| `harness/` | 검증 기준(`CONTRACT.md`)만 채운다 |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |
| `bakerydemo/` (앱 코드) | 올리기에 필요한 곳만 고친다. 고친 곳은 보고에 적는다 |
| `.venv/` · `bakerydemodb` | 원본 가상환경은 바꾸지 않는다. 실제 DB는 복사해 둔 뒤에만 `migrate` |

## 공통 규칙
- 목표 판으로 **한 번에** 올린다(판을 나누는 건 막혔을 때만, 기준점으로 돌아와서).
- 테스트가 실패하면 **테스트와 기대값은 그대로 두고** 멈춰서 원인부터 알린다. 기대값은 2022년 원본이 실제로 낸 출력이다.
- 테스트 수를 줄이지 않는다. 지원 중단 경고는 지금 고칠지 남길지 내가 정한다.
- 새 가상환경에 설치한다. 원본 `.venv`에는 설치하지 않는다.
- **커밋 · 태그 · push는 내가 한다.** 커밋할 때가 되면 명령을 알려 준다.

## 보고 형식
결론 한 줄 → 근거가 있는 표(파일:줄이나 명령 출력) → 내가 판단할 것. 확인하지 못한 것은 「추측」이라고 쓴다.
