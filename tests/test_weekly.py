import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import handle_update
from techscout.weekly import weekly_text
from techscout.store import Store
from test_selection import article, NOW
from test_controls import message
from test_bot import FakeTelegram


class WeeklyTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/'public.sqlite3'
        self.items=[replace(article(n),source='GitHub') for n in range(8)]
        with closing(Store(self.path)) as store:
            store.bind_channel(-1001234567890)
            store.add_articles(self.items)
            store.plan('2026-12-07',[(item,'Matched') for item in self.items])
            for slot in range(1,7): store.finish('2026-12-07',slot,'sent',100+slot)
            store.finish('2026-12-07',7,'uncertain')
            store.finish('2026-12-07',8,'sent')

    def test_preview_is_read_only_bounded_and_only_confirmed_public_posts(self):
        before=self.path.read_bytes()
        text=weekly_text(self.path,now=NOW)
        self.assertIn('Weekly best-of',text)
        self.assertIn('/106',text)
        self.assertNotIn('/101',text)
        self.assertNotIn(self.items[6].title,text)
        self.assertIn('not posted',text)
        self.assertEqual(self.path.read_bytes(),before)

    def test_owner_selection_preserves_order_and_rejects_unavailable_or_old_items(self):
        text=weekly_text(self.path,[self.items[0].id,self.items[1].id],now=NOW)
        self.assertLess(text.index('/101'),text.index('/102'))
        with self.assertRaises(ValueError): weekly_text(self.path,[self.items[6].id],now=NOW)
        with self.assertRaises(ValueError): weekly_text(self.path,['invalid'],now=NOW)
        with self.assertRaises(ValueError): weekly_text(self.path,[item.id for item in self.items[:6]],now=NOW)
        with patch('techscout.weekly.tehran_day',return_value='2026-12-14'):
            self.assertIn('No confirmed',weekly_text(self.path))

    def test_private_history_rejected_and_missing_file_never_created(self):
        private=self.path.parent/'private.sqlite3'
        self.assertIn('No confirmed',weekly_text(private,now=NOW))
        self.assertFalse(private.exists())
        with closing(Store(private)): pass
        with self.assertRaises(ValueError): weekly_text(private,now=NOW)

    def test_owner_chat_and_offline_cli_do_not_publish_or_expose_private_votes(self):
        with closing(Store(':memory:')) as private:
            private.add_articles([article(90)])
            private.vote(article(90).id,-1)
            before=list(private.db.iterdump())
            telegram=FakeTelegram()
            with patch('techscout.weekly.tehran_day',return_value='2026-12-07'):
                for user in (999,123):
                    handle_update({'message':message('/weekly',user,user)},private,telegram,123,channel_db=self.path)
                self.assertEqual(len(telegram.calls),1)
                self.assertEqual(telegram.calls[0][1]['chat_id'],123)
                self.assertEqual(before,list(private.db.iterdump()))
                with patch.dict('os.environ',{},clear=True),redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(main(['--channel-db',str(self.path),'weekly-preview']),0)
                self.assertIn('Weekly best-of',out.getvalue())

    def test_unicode_draft_fits_message_budget(self):
        with closing(Store(self.path)) as store:
            store.add_articles([replace(item,title='🧠'*290,summary='🧠'*500) for item in self.items])
        self.assertLessEqual(len(weekly_text(self.path,now=NOW).encode('utf-16-le'))//2,4096)

    def test_bad_binding_or_corrupt_public_payload_fails_before_output(self):
        with closing(Store(self.path)) as store:
            store.set_meta('channel_id','-9999999999999999999999999')
        with self.assertRaises(ValueError): weekly_text(self.path,now=NOW)
        with closing(Store(self.path)) as store,store.db:
            store.set_meta('channel_id','-1001234567890')
            store.db.execute('UPDATE articles SET payload=? WHERE id=?',('{}',self.items[0].id))
        with self.assertRaises(ValueError): weekly_text(self.path,now=NOW)
