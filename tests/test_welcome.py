import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import handle_update
from techscout.store import Store
from test_bot import FakeTelegram, callback
from test_channel import ChannelTelegram, CHANNEL, TOKEN


class WelcomeTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.store.bind_owner(123)
        self.telegram = FakeTelegram()

    def message(self, user=999, chat=999, kind="private", text="/start"):
        return {"message": {"from": {"id": user}, "chat": {"id": chat, "type": kind}, "text": text}}

    def test_guest_start_and_help_link_to_archive_without_personal_data(self):
        before = list(self.store.db.iterdump())
        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt"}):
            for command in ("/start", "/help"):
                handle_update(self.message(text=command), self.store, self.telegram, 123)
        self.assertEqual(len(self.telegram.calls), 2)
        for method, payload in self.telegram.calls:
            self.assertEqual(method, "sendMessage")
            self.assertEqual(payload["chat_id"], 999)
            self.assertIn("shared", payload["text"].lower())
            self.assertEqual(payload["reply_markup"]["inline_keyboard"],
                             [[{"text": "Browse TechScout", "url": "https://t.me/techScoutt"}]])
        self.assertEqual(list(self.store.db.iterdump()), before)

    def test_guest_cannot_trigger_other_commands_or_forged_chat(self):
        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt"}):
            for update in (self.message(chat=-1, kind="group"), self.message(chat=998),
                           self.message(user=True, chat=True), self.message(text="/publish"),
                           callback("a" * 20, user=999, chat=999)):
                handle_update(update, self.store, self.telegram, 123)
        self.assertEqual(self.telegram.calls, [])

    def test_missing_or_invalid_public_link_preserves_owner_only_behavior(self):
        for target in ("", "-100123", "@bad name", "https://evil.example"):
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": target}):
                handle_update(self.message(), self.store, self.telegram, 123)
        self.assertEqual(self.telegram.calls, [])

    def test_owner_can_preview_public_welcome_with_archive_command(self):
        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt"}):
            handle_update(self.message(user=123, chat=123, text="/archive"),
                          self.store, self.telegram, 123)
        self.assertEqual(self.telegram.calls[0][1]["chat_id"], 123)
        self.assertIn("shared", self.telegram.calls[0][1]["text"])

    def test_guide_preview_needs_no_token_database_or_network(self):
        with patch.dict("os.environ", {}, clear=True), \
             patch("techscout.__main__.Store", side_effect=AssertionError("No database")), \
             patch("techscout.bot.request", side_effect=AssertionError("No network")), \
             redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["guide-preview"]), 0)
        for text in ("Welcome to TechScout", "three core", "two discoveries", "Terms explained"):
            self.assertIn(text, output.getvalue())

    def test_pin_uses_explicit_message_and_does_not_publish_or_open_database(self):
        telegram = ChannelTelegram()
        original = telegram.call

        def replies(method, **payload):
            result = original(method, **payload)
            if method == "getChatMember":
                result["can_edit_messages"] = True
            return result

        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt", "TECHSCOUT_OWNER_ID": "123",
                                       "TELEGRAM_BOT_TOKEN": TOKEN}), \
             patch("techscout.__main__.Telegram", return_value=telegram), \
             patch.object(telegram, "call", side_effect=replies), \
             patch("techscout.channel.Store", side_effect=AssertionError("No database")), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(main(["channel-pin-guide", "77"]), 0)
        pins = [p for method, p in telegram.calls if method == "pinChatMessage"]
        self.assertEqual(pins, [{"chat_id": CHANNEL, "message_id": 77, "disable_notification": True}])
        self.assertFalse(any(method == "sendMessage" for method, _ in telegram.calls))

    def test_pin_without_edit_rights_is_rejected(self):
        with patch.dict("os.environ", {"TECHSCOUT_CHANNEL": "@techScoutt", "TECHSCOUT_OWNER_ID": "123",
                                       "TELEGRAM_BOT_TOKEN": TOKEN}), \
             patch("techscout.__main__.Telegram", return_value=ChannelTelegram()), \
             patch("sys.stderr", new_callable=io.StringIO), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["channel-pin-guide", "77"]), 1)
