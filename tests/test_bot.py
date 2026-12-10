import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from techscout.bot import Telegram, deliver_digest, handle_update, keyboard, listen, render_card
from techscout.model import Article
from techscout.network import RemoteError
from techscout.ranking import select_digest
from techscout.store import Store
from test_selection import article, NOW


class FakeTelegram:
    def __init__(self, fail_at=None, definite=False):
        self.calls = []
        self.fail_at = fail_at
        self.definite = definite

    def call(self, method, **payload):
        self.calls.append((method, payload))
        if method == "sendMessage":
            count = sum(method == "sendMessage" for method, _ in self.calls)
            if count == self.fail_at:
                raise RemoteError("Simulated send failure", definite=self.definite)
            return {"message_id": 100 + count}
        return True


def callback(item_id, *, user=123, chat=123, message=101, value="1"):
    return {"update_id": 7, "callback_query": {
        "id": "callback-id", "from": {"id": user}, "data": f"vote:{item_id}:{value}",
        "message": {"message_id": message, "chat": {"id": chat, "type": "private"}},
    }}


class BotTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.store.bind_owner(123)
        self.items = [article(1), article(2, "ai"), article(3, "mobile"),
                      article(4, "hardware"), article(5, "security"), article(6)]
        self.store.add_articles(self.items)
        self.telegram = FakeTelegram()

    def send(self):
        return deliver_digest(self.store, self.telegram, 123, NOW, pause=lambda _: None)

    def test_digest_has_five_cards_buttons_and_no_second_delivery(self):
        self.assertEqual(self.send(), 5)
        self.assertEqual(self.send(), 0)
        sends = [payload for method, payload in self.telegram.calls if method == "sendMessage"]
        self.assertEqual(len(sends), 5)
        self.assertEqual(sum(row["kind"] == "Discovery" for row in self.store.deliveries("2026-12-07")), 2)
        self.assertTrue(all("· Discovery" not in card["text"] and "1/5" not in card["text"] for card in sends))
        for card in sends:
            buttons = card["reply_markup"]["inline_keyboard"][0]
            self.assertEqual([button["text"] for button in buttons],
                             ["👍 Like", "😐 Neutral", "👎 Dislike"])
            self.assertEqual([button["callback_data"].rsplit(":", 1)[1] for button in buttons],
                             ["1", "0", "-1"])
        self.assertTrue(all(row["state"] == "sent" for row in self.store.deliveries("2026-12-07")))

    def test_only_owner_and_original_message_can_change_votes(self):
        self.send()
        row = self.store.deliveries("2026-12-07")[0]
        item_id = row["article_id"]
        for update in (callback(item_id, user=999), callback(item_id, chat=-123),
                       callback(item_id, message=999), callback(item_id, value="5")):
            handle_update(update, self.store, self.telegram, 123)
        self.assertEqual(self.store.profile(), {})
        handle_update(callback(item_id), self.store, self.telegram, 123)
        positive = self.store.profile()
        handle_update(callback(item_id), self.store, self.telegram, 123)
        self.assertEqual(positive, self.store.profile())
        handle_update(callback(item_id, value="-1"), self.store, self.telegram, 123)
        self.assertLess(self.store.profile()["word:react"], 0)

    def test_uncertain_send_stops_and_does_not_repeat_after_restart(self):
        self.telegram = FakeTelegram(fail_at=2)
        with self.assertRaises(RemoteError):
            self.send()
        rows = self.store.deliveries("2026-12-07")
        self.assertEqual([row["state"] for row in rows],
                         ["sent", "uncertain", "queued", "queued", "queued"])
        self.telegram = FakeTelegram()
        with self.assertRaisesRegex(ValueError, "uncertain"):
            self.send()
        self.assertEqual(self.telegram.calls, [])

    def test_neutral_clears_previous_vote_without_allowing_redelivery(self):
        self.send()
        item_id = self.store.deliveries("2026-12-07")[0]["article_id"]
        seen = self.store.seen()
        for previous in ("1", "-1"):
            with self.subTest(previous=previous):
                handle_update(callback(item_id, value=previous), self.store, self.telegram, 123)
                self.assertTrue(self.store.profile())
                handle_update(callback(item_id, value="0"), self.store, self.telegram, 123)
                self.assertEqual(self.store.profile(), {})
                method, payload = self.telegram.calls[-1]
                self.assertEqual(method, "answerCallbackQuery")
                self.assertIn("neutral", payload["text"].lower())
                handle_update(callback(item_id, value="0"), self.store, self.telegram, 123)
                self.assertEqual(self.store.profile(), {})
        self.assertEqual(self.store.seen(), seen)
        self.assertEqual(self.send(), 0)
        handle_update(callback(item_id, value="1"), self.store, self.telegram, 123)
        self.assertTrue(self.store.profile())

    def test_neutral_cannot_clear_a_vote_from_another_user_or_message(self):
        self.send()
        item_id = self.store.deliveries("2026-12-07")[0]["article_id"]
        handle_update(callback(item_id), self.store, self.telegram, 123)
        before = self.store.profile()
        for update in (callback(item_id, value="0", user=999),
                       callback(item_id, value="0", chat=-123),
                       callback(item_id, value="0", message=999),
                       callback(item_id, value="00")):
            handle_update(update, self.store, self.telegram, 123)
            self.assertEqual(self.store.profile(), before)

    def test_neutral_reset_survives_reopen_of_existing_database(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.sqlite3"
            store = Store(path)
            try:
                store.add_articles(self.items)
                deliver_digest(store, FakeTelegram(), 123, NOW, pause=lambda _: None)
                item_id = store.deliveries("2026-12-07")[0]["article_id"]
                store.vote(item_id, -1)
                store.vote(item_id, 0)
            finally:
                store.close()
            store = Store(path)
            try:
                self.assertEqual(store.profile(), {})
                self.assertIn(item_id, store.seen())
                self.assertEqual(deliver_digest(store, FakeTelegram(), 123, NOW), 0)
            finally:
                store.close()

    def test_explicit_rejection_can_be_retried_without_repeating_successes(self):
        self.telegram = FakeTelegram(fail_at=2, definite=True)
        with self.assertRaises(RemoteError):
            self.send()
        self.telegram = FakeTelegram()
        self.assertEqual(self.send(), 4)

    def test_manual_resolution_only_changes_uncertain_delivery(self):
        self.telegram = FakeTelegram(fail_at=2)
        with self.assertRaises(RemoteError):
            self.send()
        with self.assertRaises(ValueError):
            self.store.resolve("2026-12-07", 1, "retry")
        self.store.resolve("2026-12-07", 2, "skip")
        self.telegram = FakeTelegram()
        self.assertEqual(self.send(), 3)

    def test_html_is_escaped_and_old_item_does_not_look_new(self):
        item = Article("<bad> & website", "https://example.com/a?x=1&y=2",
                       "<script>alert(1)</script>", "GitHub",
                       datetime(2020, 1, 1, tzinfo=timezone.utc), ("websites",), ("web",))
        text = render_card(item, NOW)
        self.assertIn("&lt;bad&gt;", text)
        self.assertIn("2020-01-01", text)
        self.assertIn("Older gem", text)
        self.assertNotIn("<script>", text)

    def test_telegram_errors_never_include_token(self):
        token = "123456:" + "x" * 35
        with patch("techscout.bot.request", return_value=b'{"ok":false,"description":"bad"}'):
            with self.assertRaises(RemoteError) as caught:
                Telegram(token).call("getMe")
        self.assertNotIn(token, str(caught.exception))

    def test_existing_card_buttons_can_be_refreshed_without_resending_text(self):
        markup = keyboard(self.items[0].id)
        with patch("techscout.bot.request", return_value=b'{"ok":true,"result":true}') as request:
            self.assertTrue(Telegram("123456:" + "x" * 35).call(
                "editMessageReplyMarkup", chat_id=123, message_id=101, reply_markup=markup))
        payload = request.call_args.kwargs["payload"]
        self.assertEqual(payload, {"chat_id": 123, "message_id": 101, "reply_markup": markup})

    @patch.dict("os.environ", {"TECHSCOUT_CHANNEL": ""})
    def test_start_replies_only_to_owner_in_private_chat(self):
        for user, chat, kind in ((999, 999, "private"), (123, -1, "group")):
            handle_update({"message": {"from": {"id": user}, "chat": {"id": chat, "type": kind},
                                       "text": "/start"}}, self.store, self.telegram, 123)
        self.assertEqual(self.telegram.calls, [])
        handle_update({"message": {"from": {"id": 123}, "chat": {"id": 123, "type": "private"},
                                   "text": "/start"}}, self.store, self.telegram, 123)
        self.assertEqual(len(self.telegram.calls), 1)

    def test_plan_and_votes_survive_database_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.sqlite3"
            store = Store(path)
            store.bind_owner(123)
            store.add_articles(self.items)
            deliver_digest(store, FakeTelegram(), 123, NOW, pause=lambda _: None)
            item_id = store.deliveries("2026-12-07")[0]["article_id"]
            store.vote(item_id, 1)
            store.set_meta("offset", 99)
            store.close()
            store = Store(path)
            try:
                self.assertEqual(deliver_digest(store, FakeTelegram(), 123, NOW), 0)
                self.assertTrue(store.profile())
                self.assertEqual(store.get_meta("offset"), "99")
            finally:
                store.close()

    def test_listener_saves_cursor_after_processing_and_ignores_old_updates(self):
        self.send()
        row = self.store.deliveries("2026-12-07")[0]
        good = callback(row["article_id"])
        bad = callback(row["article_id"], value="-1")
        bad["update_id"] = 6
        replies = [{"url": ""}, [good, bad], KeyboardInterrupt()]

        def fake_call(method, **payload):
            if method == "answerCallbackQuery":
                return True
            reply = replies.pop(0)
            if isinstance(reply, BaseException):
                raise reply
            return reply

        with patch.object(self.telegram, "call", side_effect=fake_call), redirect_stdout(io.StringIO()):
            with self.assertRaises(KeyboardInterrupt):
                listen(self.store, self.telegram, 123)
        self.assertEqual(self.store.get_meta("offset"), "8")
        self.assertGreater(self.store.profile()["word:react"], 0)

    def test_failed_vote_ack_does_not_advance_cursor_or_multiply_vote(self):
        self.send()
        row = self.store.deliveries("2026-12-07")[0]
        update = callback(row["article_id"])
        replies = [{"url": ""}, [update], KeyboardInterrupt()]

        def fake_call(method, **payload):
            if method == "answerCallbackQuery":
                raise RemoteError("Temporary ack failure")
            reply = replies.pop(0)
            if isinstance(reply, BaseException):
                raise reply
            return reply

        with patch.object(self.telegram, "call", side_effect=fake_call), \
             patch("techscout.bot.time.sleep"), redirect_stdout(io.StringIO()):
            with self.assertRaises(KeyboardInterrupt):
                listen(self.store, self.telegram, 123)
        self.assertIsNone(self.store.get_meta("offset"))
        before = self.store.profile()
        handle_update(update, self.store, FakeTelegram(), 123)
        self.assertEqual(self.store.profile(), before)


if __name__ == "__main__":
    unittest.main()
