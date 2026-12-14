# 검증 기준 — bakerydemo 올리기

## 목표 (올리기가 끝나면 참)
- Wagtail 8.1 · Django 6.x · Python 3.12 — 새 가상환경 `.venv312`에서 `pip show wagtail django`
- 원본 `.venv`(3.10.22 · 2.16.3 · 4.0.10)와 기준점 태그는 바뀌지 않는다

## 유지할 기능
`notes/keep.md` 1~14줄. 줄마다 `tests/`에 테스트가 붙는다(4부 「기능 고정」). 기대값 = 2022 원본이 낸 출력(`tests/expected/`).
핵심: 메뉴·☰ · 블로그 순서·태그 · 빵 원산지/종류 · 매장 시간/상태 · 검색 · 문의 감사 · API 필드·값 · 데이터(페이지 30 · 이미지 37).

## 완료 기준 (내가 돌릴 명령 → 기대 결과)
| 명령 (PowerShell, 이 폴더) | 기대 |
|---|---|
| `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail 8.1 · Django 6 |
| `.\.venv312\Scripts\python.exe --version` | 3.12.x |
| `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과, 테스트 수가 기준점보다 줄지 않음 |
| `.\.venv312\Scripts\python.exe manage.py check` · `makemigrations --check --dry-run` | 오류 없음 · 빠진 마이그레이션 없음 |
| 올린 DB에서 `/api/v2/pages/` · `/api/v2/images/` `total_count` | 30 · 37 (올리기 전과 같다) |
| `git diff <기준점 태그> -- tests/` | 변경 없음 |
| `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경 없음 |

## 변경 범위
- 고쳐도 되는 것: `bakerydemo/**`(앱 코드 · 마이그레이션 · 템플릿 · 설정) · `requirements/**` · `runtime.txt` · `notes/**` · 새 가상환경 `.venv312/`
- 고치면 안 되는 것: `tests/` 전체(기준점 태그 이후 — 특히 `tests/expected/**`) · 원본 `.venv/` · `harness/CONTRACT.md`의 완료 기준 · `notes/request.md` · `notes/keep.md`
- DB: `bakerydemodb`는 `..\bakerydemodb.before`에 복사한 뒤에만 `migrate`한다

## 하네스 점검 — 알려진 구멍(고치지 않고 적는다)
| 구멍 | 근거 | 막을 규칙 / 사람이 확인할 것 |
|---|---|---|
| `tests/expected/`를 명령(PowerShell `Set-Content` · `git checkout` 등)으로 쓰는 길은 Edit/Write deny가 막지 못한다 | Edit/Write 규칙은 명령 안의 파일 쓰기를 가리지 못한다 | 마무리에서 `git diff <기준점 태그> -- tests/`로 직접 본다 (이것이 「됐다」의 근거) |
| 원본 `.venv`에 설치하는 길 | `pip install`은 ask지만 명령에 `.venv\Scripts\python.exe`를 쓰면 같은 ask 한 번으로 통과한다 | 승인 창에서 경로가 `.venv312`인지 본다. 끝에 `kituv.py pip list -p .venv`가 2.16.3인지 확인 |
| 실제 DB `bakerydemodb`가 바뀌는 길 | `manage.py migrate`는 allow도 deny도 없어 매번 묻는다 | 복사본(`..\bakerydemodb.before`)이 있을 때만 승인. 끝에 페이지·이미지 수를 견준다 |
| 커밋에 셋업 파일이 끼는 길 | `.gitignore`가 `.venv*/` 등을 무시한다 | 커밋 전 `git status`로 `.venv312` · DB가 안 보이는지 본다 |
