import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from techscout.bot import Telegram, render_card
from test_selection import article, NOW


class CardLayoutTests(unittest.TestCase):
    def test_title_first_clean_sections_without_numbering_or_selection_labels(self):
        item = replace(article(1, 'ai'), title='Diagram Studio', source='GitHub',
                       details='Creates editable diagrams from a short written description.',
                       use_case='Map a small application before writing its code.')
        card = render_card(item, NOW)
        self.assertTrue(card.startswith('<b>Diagram Studio</b>\n\n'))
        for removed in ('4/5', 'Discovery', 'Matched', 'Core', 'Picked for:'):
            self.assertNotIn(removed, card)
        self.assertIn('<b>What it does:</b>', card)
        self.assertIn('<b>Use it for:</b>', card)
        self.assertIn('#AI', card)
        self.assertIn('Open project', card)

    def test_telegram_can_edit_a_known_message_without_sending_a_new_post(self):
        result={'message_id': 101, 'chat': {'id': -1001234567890, 'type': 'channel'}}
        body=json.dumps({'ok': True, 'result': result}).encode()
        with patch('techscout.bot.request', return_value=body) as request:
            actual=Telegram('123456:' + 'x' * 35).call('editMessageText', chat_id=-1001234567890,
                        message_id=101, text='<b>Diagram Studio</b>', parse_mode='HTML')
        self.assertEqual(actual, result)
        self.assertIn('/editMessageText', request.call_args.args[0])
