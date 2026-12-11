import io
import unittest
from contextlib import closing, redirect_stdout
from unittest.mock import patch

from techscout.bot import Telegram, listen
from techscout.network import RemoteError
from techscout.store import Store
from techscout.filters import filter_reply
from urllib.error import HTTPError
from techscout.network import request
from test_bot import FakeTelegram


class ConflictTests(unittest.TestCase):
    def test_http_status_is_preserved_without_reading_or_echoing_response(self):
        error=HTTPError('https://api.telegram.org/botSECRET/getUpdates',409,'Conflict',{},io.BytesIO(b'SECRET'))
        with patch('techscout.network.build_opener') as opener:
            opener.return_value.open.side_effect=error
            with self.assertRaises(RemoteError) as caught: request('https://api.telegram.org/getUpdates')
        self.assertEqual(caught.exception.status_code,409)
        self.assertNotIn('SECRET',str(caught.exception))

    def test_conflict_stops_polling_without_retry_or_cursor_advance(self):
        with closing(Store(':memory:')) as store:
            telegram=FakeTelegram()
            with patch.object(telegram,'call',side_effect=[{'url':''},
                       RemoteError('Conflict',status_code=409)]), \
                 patch('techscout.bot.time.sleep') as sleep, redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError,'another listener'):
                    listen(store,telegram,123)
            sleep.assert_not_called()
            self.assertIsNone(store.get_meta('offset'))

    def test_body_error_status_is_preserved_without_description_or_token(self):
        with patch('techscout.bot.request',return_value=b'{"ok":false,"error_code":409,"description":"SECRET"}'):
            with self.assertRaises(RemoteError) as caught:
                Telegram('123456:'+'x'*35).call('getUpdates')
        self.assertEqual(caught.exception.status_code,409)
        self.assertNotIn('SECRET',str(caught.exception))

    def test_filter_changes_and_reset_have_distinct_short_acknowledgements(self):
        with closing(Store(':memory:')) as store:
            self.assertIn('Saved private topics: ai',filter_reply('/filter topics ai',store))
            self.assertNotIn('Available:',filter_reply('/filters',store))
            self.assertIn('Filters reset',filter_reply('/filter reset',store))
            self.assertIn('Available:',filter_reply('/filter help',store))
            self.assertIn('Available:',filter_reply('/filter@TechScoutBot help',store))
