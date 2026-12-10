import json
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.bot import deliver_digest, handle_update, keyboard
from techscout.store import Store
from test_bot import FakeTelegram, callback
from test_controls import message
from test_selection import article, NOW


class BookmarkTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(':memory:')
        self.addCleanup(self.store.close)
        self.store.bind_owner(123)
        self.items = [article(n) for n in range(7)]
        self.store.add_articles(self.items)
        self.telegram = FakeTelegram()
        deliver_digest(self.store, self.telegram, 123, NOW, pause=lambda _: None)
        self.row = self.store.deliveries('2026-12-07')[0]
        self.item_id = self.row['article_id']
        self.telegram.calls.clear()

    def command(self, text, *, reply=None, user=123):
        msg = message(text, user, user)
        if reply is not None:
            msg['reply_to_message'] = {'message_id': reply}
        handle_update({'message': msg}, self.store, self.telegram, 123)

    def save(self, **kwargs):
        update = callback(self.item_id, message=self.row['message_id'], **kwargs)
        update['callback_query']['data'] = 'save:' + self.item_id
        handle_update(update, self.store, self.telegram, 123)

    def test_save_button_and_idempotent_save_leave_votes_and_history_unchanged(self):
        self.assertEqual(keyboard(self.item_id)['inline_keyboard'][1][0]['text'], '🔖 Save')
        self.store.vote(self.item_id, 1)
        before_votes = self.store.profile()
        before_history = self.store.deliveries('2026-12-07')
        self.save()
        self.save()
        self.assertEqual([item.id for item in self.store.saved_articles()], [self.item_id])
        self.assertEqual(self.store.profile(), before_votes)
        self.assertEqual(self.store.deliveries('2026-12-07'), before_history)
        self.assertEqual(self.telegram.calls[-1][0], 'answerCallbackQuery')
        self.assertIn('Saved', self.telegram.calls[-1][1]['text'])

    def test_guests_wrong_original_message_and_channel_state_cannot_save(self):
        for kwargs in ({'user': 999}, {'chat': -1}):
            self.save(**kwargs)
        bad = callback(self.item_id, message=9999)
        bad['callback_query']['data'] = 'save:' + self.item_id
        handle_update(bad, self.store, self.telegram, 123)
        self.command('/saved', user=999)
        self.command('/save', reply=self.row['message_id'], user=999)
        self.assertEqual(self.store.saved_articles(), [])
        self.assertEqual(self.telegram.calls, [])
        with closing(Store(':memory:')) as public:
            public.bind_channel(-1001234567890)
            with self.assertRaises(ValueError):
                public.set_bookmark(self.item_id, True)

    def test_reply_save_old_card_list_and_remove_are_owner_only(self):
        self.command('/save', reply=self.row['message_id'])
        self.command('/saved')
        text = self.telegram.calls[-1][1]['text']
        self.assertIn(self.item_id, text)
        self.assertIn('/unsave', text)
        self.command('/unsave ' + self.item_id)
        self.command('/unsave ' + self.item_id)
        self.assertEqual(self.store.saved_articles(), [])
        self.command('/save', reply=self.row['message_id'])
        self.command('/unsave', reply=self.row['message_id'])
        self.assertEqual(self.store.saved_articles(), [])

    def test_invalid_requests_and_unconfirmed_articles_fail_without_state_changes(self):
        for text, reply in (('/save', None), ('/save unknown', None), ('/saved -1', None),
                            ('/saved 101', None), ('/saved 1 extra', None), ('/save', 999)):
            self.command(text, reply=reply)
        unsent = next(item.id for item in self.items if item.id not in self.store.seen())
        with self.assertRaises(ValueError):
            self.store.set_bookmark(unsent, True)
        self.assertEqual(self.store.saved_articles(), [])
        self.assertFalse(self.store.get_meta('owner_bookmarks_v1'))

    def test_versioned_metadata_persists_and_corruption_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'private.sqlite3'
            with closing(Store(path)) as store:
                store.add_articles(self.items)
                deliver_digest(store, FakeTelegram(), 123, NOW, pause=lambda _: None)
                row = store.deliveries('2026-12-07')[0]
                store.set_bookmark(row['article_id'], True)
            with closing(Store(path)) as store:
                self.assertEqual(store.saved_articles()[0].id, row['article_id'])
                store.set_meta('owner_bookmarks_v1', '{"version":99,"ids":[]}')
                with self.assertRaises(ValueError):
                    store.set_bookmark(row['article_id'], True)
                self.assertIn('99', store.get_meta('owner_bookmarks_v1'))

    def test_saved_list_is_paginated_html_safe_and_within_telegram_budget(self):
        items = [replace(article(n), title='😀' * 290 + '<&') for n in range(12)]
        self.store.add_articles(items)
        for n, item in enumerate(items):
            with self.store.db:
                self.store.db.execute('INSERT OR IGNORE INTO deliveries VALUES (?,?,?,?,?,?)',
                                      ('2026-12-01', n + 1, item.id, 'Matched', 'sent', n + 700))
            self.store.set_bookmark(item.id, True)
        self.command('/saved')
        payload = self.telegram.calls[-1][1]
        self.assertEqual(payload['parse_mode'], 'HTML')
        self.assertIn('/saved 2', payload['text'])
        self.assertIn('&lt;&amp;', payload['text'])
        self.assertLessEqual(len(payload['text'].encode('utf-16-le')) // 2, 4096)
        self.assertIn(items[-1].id, payload['text'])
        self.command('/saved 3')
        self.assertNotIn('/saved 4', self.telegram.calls[-1][1]['text'])

    def test_collection_cap_and_malformed_records_are_preserved(self):
        ids = [f'{n:020x}' for n in range(500)]
        self.store.set_meta('owner_bookmarks_v1', json.dumps({'version': 1, 'ids': ids}))
        with self.assertRaisesRegex(ValueError, 'full'):
            self.store.set_bookmark(self.item_id, True)
        for raw in ('[]', '{"version":1,"ids":false}',
                    '{"version":1,"ids":["bad"]}', '{"version":1,"ids":[' +
                    ','.join([json.dumps(self.item_id)] * 2) + ']}'):
            self.store.set_meta('owner_bookmarks_v1', raw)
            with self.assertRaises(ValueError):
                self.store.set_bookmark(self.item_id, True)
            self.assertEqual(self.store.get_meta('owner_bookmarks_v1'), raw)
