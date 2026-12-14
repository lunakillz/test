# 차이 분석 — 지금(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

조사만 했다. 아무것도 고치지 않았다. 목표 판의 요구는 `wagtail-8.1` wheel의 METADATA(2026-12 PyPI)에서 읽었다:
`Requires-Python >=3.11`, `Django>=5.2` (지원 표기 5.2 · 6.0 · 6.1), `django-modelcluster>=6.5,<7`, `django-taggit>=5,<7`, `djangorestframework>=3.18`, `Pillow>=9.1`, `Willow[heif]>=1.11`, `django-treebeard>=4.8`, `modelsearch>=1.3.2,<1.4`, `django-tasks`, `django-ninja` 등.

## A. 올리기를 막는 것 (설치·임포트 단계에서 깨진다)

| # | 막는 것 | 근거 | 목표에서 요구 / 필요한 조치 |
|---|---|---|---|
| A1 | 패키지 판 고정 | `requirements/base.txt:1` `Django>=4.0,<4.1` · `:3` `wagtail>=2.16,<2.17` | Wagtail 8.1은 Django>=5.2·Python>=3.11 — 범위를 풀어야 설치된다 |
| A2 | Python 판 | `runtime.txt:1` `python-3.10.2` · 가상환경 `.venv` Python 3.10.22 | Python 3.11+ 필요 → 새 3.12 가상환경 |
| A3 | 묶인 의존성(Pillow) | 2.16 → Pillow<10, Pillow 9.5엔 3.12용 wheel 없음 (교안 7장) | A1을 풀면 Pillow>=9.1로 풀린다 |
| A4 | `wagtail.core` 패키지 제거(5.0) | `settings/base.py:60` `'wagtail.core'` · `urls.py:9` · `search/views.py:5` · `base/blocks.py:3` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` | `wagtail.core.*` → `wagtail.*` (`wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls`). INSTALLED_APPS `'wagtail.core'`는 `'wagtail'`로 |
| A5 | 마이그레이션이 `wagtail.core.*`를 임포트 | `base/migrations/0001_initial.py` · `0002` · `blog/migrations/0001·0003` · `breads/migrations/0001·0003` · `locations/migrations/0001·0003` (여덟 파일, 36줄) | 기존 마이그레이션도 새 경로로 고쳐야 `migrate`가 돈다 (`wagtail updatemodulepaths`) |
| A6 | `wagtail.admin.edit_handlers` · `*.edit_handlers` 제거 | `base/models.py:8-14,19` · `blog/models.py:13,16,18` · `breads/models.py:7-9,14` · `locations/models.py:10,13` | `FieldPanel`/`MultiFieldPanel`/`InlinePanel`은 `wagtail.admin.panels`로 |
| A7 | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` 제거(5.0) | `base/models.py:60,129-130,253,261,265,320-321,356-357` · `blog/models.py:38,82-83,156` · `breads/models.py:127-128,174` · `locations/models.py:123,169-170` | 모두 `FieldPanel('필드')`로 |
| A8 | StreamField 선언 방식 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 3.0~5.x `use_json_field`, 6.0+ 필수·`block_lookup` 마이그레이션. 기존 DB 데이터(JSON) 변환이 필요한지 확인 (`base`/`blog` 마이그레이션 새로 생김) |
| A9 | `wagtail.contrib.modeladmin` 제거(6.0) | `settings/base.py:57` · `base/wagtail_hooks.py:1-2` (ModelAdmin·ModelAdminGroup) | 별도 패키지 `wagtail-modeladmin` 2.5.0(>=3.10) 설치하거나, snippets의 viewset으로 이전. 관리 화면은 범위 밖이지만 앱 로드가 깨진다 |
| A10 | `wagtailfontawesome` 2.x 이전 판 | `requirements/base.txt:4` `<1.2` · `settings/base.py:67` · `templates/includes/head.html:30-31` | 최신 1.2.1 — Wagtail 8.1과 맞는지 설치·로드로 확인. 안 되면 FontAwesome을 직접 로드 |
| A11 | Elasticsearch5 백엔드 제거 | `settings/production.py:54` `wagtail.search.backends.elasticsearch5` · `requirements/production.txt:1` `elasticsearch==5.5.3` | 운영 설정용. 개발 DB 검색(`settings/base.py:181 backends.database`)은 `modelsearch`로 바뀌었을 수 있음 → **미확인, 올리며 `search/views.py`로 확인** |
| A12 | 검색 코드 | `search/views.py:5-6,24-33,41` (`wagtail.search.models.Query` · `.search()` · `Query.add_hit`) · `base/models.py:20` `wagtail.search.index` · `blog/models.py:17` · `breads/models.py:12` · `locations/models.py:12` | 8.1은 `modelsearch` 분리(요구 목록). `Query`·`index` 임포트 경로 변경 가능 → 미확인 |

## B. 올리면 깨질 수 있는 기능 (임포트 뒤, 동작이 바뀔 수 있다)

| # | 기능 (keep.md) | 위험 | 근거 |
|---|---|---|---|
| B1 | 1 메뉴 ☰ | jQuery 1.12.4·bootstrap.js 3.3.7의 `data-toggle="collapse"`에 접힘이 기댄다. JS를 올리거나 지우면 ☰가 안 열린다. 서버 테스트로는 안 잡히고 브라우저 확인이 필요 | `templates/base.html:42-43` · `templates/includes/header.html:8,23` · `templates/tags/top_menu.html:7` |
| B2 | 1 메뉴 (아이콘) | FontAwesome 글꼴 CSS를 `wagtailfontawesome`가 준다 — A10이 깨지면 아이콘이 사라진다 | `templates/includes/head.html:30-31` |
| B3 | 2 블로그 순서/태그 | `order_by('-date_published')`와 `RoutablePageMixin` 태그 라우트. routable_page·taggit/modelcluster 신판에서 동작 확인 필요 | `blog/models.py:173` · `:181-183`(@route) · `:206`(get_posts) |
| B4 | 2 블로그 태그 | `django-taggit`/`modelcluster` 메이저 변경(taggit 7, modelcluster 6.5) — `ClusterTaggableManager` · `TaggedItemBase` | `blog/models.py:7,10,42` |
| B5 | 5 검색 | A12와 같다 — 결과 집합/순서가 바뀔 수 있다. 특히 `BlogPage.objects.live().search()`가 DB 백엔드에서 같은 결과를 내는지 | `search/views.py:24-33` |
| B6 | 4 매장 영업 상태 | `is_open`은 timezone-naive `datetime.now()`(서버 로컬 시각)로 계산하는데 `USE_TZ=True`·`TIME_ZONE='UTC'`다. 코드는 그대로여도 테스트는 시각을 고정해야 한다 | `locations/models.py:184-197` · `settings/base.py:148,154` |
| B3b | 3 빵 | `Country`/`BreadType` FK 표시 — 필드 패널 교체와 무관하지만 템플릿 렌더 확인 | `breads/models.py:104-120` · `templates/breads/bread_page.html` |
| B7 | 6 문의 | `wagtail.contrib.forms`의 `AbstractEmailForm` — 폼 렌더·감사 화면·`FormSubmission` 처리가 바뀔 수 있다 | `base/models.py:18,342-370` · `templates/base/form_page.html` |
| B8 | 7 외부 연동 API | 응답 항목은 Wagtail `PagesAPIViewSet`이 정한다. 8.1에서 필드·메타·`detail_url` 형식이 바뀌면 "이름과 값이 그대로"가 깨진다. `rest_framework`는 >=3.18 | `api.py:1-18` · `urls.py:19` |
| B9 | 8 데이터 | 새 마이그레이션이 DB를 바꾼다(StreamField JSON 변환. `wagtail.core`→`wagtail` 이름 변경에도 DB 앱 라벨은 `wagtailcore` 그대로인지 확인). 페이지 30 · 이미지 37 보존 확인 필요 — **올리기 전 DB 복사 필수** | `base/migrations/*` · `settings/base.py:119` |
| B10 | 전체 | `debug_toolbar` 4.x 이하 `<4`로 묶여 있다. 신판 Django와 안 맞는다 → 9.0.0으로. 개발 도구라 올려도 되지만 `urls.py:24`가 항상 포함한다 | `requirements/base.txt:5` · `urls.py:5,24` · `settings/base.py:66,78` |
| B11 | 전체 | Django 4.0 → 6 사이에 제거된 설정: `USE_L10N`(4.0에서 지원 중단, 5.0에서 제거 — 있어도 무시되거나 경고) — 이 저장소가 쓴다. `DEFAULT_AUTO_FIELD`는 그대로 OK | `settings/base.py:152` · `settings/base.py:91` |
| B12 | 전체 | 의존 라이브러리 `django-dotenv==1.4.1`(2019년대 방치). Django 6에서 임포트 되는지 | `requirements/base.txt:2` · `manage.py:5,9` |
| B13 | 전체 | 템플릿 태그: `{% load static %}` 등은 그대로, `wagtailuserbar`·`wagtailimages_tags`의 `{% image %}`는 유지됨. 단 `wagtailcore_tags`의 `richtext`·`pageurl`도 올린 뒤 렌더로 확인 | `templates/**` (`load` 줄) |

## C. 확인하지 못한 것 (올리면서 확인)
- A11·A12의 `modelsearch` 분리가 `wagtail.search` 임포트를 깨는지, 호환 shim이 남아 있는지 — 8.1 소스로 확인 못함
- `wagtail.contrib.simple_translation`·`search_promotions`(`settings/base.py:42,64`)가 8.1에 남아 있는지
- `wagtailfontawesome` 1.2.1이 Wagtail 8.1·Django 6과 맞는지(`Requires-Python` 공란)
- `Willow[heif]`/`django-tasks`/`django-ninja` 등 신규 의존이 Windows·3.12에서 설치되는지

## 요약
- 설치를 막는 핵심은 `requirements/base.txt` 세 줄 (A1)과 Python 판 (A2).
- 코드는 **기계적 치환 두 종류**(`wagtail.core`→`wagtail`, `*Panel`→`FieldPanel`)가 거의 전부다. `wagtail updatemodulepaths`와 패널 교체로 풀린다.
- 기능이 깨지기 쉬운 곳은 ☰ 메뉴(JS)·검색(modelsearch)·API·StreamField 데이터 마이그레이션이다.
