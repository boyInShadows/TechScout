import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.archive import archive_text
from techscout.bot import handle_update
from techscout.store import Store
from test_bot import FakeTelegram
from test_controls import message
from test_selection import article


class ArchiveSearchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.public = Path(folder.name) / 'channel.sqlite3'
        self.items = [replace(article(n), source='GitHub',
                              title=f'Useful AI project {n}', details='Automates local diagrams')
                      for n in range(8)]
        with closing(Store(self.public)) as store:
            store.bind_channel(-1001234567890)
            store.add_articles(self.items)
            store.plan('2026-12-10', [(x, 'Matched') for x in self.items])
            for slot in range(1, 7):
                store.finish('2026-12-10', slot, 'sent', 100 + slot)
            store.finish('2026-12-10', 7, 'uncertain')
            store.finish('2026-12-10', 8, 'sent')

    def test_latest_orders_newest_first_and_excludes_unconfirmed_rows(self):
        text = archive_text(self.public, latest=True, limit=5)
        self.assertIn('latest', text.lower())
        self.assertLess(text.index('/106'), text.index('/105'))
        self.assertNotIn('/101', text)
        self.assertNotIn(self.items[6].title, text)
        self.assertNotIn(self.items[7].title, text)

    def test_search_is_literal_case_insensitive_all_words_and_read_only(self):
        before = self.public.read_bytes()
        text = archive_text(self.public, query='AI local DIAGRAMS', limit=5)
        self.assertIn('https://t.me/c/1234567890/106', text)
        self.assertIn('Showing 5', text)
        for query in ('% _', "' OR 1=1 --", 'AI impossible'):
            self.assertIn('No confirmed channel posts', archive_text(self.public, query=query))
        self.assertEqual(self.public.read_bytes(), before)

    def test_query_limits_empty_history_and_private_database_rejection(self):
        for query in ('', ' ', 'x' * 81, 'a b c d e f g h i', 'hello\x00world'):
            with self.assertRaises(ValueError):
                archive_text(self.public, query=query)
        missing = self.public.parent / 'absent.sqlite3'
        self.assertIn('No confirmed channel posts', archive_text(missing, latest=True))
        self.assertFalse(missing.exists())
        private = self.public.parent / 'private.sqlite3'
        with closing(Store(private)):
            pass
        with self.assertRaises(ValueError):
            archive_text(private, query='AI')

    def test_public_chat_search_and_latest_use_explicit_channel_path_not_private_data(self):
        with closing(Store(':memory:')) as private:
            private.add_articles([article(99)])
            private.vote(article(99).id, 1)
            before = list(private.db.iterdump())
            telegram = FakeTelegram()
            with patch.dict('os.environ', {'TECHSCOUT_CHANNEL_DB': 'unused.sqlite3'}):
                for text in ('/latest', '/search local diagrams', '/search', '/latest extra'):
                    handle_update({'message': message(text, 999, 999)}, private, telegram, 123,
                                  channel_db=self.public)
            self.assertEqual(len(telegram.calls), 4)
            self.assertIn('/106', telegram.calls[0][1]['text'])
            self.assertIn('/106', telegram.calls[1][1]['text'])
            self.assertIn('/search', telegram.calls[2][1]['text'])
            self.assertIn('/latest', telegram.calls[3][1]['text'])
            self.assertEqual(before, list(private.db.iterdump()))

    def test_offline_cli_search_and_unicode_output_budget(self):
        with patch.dict('os.environ', {}, clear=True), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(['--channel-db', str(self.public), 'archive-preview',
                                   '--search', 'local diagrams', '--latest', '--limit', '5']), 0)
        self.assertIn('/106', out.getvalue())
        with closing(Store(self.public)) as store:
            store.add_articles([replace(item, title='🧠' * 290, details='AI diagrams')
                                for item in self.items])
        self.assertLessEqual(len(archive_text(self.public, query='AI', limit=5).encode('utf-16-le')) // 2, 4096)
