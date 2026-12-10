import io
import json
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from techscout.bot import deliver_digest, handle_update
from techscout.controls import OwnerControls
from techscout.store import Store
from test_channel import ChannelTelegram, CHANNEL
from test_selection import article, NOW


def message(text, user=123, chat=123, kind="private"):
    return {"from": {"id": user}, "chat": {"id": chat, "type": kind}, "text": text}


class ControlsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.public = Path(folder.name) / "channel.sqlite3"
        self.private = Store(Path(folder.name) / "private.sqlite3")
        self.addCleanup(self.private.close)
        self.private.bind_owner(123)
        self.private.add_articles([article(99)])
        self.private.vote(article(99).id, 1)
        self.telegram = ChannelTelegram()
        self.now = NOW
        self.controls = OwnerControls(self.private, self.telegram, 123, self.public,
                                      "@techScoutt", clock=lambda: self.now)
        self.items = [replace(article(n), source="GitHub") for n in range(8)]
        self.collection = patch("techscout.controls.collect", return_value=self.items)
        self.collect = self.collection.start()
        self.addCleanup(self.collection.stop)
        self.wait = patch("techscout.bot.time.sleep")
        self.wait.start()
        self.addCleanup(self.wait.stop)
        self.env = patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "0"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def command(self, text):
        handle_update({"message": message(text)}, self.private, self.telegram, 123,
                      controls=self.controls)

    def posts(self):
        return [p for m, p in self.telegram.calls if m == "sendMessage" and p["chat_id"] == CHANNEL]

    def reply(self):
        return [p["text"] for m, p in self.telegram.calls
                if m == "sendMessage" and p["chat_id"] == 123][-1]

    def draft(self):
        with closing(Store(self.public)) as store:
            return json.loads(store.get_meta("owner_draft"))

    def publish(self):
        code = self.draft()["token"]
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command(f"/publish confirm {code}")

    def test_guest_group_and_forged_chat_cannot_invoke_controls(self):
        before = list(self.private.db.iterdump())
        for text in ("/preview", "/publish confirm 01234567", "/pause", "/resume", "/status"):
            for msg in (message(text, 999, 999), message(text, 123, -1, "group"),
                        message(text, 999, 123), message(text, 123, 999)):
                handle_update({"message": msg}, self.private, self.telegram, 123,
                              controls=self.controls)
                self.controls.handle(msg)
        self.assertFalse(self.public.exists())
        self.assertEqual(self.telegram.calls, [])
        self.assertEqual(before, list(self.private.db.iterdump()))

    def test_status_is_local_read_only_and_honest_about_schedule(self):
        self.command("/status")
        self.assertFalse(self.public.exists())
        self.assertEqual([m for m, _ in self.telegram.calls], ["sendMessage"])
        self.assertIn("disabled", self.reply())
        self.assertIn("not checked", self.reply())
        self.assertNotIn(str(self.public), self.reply())

    def test_preview_reserves_nothing_and_publish_is_held_by_default(self):
        before = list(self.private.db.iterdump())
        self.command("/preview")
        self.assertEqual(len([p for m, p in self.telegram.calls if m == "sendMessage"
                              and "What it does:" in p["text"]]), 5)
        with closing(Store(self.public)) as store:
            self.assertEqual(store.seen(), set())
        self.command("/publish")
        self.command("/publish confirm " + self.draft()["token"])
        self.assertIn("disabled", self.reply())
        self.assertEqual(self.posts(), [])
        self.assertEqual(before, list(self.private.db.iterdump()))

    def test_publish_requires_confirmation_and_sends_exact_preview_once(self):
        private_before = list(self.private.db.iterdump())
        self.command("/preview")
        draft = self.draft()
        expected = [entry["text"] for entry in draft["cards"]]
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command("/publish")
            self.assertIn("/publish confirm", self.reply())
            self.assertEqual(self.posts(), [])
            self.command("/publish confirm wrong")
            self.assertEqual(self.posts(), [])
        self.publish()
        self.assertEqual([p["text"] for p in self.posts()], expected)
        self.assertTrue(all("reply_markup" not in p for p in self.posts()))
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command("/publish confirm " + draft["token"])
        self.assertEqual(len(self.posts()), 5)
        self.assertEqual(private_before, list(self.private.db.iterdump()))

    def test_new_preview_expiry_and_date_change_reject_old_confirmation(self):
        self.command("/preview")
        first = self.draft()["token"]
        self.command("/preview")
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command("/publish confirm " + first)
        self.assertEqual(self.posts(), [])
        self.now += timedelta(minutes=16)
        self.publish()
        self.assertEqual(self.posts(), [])
        self.command("/preview")
        self.now += timedelta(days=1)
        self.publish()
        self.assertEqual(self.posts(), [])

    def test_changed_destination_permission_or_daily_plan_cannot_publish(self):
        self.command("/preview")
        original = self.telegram.call

        def denied(method, **payload):
            result = original(method, **payload)
            if method == "getChatMember":
                result["can_post_messages"] = False
            return result

        with patch.object(self.telegram, "call", side_effect=denied):
            self.publish()
        self.assertEqual(self.posts(), [])
        with closing(Store(self.public)) as store:
            store.add_articles(self.items)
            store.plan("2026-12-07", [(self.items[0], "Matched")])
        self.publish()
        self.assertEqual(self.posts(), [])

    def test_pause_survives_reopen_blocks_delivery_and_resume_sends_nothing(self):
        self.command("/preview")
        self.command("/pause")
        with closing(Store(self.public)) as store:
            before = store.seen()
            with self.assertRaisesRegex(ValueError, "paused"):
                deliver_digest(store, self.telegram, 123, NOW, channel_id=CHANNEL)
            self.assertEqual(store.seen(), before)
            self.assertFalse(store.get_meta("owner_draft"))
        self.command("/resume")
        self.command("/status")
        self.assertIn("not paused", self.reply())
        self.assertIn("disabled", self.reply())
        self.assertEqual(self.posts(), [])
        self.private.add_articles(self.items)
        private_profile = self.private.profile()
        from test_bot import FakeTelegram
        self.assertEqual(deliver_digest(self.private, FakeTelegram(), 123, NOW,
                                        pause=lambda _: None), 5)
        self.assertEqual(self.private.profile(), private_profile)

    def test_wrong_database_and_bad_command_shapes_fail_safely(self):
        bad = OwnerControls(self.private, self.telegram, 123,
                            self.private.db.execute("PRAGMA database_list").fetchone()[2],
                            "@techScoutt", clock=lambda: NOW)
        before = list(self.private.db.iterdump())
        bad.handle(message("/pause"))
        self.assertIn("unavailable", self.reply())
        for text in ("/pause extra", "/resume extra", "/preview extra", "/status extra"):
            self.command(text)
        self.assertFalse(self.public.exists())
        self.assertEqual(before, list(self.private.db.iterdump()))

    def test_uncertain_send_consumes_approval_and_never_blindly_retries(self):
        self.command("/preview")
        code = self.draft()["token"]
        original = self.telegram.call

        def fail(method, **payload):
            if method == "sendMessage" and payload["chat_id"] == CHANNEL:
                from techscout.network import RemoteError
                raise RemoteError("Simulated timeout")
            return original(method, **payload)

        with patch.object(self.telegram, "call", side_effect=fail):
            self.publish()
        with closing(Store(self.public)) as store:
            self.assertEqual(store.deliveries("2026-12-07")[0]["state"], "uncertain")
            self.assertFalse(store.get_meta("owner_draft"))
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command("/publish confirm " + code)
        self.command("/preview")
        self.assertIn("uncertain", self.reply())
        self.assertEqual(self.posts(), [])

    def test_publish_without_preview_and_changed_destination_fail_closed(self):
        with patch.dict("os.environ", {"TECHSCOUT_CHAT_PUBLISH_ENABLED": "1"}):
            self.command("/publish")
        self.assertIn("/preview", self.reply())
        self.command("/preview")
        original = self.telegram.call

        def redirected(method, **payload):
            result = original(method, **payload)
            if method == "getChat":
                result["id"] = CHANNEL - 1
            return result

        with patch.object(self.telegram, "call", side_effect=redirected):
            self.publish()
        self.assertEqual(self.posts(), [])
        with closing(Store(self.public)) as store:
            self.assertEqual(store.seen(), set())

    def test_expiry_during_permission_check_cannot_reserve_or_send(self):
        self.command("/preview")
        original = self.telegram.call

        def delayed(method, **payload):
            result = original(method, **payload)
            if method == "getChatMember":
                self.now += timedelta(minutes=16)
            return result

        with patch.object(self.telegram, "call", side_effect=delayed):
            self.publish()
        self.assertEqual(self.posts(), [])
        with closing(Store(self.public)) as store:
            self.assertEqual(store.seen(), set())

    def test_pause_from_another_process_blocks_the_next_atomic_claim(self):
        self.command("/preview")
        original = self.telegram.call

        def pause_after_send(method, **payload):
            result = original(method, **payload)
            if method == "sendMessage" and payload["chat_id"] == CHANNEL:
                with closing(Store(self.public)) as other:
                    other.set_meta("publishing_paused", "1")
            return result

        with patch.object(self.telegram, "call", side_effect=pause_after_send):
            self.publish()
        self.assertEqual(len(self.posts()), 1)
        with closing(Store(self.public)) as store:
            self.assertEqual([r["state"] for r in store.deliveries("2026-12-07")],
                             ["sent", "queued", "queued", "queued", "queued"])

    def test_definite_failure_needs_fresh_preview_of_same_queued_plan(self):
        from techscout.network import RemoteError
        self.command("/preview")
        expected = [entry["text"] for entry in self.draft()["cards"]]
        original = self.telegram.call

        def rejected(method, **payload):
            if method == "sendMessage" and payload["chat_id"] == CHANNEL:
                raise RemoteError("Rejected", definite=True)
            return original(method, **payload)

        with patch.object(self.telegram, "call", side_effect=rejected):
            self.publish()
        self.command("/preview")
        self.assertEqual(self.collect.call_count, 1)
        self.publish()
        self.assertEqual([p["text"] for p in self.posts()], expected)

    def test_existing_private_history_at_another_path_is_rejected(self):
        with closing(Store(self.public)) as wrong:
            wrong.add_articles([article(3)])
            wrong.vote(article(3).id, 1)
            before = list(wrong.db.iterdump())
        self.command("/pause")
        with closing(Store(self.public)) as wrong:
            self.assertEqual(before, list(wrong.db.iterdump()))
        self.assertIn("unavailable", self.reply())
        self.assertEqual(self.posts(), [])

    def test_cli_listener_routes_controls_and_recovers_after_bad_configuration(self):
        from techscout.__main__ import main
        original = self.telegram.call
        batches = [[{"update_id": 21, "message": message("/preview")},
                    {"update_id": 22, "message": message("/status")}]]

        def updates(method, **payload):
            if method == "getWebhookInfo":
                return {"url": ""}
            if method == "getUpdates":
                if batches:
                    return batches.pop(0)
                raise KeyboardInterrupt
            result = original(method, **payload)
            if method == "getChat":
                result["type"] = "supergroup"
            return result

        with patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "123456:" + "x" * 35,
                                       "TECHSCOUT_OWNER_ID": "123"}), \
             patch("techscout.__main__.Telegram", return_value=self.telegram), \
             patch.object(self.telegram, "call", side_effect=updates), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--db", self.private.db.execute("PRAGMA database_list").fetchone()[2],
                                   "--channel-db", str(self.public), "--channel", "@techScoutt", "listen"]), 0)
        self.assertEqual(self.private.get_meta("offset"), "23")
        self.assertTrue(any("unavailable" in p["text"] for m, p in self.telegram.calls
                            if m == "sendMessage"))
        self.assertIn("Chat publication: disabled", self.reply())
        self.assertFalse(self.public.exists())
