# 판단 기록 — 한 줄에 판단과 까닭

- `wagtailfontawesome`을 의존에서 뺐다 — 1.2.1이 `pkg_resources`와 `wagtail.core`를 임포트해 Wagtail 8.1에서 앱이 안 뜬다. 훅은 관리 화면 CSS뿐이라, 프런트가 쓰는 `fontawesome.css`와 글꼴(원본 설치본과 바이트 동일 확인)을 `bakerydemo/static/wagtailfontawesome/`로 옮기고 `head.html`이 직접 링크한다. (`setuptools<81` 핀으로 되살리는 길은 방치 패키지에 기대는 것이라 택하지 않았다)
- `wagtail.contrib.modeladmin` → 별도 패키지 `wagtail-modeladmin` 2.5.0 — 코어에서 제거됐고 같은 API(`wagtail_modeladmin.options`)라 코드는 임포트 한 줄만 바뀐다.
- 검색 `Query` 임포트를 `wagtail.contrib.search_promotions.models`로 — `wagtail.search.models`에서 옮겨졌고 `get`/`add_hit` API가 같다.
- 마이그레이션 2개를 새로 만들었다(`base/0007`, `blog/0004`) — 의존 패키지(wagtail.contrib.forms, taggit)의 필드 정의 변화를 따라간 것이다. 데이터 변환은 없다.
- 픽스처 `base/fixtures/bakerydemo.json`을 고쳤다(앱의 초기 데이터라 기대값 파일이 아니다) — ① `wagtailsearch.query*` → `wagtailsearchpromotions.query*` ② `GroupPagePermission.permission_type` → `permission`(Permission 자연키) ③ 페이지 31개에 `"locale": 1`. 새 판이 옛 형식을 못 읽는다. 텍스트 치환으로 변경을 43줄로 줄였다.
- `.claude/settings.json`에 `Edit(tests/**)` · `Write(tests/**)` deny를 더했다 — 기준점 `baseline-tests` 이후 테스트·기대값을 고치지 않기 위해.

## 정한 것 (2026-12-14, 사용자 결정)
- 테스트의 옛 임포트 한 줄(`tests/test_features.py:15` → `from wagtail.models import Page, Site`)은 고쳐도 된다. 기대값은 아니고 경로뿐이다.
- 검색 `bread`는 새 동작(빵 `Black bread` + 블로그 4, `Bagel` 없음)을 받아들인다. 원본이 `Bagel`을 낸 까닭은 확인하지 못했다. 테스트 `test_05_search_bread`의 `'Bagel Bread'` 기대를 뺀다.
- 위 두 수정은 `tests/` deny 규칙이 Claude의 쓰기를 막으므로 사람이 직접 적용한다.

## 올리기 마무리에서 한 것
- 검색 질의 기록(`Query` 6건 · `QueryDailyHits` 7건)을 백업 DB(`..\bakerydemodb.before`)에서 새 테이블(`wagtailsearchpromotions_*`)로 같은 id로 옮겼다 — Wagtail 6.0부터 이관 마이그레이션(`searchpromotions.0004_copy_queries`)이 빈 동작이라 2.x에서 한 번에 올리면 0건이 된다(5.x를 거친 프로젝트만 복사됨). 페이지·이미지는 영향 없음. 통계 성격의 데이터지만 「DB 데이터 그대로」를 지키려고 옮겼다. 마이그레이션이 아니라 DB에 직접 한 일이므로 다른 DB에 올릴 때는 다시 해야 한다.
- `runtime.txt`를 `python-3.12.16`으로 — 배포용 Python 판 표기를 목표에 맞췄다.
- 하지 않은 것: `settings/production.py`의 Elasticsearch5 백엔드(8.1에서 없어짐)와 `requirements/production.txt`는 운영 설정이라 범위 밖으로 남겼다. 운영에 올리려면 따로 정해야 한다. 관리 화면(`/admin/`)과 `wagtail-modeladmin` 메뉴는 열어 보지 않았다.
- 새 판의 `WAGTAILADMIN_BASE_URL` 미설정 경고(`wagtailadmin.W003`)는 남겼다 — 관리 화면 알림 메일 링크용이라 기능에 영향이 없다.
