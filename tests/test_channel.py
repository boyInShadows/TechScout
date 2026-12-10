import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import deliver_digest, handle_update, listen
from techscout.network import RemoteError
from techscout.store import Store
from test_bot import FakeTelegram, callback
from test_selection import NOW, article


CHANNEL = -1001234567890
TOKEN = "123456:" + "x" * 35


class ChannelTelegram(FakeTelegram):
    def call(self, method, **payload):
        if method in {"getMe", "getChat", "getChatMember"}:
            self.calls.append((method, payload))
            return {"getMe": {"id": 987, "is_bot": True},
                    "getChat": {"id": CHANNEL, "type": "channel", "username": "techScoutt"},
                    "getChatMember": {"status": "administrator", "user": {"id": 987},
                                      "can_post_messages": True}}[method]
        result = super().call(method, **payload)
        if method == "sendMessage":
            result["chat"] = {"id": payload["chat_id"], "type": "channel"}
        return result


class ChannelTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.items = [article(1), article(2, "ai"), article(3, "mobile"),
                      article(4, "hardware"), article(5, "security"), article(6)]
        self.store.add_articles(self.items)
        self.telegram = ChannelTelegram()

    def send(self):
        return deliver_digest(self.store, self.telegram, 123, NOW,
                              channel_id=CHANNEL, pause=lambda _: None)

    def test_public_cards_have_core_labels_and_no_private_vote_buttons(self):
        self.assertEqual(self.send(), 5)
        cards = [p for method, p in self.telegram.calls if method == "sendMessage"]
        self.assertTrue(all(p["chat_id"] == CHANNEL for p in cards))
        self.assertTrue(all("reply_markup" not in p for p in cards))
        self.assertEqual(sum(row["kind"] == "Matched" for row in self.store.deliveries("2026-12-07")), 3)
        self.assertEqual(sum(row["kind"] == "Discovery" for row in self.store.deliveries("2026-12-07")), 2)
        self.assertTrue(all("· Core" not in p["text"] and "· Discovery" not in p["text"] for p in cards))
        self.assertEqual(self.send(), 0)

    def test_private_preferences_and_history_are_independent(self):
        with closing(Store(":memory:")) as private:
            private.add_articles(self.items)
            private.vote(self.items[0].id, -1)
            before = private.profile()
            self.send()
            self.assertEqual(private.seen(), set())
            self.assertEqual(private.profile(), before)
            self.assertEqual(self.store.profile(), {})
            self.assertEqual(deliver_digest(private, FakeTelegram(), 123, NOW,
                                            pause=lambda _: None), 5)

    def test_private_state_cannot_be_repurposed_as_channel_state(self):
        self.store.vote(self.items[0].id, 1)
        before = self.store.profile()
        with self.assertRaises(ValueError):
            self.send()
        self.assertEqual(self.store.profile(), before)
        self.assertEqual(self.telegram.calls, [])

    def test_channel_binding_rejects_another_destination_and_private_listener(self):
        self.send()
        with self.assertRaises(ValueError):
            self.store.bind_channel(CHANNEL - 1)
        with self.assertRaises(ValueError):
            deliver_digest(self.store, self.telegram, 123, NOW)
        with self.assertRaises(ValueError):
            listen(self.store, self.telegram, 123)
        with self.assertRaises(ValueError):
            self.store.vote(self.items[0].id, 1)
        row = self.store.deliveries("2026-12-07")[0]
        handle_update(callback(row["article_id"]), self.store, self.telegram, 123)
        self.assertEqual(self.store.profile(), {})

    def test_uncertain_public_send_stops_without_a_duplicate_retry(self):
        self.telegram = ChannelTelegram(fail_at=2)
        with self.assertRaises(RemoteError):
            self.send()
        self.telegram = ChannelTelegram()
        with self.assertRaisesRegex(ValueError, "uncertain"):
            self.send()
        self.assertEqual(self.telegram.calls, [])

    def test_wrong_response_destination_is_uncertain(self):
        with patch.object(self.telegram, "call", return_value={
                "message_id": 101, "chat": {"id": CHANNEL - 1, "type": "channel"}}):
            with self.assertRaises(RemoteError):
                self.send()
        self.assertEqual(self.store.deliveries("2026-12-07")[0]["state"], "uncertain")

    def test_channel_binding_and_no_repeat_survive_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            with closing(Store(path)) as store:
                store.add_articles(self.items)
                deliver_digest(store, self.telegram, 123, NOW, channel_id=CHANNEL,
                               pause=lambda _: None)
            with closing(Store(path)) as store:
                self.assertEqual(store.get_meta("channel_id"), str(CHANNEL))
                self.assertEqual(deliver_digest(store, self.telegram, 123, NOW,
                                                channel_id=CHANNEL), 0)

    def test_permission_check_rejects_wrong_chat_or_revoked_posting_rights(self):
        from techscout.channel import check_channel
        for reply in ({"id": CHANNEL, "type": "supergroup"},
                      {"id": True, "type": "channel"}):
            with self.subTest(reply=reply):
                with patch.object(self.telegram, "call", side_effect=[
                        {"id": 987, "is_bot": True}, reply]):
                    with self.assertRaises(ValueError):
                        check_channel(self.telegram, "@techScoutt")
        for member in ({"status": "member", "user": {"id": 987}},
                       {"status": "administrator", "user": {"id": 987}, "can_post_messages": False},
                       {"status": "administrator", "user": {"id": 998}, "can_post_messages": True}):
            with self.subTest(member=member):
                with patch.object(self.telegram, "call", side_effect=[
                        {"id": 987, "is_bot": True},
                        {"id": CHANNEL, "type": "channel"}, member]):
                    with self.assertRaises(ValueError):
                        check_channel(self.telegram, "@techScoutt")

    def test_channel_check_is_read_only_and_confirms_permissions(self):
        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt",
                                       "TECHSCOUT_OWNER_ID": "123", "TELEGRAM_BOT_TOKEN": TOKEN}), \
             patch("techscout.__main__.Telegram", return_value=self.telegram), \
             patch("techscout.channel.Store", side_effect=AssertionError("No DB in check")), \
             redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["channel-check"]), 0)
        self.assertIn("Posting allowed", output.getvalue())
        self.assertFalse(any(m == "sendMessage" for m, _ in self.telegram.calls))

    def test_channel_preview_needs_no_token_and_reserves_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt"}, clear=True), \
                 patch("techscout.channel.collect", return_value=self.items), \
                 patch("techscout.bot.request", side_effect=AssertionError("No Telegram calls")), \
                 redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--channel-db", str(path), "channel-preview"]), 0)
            self.assertIn("What it does:", output.getvalue())
            self.assertNotIn("1/5", output.getvalue())
            self.assertIn("nothing sent", output.getvalue())
            with closing(Store(path)) as store:
                self.assertEqual(store.seen(), set())
                with self.assertRaises(ValueError):
                    store.vote(self.items[0].id, 1)

    def test_channel_cli_publishes_once_without_touching_private_database(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            private = Path(folder) / "private.sqlite3"
            args = ["--db", str(private), "--channel-db", str(path), "channel-digest"]
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt",
                                           "TECHSCOUT_OWNER_ID": "123", "TELEGRAM_BOT_TOKEN": TOKEN}), \
                 patch("techscout.__main__.Telegram", return_value=self.telegram), \
                 patch("techscout.channel.collect", return_value=self.items), \
                 patch("techscout.channel.deliver_digest", side_effect=lambda *a, **kw:
                       deliver_digest(*a, **kw, pause=lambda _: None)), redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
                self.assertEqual(main(args), 0)
            self.assertFalse(private.exists())
            self.assertEqual(sum(m == "sendMessage" for m, _ in self.telegram.calls), 5)

    def test_channel_commands_reject_the_private_database_path(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "private.sqlite3")
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt"}), \
                 patch("sys.stderr", new_callable=io.StringIO), redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--db", path, "--channel-db", path, "channel-preview"]), 1)
            self.assertFalse(Path(path).exists())

    def test_denied_posting_permission_stops_before_creating_database(self):
        original_call = self.telegram.call

        def denied(method, **payload):
            result = original_call(method, **payload)
            if method == "getChatMember":
                result["can_post_messages"] = False
            return result

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt",
                                           "TECHSCOUT_OWNER_ID": "123", "TELEGRAM_BOT_TOKEN": TOKEN}), \
                 patch("techscout.__main__.Telegram", return_value=self.telegram), \
                 patch.object(self.telegram, "call", side_effect=denied), \
                 patch("techscout.channel.collect", side_effect=AssertionError("No collection")), \
                 patch("sys.stderr", new_callable=io.StringIO), redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--channel-db", str(path), "channel-digest"]), 1)
            self.assertFalse(path.exists())

    def test_invalid_channel_config_is_rejected_before_collection(self):
        from techscout.channel import channel_target
        for value in ("", "https://t.me/techScoutt", "123", "@bad name", "0", "-0"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                channel_target(value)
        self.assertEqual(channel_target("@techScoutt"), "@techScoutt")
        self.assertEqual(channel_target(str(CHANNEL)), CHANNEL)
