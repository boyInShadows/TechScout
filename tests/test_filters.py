import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import deliver_digest, handle_update
from techscout.filters import filter_items, filter_reply, load_filters
from techscout.store import Store
from test_bot import FakeTelegram
from test_channel import ChannelTelegram, CHANNEL
from test_controls import message
from test_selection import article, NOW


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(':memory:')
        self.addCleanup(self.store.close)
        self.store.bind_owner(123)
        self.items = [replace(article(n, 'ai'), source='GitHub', summary='An AI tool for Windows')
                      for n in range(8)]
        self.store.add_articles(self.items)
        self.telegram = FakeTelegram()

    def command(self, text, user=123, chat=123, kind='private'):
        handle_update({'message': message(text, user, chat, kind)}, self.store, self.telegram, 123)

    def test_owner_settings_persist_validate_and_reset_without_changing_other_state(self):
        self.store.vote(self.items[0].id, 1)
        before=self.store.profile()
        self.command('/filter topics ai,automation')
        self.command('/filter sources github')
        self.command('/filter platforms windows,web')
        self.assertEqual(load_filters(self.store)['platforms'], ['web','windows'])
        self.command('/filters')
        self.assertIn('github', self.telegram.calls[-1][1]['text'])
        saved=self.store.get_meta('private_filters_v1')
        self.command('/filter sources reddit')
        self.assertEqual(saved, self.store.get_meta('private_filters_v1'))
        self.command('/filter reset')
        self.assertTrue(all(not values for values in load_filters(self.store).values()))
        self.assertEqual(self.store.profile(), before)
        self.assertEqual(self.store.seen(), set())

    def test_guests_and_forged_chats_cannot_read_or_change_settings(self):
        before=list(self.store.db.iterdump())
        for text in ('/filters','/filter reset','/filter topics ai'):
            for user,chat,kind in ((999,999,'private'),(123,-1,'group'),(999,123,'private')):
                self.command(text,user,chat,kind)
        self.assertEqual(self.telegram.calls, [])
        self.assertEqual(before, list(self.store.db.iterdump()))

    def test_combined_categories_and_platform_unknowns(self):
        filter_reply('/filter topics ai',self.store)
        filter_reply('/filter sources github',self.store)
        filter_reply('/filter platforms windows',self.store)
        pool=self.items+[replace(article(80,'mobile'),source='GitHub',summary='Windows app'),
                         replace(article(81,'ai'),source='Show HN',summary='Windows app'),
                         replace(article(82,'ai'),source='GitHub',summary='A local tool')]
        self.assertEqual(filter_items(pool,load_filters(self.store)),self.items)

    def test_restrictive_filters_stop_before_reserving_and_public_feed_ignores_them(self):
        filter_reply('/filter platforms ios',self.store)
        with self.assertRaises(ValueError):
            deliver_digest(self.store,self.telegram,123,NOW,pause=lambda _:None)
        self.assertEqual(self.store.seen(),set())
        self.assertEqual(self.telegram.calls,[])
        with closing(Store(':memory:')) as public:
            public.add_articles(self.items)
            public.set_meta('private_filters_v1','broken')
            self.assertEqual(deliver_digest(public,ChannelTelegram(),123,NOW,
                             channel_id=CHANNEL,pause=lambda _:None),5)

    def test_queued_plan_is_not_replaced_after_filter_change(self):
        self.store.plan('2026-12-07',[(item,'Matched') for item in self.items[:5]])
        filter_reply('/filter platforms ios',self.store)
        self.assertEqual(deliver_digest(self.store,self.telegram,123,NOW,pause=lambda _:None),5)
        self.store.vote(self.items[0].id,1)
        self.store.set_bookmark(self.items[0].id,True)
        before=list(self.store.db.execute('SELECT * FROM deliveries'))
        filter_reply('/filter reset',self.store)
        self.assertTrue(self.store.profile())
        self.assertEqual(self.store.saved_articles()[0].id,self.items[0].id)
        self.assertEqual(before,list(self.store.db.execute('SELECT * FROM deliveries')))

    def test_delivery_respects_active_filters_including_discovery_slots(self):
        unwanted=replace(article(80,'hardware'),source='Show HN',summary='A Linux tool')
        self.store.add_articles([unwanted])
        filter_reply('/filter topics AI',self.store)
        filter_reply('/filter sources github',self.store)
        filter_reply('/filter platforms windows',self.store)
        self.assertEqual(deliver_digest(self.store,self.telegram,123,NOW,pause=lambda _:None),5)
        self.assertNotIn(unwanted.id,self.store.seen())
        filter_reply('/filter platforms ALL',self.store)
        self.assertEqual(load_filters(self.store)['platforms'],[])

    def test_reopen_corruption_and_explicit_reset(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'private.sqlite3'
            with closing(Store(path)) as store:
                filter_reply('/filter sources show-hn',store)
            with closing(Store(path)) as store:
                self.assertEqual(load_filters(store)['sources'],['show-hn'])
                store.set_meta('private_filters_v1','{"version":99}')
                with self.assertRaises(ValueError):
                    filter_reply('/filter topics ai',store)
                self.assertIn('99',store.get_meta('private_filters_v1'))
                store.set_meta('private_filters_v1','[' * 1000 + ']' * 1000)
                with self.assertRaises(ValueError):
                    load_filters(store)
                filter_reply('/filter reset',store)
                self.assertEqual(load_filters(store)['sources'],[])

    def test_private_cli_preview_uses_settings_and_never_relaxes_filters(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'private.sqlite3'
            with closing(Store(path)) as store:
                filter_reply('/filter platforms ios',store)
            with patch('techscout.__main__.collect',return_value=self.items), \
                 patch('sys.stderr',new_callable=io.StringIO),redirect_stdout(io.StringIO()):
                self.assertEqual(main(['--db',str(path),'preview']),1)
