# 풀 문제 — 올리기를 막는 것과 기능을 깨는 것만 (gap.md에서 고름)

고르지 않은 것: B10(debug_toolbar는 의존 판만 올리면 됨 — P1에 포함), B13(템플릿 태그는 올린 뒤 렌더 테스트가 잡는다), A11의 Elasticsearch(운영 설정 `production.py` — 범위 밖, 판단은 decisions.md).

## P1. 패키지·Python 판이 묶여 설치가 안 된다
- 문제: Django<4.1·wagtail<2.17·Python 3.10으로 묶여 Wagtail 8.1을 못 깐다
- 근거: gap A1~A3, A10 · `requirements/base.txt:1,3,4,5` · `runtime.txt:1`
- 완료 상태: 새 가상환경(Python 3.12)에 Wagtail 8.1 · Django 6.x가 깔리고 `pip check`가 충돌 없음
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `python --version` · `pip check`

## P2. `wagtail.core` 등 옛 임포트 경로로 앱이 안 뜬다
- 문제: 제거된 모듈 경로(`wagtail.core.*`, `wagtail.admin.edit_handlers`, `*.edit_handlers`)와 `'wagtail.core'` 앱 라벨
- 근거: gap A4~A6 · `settings/base.py:60` · `base/models.py:8-20` · 마이그레이션 8개(A5)
- 완료 상태: `manage.py check`가 오류 없이 통과
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` · `makemigrations --check --dry-run`이 빠진 마이그레이션 없음

## P3. 제거된 패널·modeladmin·fontawesome 때문에 모델 로드가 깨진다
- 문제: `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel` 제거, `wagtail.contrib.modeladmin` 제거, `wagtailfontawesome`
- 근거: gap A7·A9·A10 · `base/models.py:129,…` · `base/wagtail_hooks.py:1` · `settings/base.py:57,67`
- 완료 상태: 서버가 뜨고 `/` · `/blog/` · `/breads/` · `/locations/`가 200
- 확인 방법: 서버 기동 후 위 주소 열기, 아이콘(FontAwesome)이 보이는지 눈으로

## P4. StreamField·DB 마이그레이션이 데이터를 바꾼다
- 문제: StreamField JSON 변환 마이그레이션이 DB의 페이지(30)·이미지(37)에 닿는다
- 근거: gap A8·B9 · `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`
- 완료 상태: `migrate` 후 페이지 30개·이미지 37개, 본문(StreamField)이 그대로 렌더
- 확인 방법: `/api/v2/pages/` `total_count` 30 · `/api/v2/images/` 37 · 블로그 글 본문 열어 보기

## P5. 검색 모듈 분리로 검색 결과가 바뀔 수 있다
- 문제: `wagtail.search`가 `modelsearch`로 분리 (`Query` · `index` 임포트, `.search()` 동작)
- 근거: gap A11·A12·B5 · `search/views.py:5-6,24-33`
- 완료 상태: `/search/?q=bread`가 빵 + 블로그 글 4, `q=wild`가 1건, `q=london`이 0건 — 원본과 같다
- 확인 방법: keep.md 5번 값과 견준다

## P6. ☰ 메뉴가 구식 JS에 기대 있다
- 문제: jQuery 1.12.4 + bootstrap.js 3.3.7 `data-toggle="collapse"`
- 근거: gap B1·B2 · `templates/base.html:42-43` · `templates/includes/header.html:8,23`
- 완료 상태: 좁은 창에서 ☰가 메뉴를 연다(JS를 유지하든 교체하든)
- 확인 방법: 브라우저 폭을 줄여 ☰ 누르기. (정적 파일이 그대로면 변하지 않는다 — 판단: JS 교체는 이번 범위 밖, decisions.md)

## P7. API 응답·화면이 신판에서 달라질 수 있다
- 문제: 항목 이름·값, 영업 상태 문구, 태그 필터, 문의 감사 화면
- 근거: gap B3~B8 · `api.py` · `locations/models.py:184` · `blog/models.py:173,181` · `base/models.py:342`
- 완료 상태: 기능 중심 테스트(keep.md 줄마다)가 모두 통과
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py test`
