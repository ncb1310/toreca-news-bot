import unittest
import news_bot as bot
from editorial import GUIDES

class HashtagTests(unittest.TestCase):
    def assert_within_post_budget(self, post, url):
        self.assertIn(url, post.splitlines())
        self.assertEqual(post.count(url), 1)
        # A link costs 23 wherever it appears, including before the hashtags.
        text_without_link = post.replace(url, '', 1)
        self.assertLessEqual(len(text_without_link) * 2 + 23, 270)

    def test_every_guide_has_relevant_hashtags_within_budget(self):
        for _, title, _, body, url in GUIDES:
            post = bot.format_post(dict(kind='guide',title=title,body=body,url=url))
            self.assertIn('#トレカ', post)
            self.assertIn('#トレカ初心者', post)
            self.assert_within_post_budget(post, url)

    def test_news_game_and_event_tags_are_kept_even_for_long_titles(self):
        for source,title,expected in [('pokemon','ポケカ抽選販売'+'あ'*500,['#ポケカ','#抽選情報']),('onepiece','予約販売'+'あ'*500,['#ワンピースカード','#予約情報']),('labo','ポケカ再入荷'+'あ'*500,['#ポケカ','#再販情報'])]:
            item=dict(source=source,title=title,url='https://example.com/news',published='2026-11-15')
            post=bot.format_post(item)
            for tag in expected:
                self.assertIn(tag,post)
            self.assert_within_post_budget(post, item['url'])

    def test_lottery_with_a_separate_application_link_keeps_its_hashtags(self):
        application_url = 'https://example.com/apply?campaign=' + 'a' * 200
        item = dict(source='pokemon', title='ポケカ抽選販売' + 'あ' * 500,
                    url='https://example.com/news', application_url=application_url,
                    published='2026-12-14')
        post = bot.format_post(item)
        self.assertIn(application_url + '\n\n#トレカ', post)
        self.assertIn('#抽選情報', post)
        self.assertNotIn(item['url'], post)
        self.assert_within_post_budget(post, application_url)

    def test_generic_retailer_posts_still_have_tags(self):
        item=dict(source='hobby',title='カード販売の公式案内',url='https://www.hbst.net/?p=1',published='2026-11-15')
        self.assertIn('#トレカ',bot.format_post(item))
