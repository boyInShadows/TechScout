import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import deliver_digest
from techscout.network import RemoteError
from techscout.store import Store
from test_channel import ChannelTelegram, CHANNEL, TOKEN
from test_selection import article


class CoupledDeliveryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.private = Path(folder.name) / 'private.sqlite3'
        self.public = Path(folder.name) / 'channel.sqlite3'
        self.telegram = ChannelTelegram()
        self.private_items = [article(n, 'ai') for n in range(8)]
        self.public_items = [article(n + 50, 'hardware') for n in range(8)]
        self.environment = patch.dict('os.environ', {
            'TELEGRAM_BOT_TOKEN': TOKEN, 'TECHSCOUT_OWNER_ID': '123',
            'TECHSCOUT_CHANNEL': '@techScoutt', 'TECHSCOUT_CHANNEL_WITH_DIGEST': '1'}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        for target, options in (
            ('techscout.__main__.Telegram', {'return_value': self.telegram}),
            ('techscout.__main__.collect', {'return_value': self.private_items}),
            ('techscout.channel.collect', {'return_value': self.public_items}),
            ('techscout.__main__.deliver_digest', {'side_effect': lambda *a, **kw:
                deliver_digest(*a, **kw, pause=lambda _: None)}),
            ('techscout.channel.deliver_digest', {'side_effect': lambda *a, **kw:
                deliver_digest(*a, **kw, pause=lambda _: None)})):
            patcher = patch(target, **options)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_digest(self, public=None):
        with redirect_stdout(io.StringIO()), patch('sys.stderr', new_callable=io.StringIO):
            return main(['--db', str(self.private), '--channel-db', str(public or self.public), 'digest'])

    def sent(self, destination):
        return [payload for method, payload in self.telegram.calls
                if method == 'sendMessage' and payload['chat_id'] == destination]

    def test_digest_sends_two_independent_batches_and_rerun_sends_neither(self):
        self.assertEqual(self.run_digest(), 0)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(len(self.sent(CHANNEL)), 5)
        self.assertTrue(all('reply_markup' in row for row in self.sent(123)))
        self.assertTrue(all('reply_markup' not in row for row in self.sent(CHANNEL)))
        with closing(Store(self.private)) as private, closing(Store(self.public)) as public:
            self.assertFalse(private.seen() & public.seen())
            self.assertEqual(public.profile(), {})
        self.assertEqual(self.run_digest(), 0)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(len(self.sent(CHANNEL)), 5)

    def test_existing_private_batch_can_catch_up_missing_channel_without_repeating_private(self):
        with patch.dict('os.environ', {'TECHSCOUT_CHANNEL_WITH_DIGEST': '0'}):
            self.assertEqual(self.run_digest(), 0)
        self.assertFalse(self.public.exists())
        self.assertEqual(self.run_digest(), 0)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(len(self.sent(CHANNEL)), 5)

    def test_channel_pause_keeps_private_delivery_and_can_resume_without_duplicates(self):
        with closing(Store(self.public)) as public:
            public.bind_channel(CHANNEL)
            public.set_meta('publishing_paused', '1')
        self.assertEqual(self.run_digest(), 1)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(self.sent(CHANNEL), [])
        with closing(Store(self.public)) as public:
            public.set_meta('publishing_paused', '0')
        self.assertEqual(self.run_digest(), 0)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(len(self.sent(CHANNEL)), 5)

    def test_uncertain_channel_send_does_not_repeat_private_or_blindly_retry_channel(self):
        original = self.telegram.call

        def timeout(method, **payload):
            if method == 'sendMessage' and payload['chat_id'] == CHANNEL:
                raise RemoteError('Timeout')
            return original(method, **payload)

        with patch.object(self.telegram, 'call', side_effect=timeout):
            self.assertEqual(self.run_digest(), 1)
        self.assertEqual(self.run_digest(), 1)
        self.assertEqual(len(self.sent(123)), 5)
        self.assertEqual(self.sent(CHANNEL), [])

    def test_bad_flag_and_shared_paths_reject_before_private_send(self):
        with patch.dict('os.environ', {'TECHSCOUT_CHANNEL_WITH_DIGEST': 'maybe'}):
            self.assertEqual(self.run_digest(), 1)
        self.assertEqual(self.run_digest(self.private), 1)
        with redirect_stdout(io.StringIO()), patch('sys.stderr', new_callable=io.StringIO):
            self.assertEqual(main(['--db', str(self.private), '--channel-db', '', 'digest']), 1)
        self.assertEqual(self.telegram.calls, [])
        self.assertFalse(self.private.exists())

    def test_preview_never_calls_public_stage_even_when_coupling_enabled(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(['--db', str(self.private), '--channel-db', str(self.public), 'preview']), 0)
        self.assertEqual(self.telegram.calls, [])
        self.assertFalse(self.public.exists())
