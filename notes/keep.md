# 지킬 기능 체크리스트

형식: 유저가 하는 일 → 보이는 결과. 기대값은 2022 원본(Wagtail 2.16.3, 서버 8040)에서 직접 확인한 값이다.
확인 방법: 원본 서버에서 curl로 응답을 받아 값을 읽었다. (☰ 열림은 브라우저에서 눈으로 확인할 줄)

## 요청의 여덟 줄
1. **메뉴** — 홈 `/`에서 위 메뉴로 모든 화면에 간다 → 메뉴 링크가 blog · breads · locations 등으로 이어진다. 좁은 창에서 ☰(`navbar-toggle`, `data-target="#main-navigation"`)를 누르면 메뉴가 열린다 (jQuery 1.12 + bootstrap.js 3.3.7 의존 — **JS 교체 시 가장 깨지기 쉬움**)
2. **블로그** — `/blog/`에 글 6개가 `date_published` 내림차순으로 나온다: Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Greatest Thing Since Sliced Bread → Tracking Wild Yeast. 태그 8개(baking dessert fermentation fire grain sandwich soda yeast). `/blog/tags/yeast/`를 누르면 3글만 남는다: Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda
3. **빵** — `/breads/anadama-bread/`에 Origin `United States (New England)`, Type `Yeast bread`가 보인다
4. **매장** — `/locations/london/`에 영업 상태 문구 `This location is currently open`(시간 의존)과 `Opening hours`(MON 6 a.m.-8 p.m., TUES 5 a.m.-9 p.m., WED 8 a.m.-6 p.m., THUR 7 a.m.-7 p.m., FRI Closed, SAT 7 a.m.-7 p.m., SUN 9 a.m.-noon)가 보인다. 매장 6곳: akranes · hofn · london · new-york · reykjavik · wellington
5. **검색** — `/search/?q=bread` → 빵 `Black bread`와 블로그 글 4(※ 원본 2.16은 빵 `Bagel`도 냈다 — 8.1에서 빠지는 것을 받아들이기로 정했다, decisions.md) (Bread and Circuses · Great Icelandic Baking Show · Joy of (Baking) Soda · Greatest Thing Since Sliced Bread). `q=wild` → `Tracking Wild Yeast` 1건. 없는 말(`london`)은 `No results found`
6. **문의** — `/contact-us/` 폼(subject · your_name · your_email · purpose[Comment/Question/Feedback] · body)을 보내면 감사 문구 `Thanks! We've received your message and will get back to you shortly.`가 뜬다 (POST 200, 리디렉션 없음)
7. **외부 연동 API** — `/api/v2/pages/` → `meta.total_count` 30, 항목 키 `id` · `meta` · `title`; `/api/v2/images/` → total_count 37; `/api/v2/documents/` → 0건. 항목의 `id`·`title`·`meta.type`·`meta.slug`·`meta.html_url`이 그대로
8. **데이터** — DB의 페이지 30개(API 기준 live)와 이미지 37개가 그대로다

## 화면을 둘러보며 더한 줄
9. **홈** — `/`에 제목 `Welcome to the Wagtail Bakery!`가 보인다
10. **빵 목록** — `/breads/`에 빵 페이지 링크가 나온다 (anadama-bread · anpan · appam-hoppers · arepa …)
11. **없는 태그** — `/blog/tags/<없는 태그>/`는 302로 `/blog/`에 돌아간다
12. **검색 빈 입력** — `?q=` 빈 값은 `You didn’t search for anything!`
13. **사이트맵** — `/sitemap.xml`이 응답한다
14. **404** — 없는 주소는 404 화면

## 주의
- ⚠ API의 `detail_url`·`html_url`은 DB의 Site 호스트(`127.0.0.1:8000`) 기준이다 — 서버 포트와 무관, 그대로여야 한다
- ⚠ 영업 상태는 시각에 따라 `open`/`closed`가 바뀐다 — 테스트는 시각을 고정해야 한다
