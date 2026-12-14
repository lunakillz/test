"""기능 중심 테스트 — notes/keep.md의 줄마다 하나. 기대값은 2022년 원본(Wagtail 2.16.3)이 실제로 낸 출력이다.

기대값: tests/expected/api.json(원본 API 응답 전체), 나머지는 아래 상수(keep.md에서 옮김).
이 파일과 tests/expected/는 기준점 태그 이후 고치지 않는다.
"""
import json
import os
import re
from datetime import datetime
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from wagtail.core.models import Page, Site  # ponytail: 올릴 때 wagtail.models로 — 이 한 줄만 고친다

HERE = os.path.dirname(__file__)
API = json.load(open(os.path.join(HERE, 'expected', 'api.json'), encoding='utf-8'))
FIXTURE = os.path.join(HERE, '..', 'bakerydemo', 'base', 'fixtures', 'bakerydemo.json')

BLOG_ORDER = [
    'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
    'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast',
]
BLOG_TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']
YEAST_POSTS = ['Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda']
MENU = [('/breads/', 'Breads'), ('/locations/', 'Locations'), ('/blog/', 'Blog'),
        ('/gallery/', 'Gallery'), ('/contact-us/', 'Contact Us'), ('/about/', 'About')]
HOURS = ['MON : 6 a.m. - 8 p.m.', 'TUES : 5 a.m. - 9 p.m.', 'WED : 8 a.m. - 6 p.m.',
         'THUR : 7 a.m. - 7 p.m.', 'FRI : Closed', 'SAT : 7 a.m. - 7 p.m.', 'SUN : 9 a.m. - noon']


def text(response):
    """HTML에서 태그를 지우고 공백을 하나로."""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', response.content.decode('utf-8')))


def titles(response, css_class):
    return re.findall(r'class="%s">\s*([^<]*?)\s*<' % css_class, response.content.decode('utf-8'))


class FeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # load_initial_data와 같은 순서: 설치가 만든 기본 Site·Page를 지우고 픽스처를 올린다
        Site.objects.filter(hostname='localhost').delete()
        Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', FIXTURE, verbosity=0)
        call_command('update_index', verbosity=0)

    # 1 메뉴
    def test_01_menu_links_reach_every_screen(self):
        home = self.client.get('/')
        self.assertEqual(home.status_code, 200)
        html = home.content.decode('utf-8')
        nav = html[html.index('id="main-navigation"'):]
        nav = nav[:nav.index('</nav>')]
        self.assertEqual(re.findall(r'<a href="([^"]*)"[^>]*>([^<]*)', nav), MENU)
        for url, _ in MENU:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_01b_mobile_menu_toggle_markup(self):
        # ☰ 단추: 접기 동작은 브라우저 JS(jQuery + bootstrap)라 서버 테스트는 마크업과 스크립트 연결을 지킨다
        html = self.client.get('/').content.decode('utf-8')
        self.assertIn('class="navbar-toggle collapsed" data-toggle="collapse" data-target="#main-navigation"', html)
        self.assertIn('<nav class="collapse navbar-collapse" id="main-navigation"', html)
        self.assertEqual(
            re.findall(r'<script[^>]*src="([^"]*)"', html),
            ['/static/js/html5shiv.min.js', '/static/js/respond.min.js',
             '/static/js/jquery-1.12.4.min.js', '/static/js/bootstrap.min.js'])

    # 2 블로그
    def test_02_blog_order_and_tags(self):
        r = self.client.get('/blog/')
        self.assertEqual(titles(r, 'blog-list-title'), BLOG_ORDER)
        self.assertEqual(sorted(set(re.findall(r'href="/blog/tags/([^"]*)"', r.content.decode('utf-8')))), BLOG_TAGS)

    def test_02b_tag_filters_posts(self):
        r = self.client.get('/blog/tags/yeast/')
        self.assertEqual(titles(r, 'blog-list-title'), YEAST_POSTS)

    def test_02c_unknown_tag_redirects_to_blog(self):
        r = self.client.get('/blog/tags/nonexist/')
        self.assertEqual((r.status_code, r['Location']), (302, '/blog/'))

    # 3 빵
    def test_03_bread_origin_and_type(self):
        t = text(self.client.get('/breads/anadama-bread/'))
        self.assertIn('Origin United States (New England)', t)
        self.assertIn('Type Yeast bread', t)

    def test_03b_bread_list(self):
        r = self.client.get('/breads/')
        slugs = re.findall(r'href="/breads/([a-z][^"/]*)/"', r.content.decode('utf-8'))
        self.assertEqual(slugs, [
            'bolani', 'black-bread', 'bhakri', 'bazin', 'bammy', 'baguette-french-stick-french-bread',
            'bagel', 'arepa', 'appam-hoppers', 'anpan', 'anadama-bread'])

    # 4 매장
    def _location(self, now):
        with mock.patch('bakerydemo.locations.models.datetime') as dt:
            dt.now.return_value = now
            return text(self.client.get('/locations/london/'))

    def test_04_location_hours_and_open_status(self):
        t = self._location(datetime(2022, 4, 11, 12, 0))  # 월요일 정오
        self.assertIn('This location is currently open', t)
        self.assertIn('Opening hours ' + ' '.join(HOURS), t)

    def test_04b_location_closed_status(self):
        self.assertIn('Sorry, this location is currently closed', self._location(datetime(2022, 4, 15, 12, 0)))  # 금요일

    def test_04c_location_list(self):
        r = self.client.get('/locations/')
        slugs = sorted(set(re.findall(r'href="/locations/([a-z][^"/]*)/"', r.content.decode('utf-8'))))
        self.assertEqual(slugs, ['akranes', 'hofn', 'london', 'new-york', 'reykjavik', 'wellington'])

    # 5 검색
    def test_05_search_bread(self):
        t = text(self.client.get('/search/?q=bread'))
        for s in ['Bagel Bread', 'Black bread', 'Blog post: Bread and Circuses',
                  'Blog post: The Great Icelandic Baking Show', 'Blog post: The Joy of (Baking) Soda',
                  'Blog post: The Greatest Thing Since Sliced Bread']:
            self.assertIn(s, t)

    def test_05b_search_wild_and_none(self):
        self.assertIn('Blog post: Tracking Wild Yeast', text(self.client.get('/search/?q=wild')))
        self.assertIn('No results found', text(self.client.get('/search/?q=london')))
        self.assertIn('You didn’t search for anything!', text(self.client.get('/search/?q=')))

    # 6 문의
    def test_06_contact_form_shows_thanks(self):
        form = self.client.get('/contact-us/')
        for name in ['subject', 'your_name', 'your_email', 'purpose', 'body']:
            self.assertIn('name="%s"' % name, form.content.decode('utf-8'))
        r = self.client.post('/contact-us/', {
            'subject': 'hi', 'your_name': 'a', 'your_email': 'a@b.com', 'purpose': 'Feedback', 'body': 'text'})
        self.assertEqual(r.status_code, 200)
        self.assertIn("Thanks! We've received your message and will get back to you shortly.", text(r).replace('&#x27;', "'"))

    # 7 외부 연동 API
    def _api(self, path):
        r = self.client.get(path)
        self.assertEqual(r.status_code, 200, path)
        return r.json()

    def _all(self, endpoint):
        items, off = [], 0
        while True:
            d = self._api('/api/v2/%s/?limit=20&offset=%d' % (endpoint, off))
            items += d['items']
            off += 20
            if off >= d['meta']['total_count']:
                return d['meta']['total_count'], items

    def test_07_api_pages_list(self):
        total, items = self._all('pages')
        self.assertEqual(total, API['pages']['total_count'])
        self.assertEqual(items, API['pages']['items'])

    def test_07b_api_page_details(self):
        for pk, expected in API['page_detail'].items():
            self.assertEqual(self._api('/api/v2/pages/%s/' % pk), expected, 'page %s' % pk)

    def test_07c_api_images_and_documents(self):
        total, items = self._all('images')
        self.assertEqual((total, items), (API['images']['total_count'], API['images']['items']))
        for pk, expected in API['image_detail'].items():
            self.assertEqual(self._api('/api/v2/images/%s/' % pk), expected, 'image %s' % pk)
        self.assertEqual(self._api('/api/v2/documents/')['meta']['total_count'], 0)

    # 8 데이터
    def test_08_data_counts(self):
        from wagtail.images.models import Image  # ponytail: wagtail.images는 경로가 그대로
        self.assertEqual(Page.objects.live().exclude(depth=1).count(), 30)
        self.assertEqual(Image.objects.count(), 37)

    # 9 홈 · 13 사이트맵 · 14 404
    def test_09_home_title(self):
        self.assertIn('Welcome to the Wagtail Bakery!', text(self.client.get('/')))

    def test_13_sitemap(self):
        self.assertEqual(self.client.get('/sitemap.xml').status_code, 200)

    def test_14_not_found(self):
        self.assertEqual(self.client.get('/nope/').status_code, 404)
