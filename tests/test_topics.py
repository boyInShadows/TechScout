import io
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.bot import render_card
from techscout.store import Store
from test_selection import article, NOW
from test_bot import FakeTelegram
from techscout.bot import handle_update


class TopicTests(unittest.TestCase):
    def test_tags_are_stable_deduplicated_and_do_not_change_article_features(self):
        item = replace(article(1), topics=("automation", "ai", "ai", "unknown"))
        before = item.to_dict()
        card = render_card(item, "Matched", 1, NOW)
        self.assertIn("#AI #Automation", card)
        self.assertEqual(card.count("#AI"), 1)
        self.assertNotIn("#unknown", card)
        self.assertEqual(item.to_dict(), before)

    def test_topic_catalog_covers_existing_classifier(self):
        from techscout.topics import TOPICS, topic_tags
        from techscout.model import TOPIC_WORDS
        self.assertEqual(set(TOPICS), set(TOPIC_WORDS))
        self.assertEqual(topic_tags(("developer-tools", "data")), ("#DeveloperTools", "#Data"))
        self.assertEqual(topic_tags(("unknown",)), ())

    def test_archive_has_only_confirmed_public_post_links_and_no_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            items = [replace(article(n), source="GitHub", topics=("ai", "automation")) for n in range(3)]
            with closing(Store(path)) as store:
                store.bind_channel(-1001234567890)
                store.add_articles(items)
                store.plan("2026-12-07", [(item, "Matched") for item in items])
                store.finish("2026-12-07", 1, "sent", 101)
                store.finish("2026-12-07", 2, "uncertain")
                store.finish("2026-12-07", 3, "sent")
            before = path.read_bytes()
            with patch.dict("os.environ", {}, clear=True), \
                 patch("techscout.bot.request", side_effect=AssertionError("No API")), \
                 patch("techscout.__main__.Store", side_effect=AssertionError("No writable store")), \
                 redirect_stdout(io.StringIO()) as output:
                result = main(["--channel-db", str(path), "archive-preview", "--topic", "#AI"])
            text = output.getvalue()
            self.assertEqual(result, 0)
            self.assertIn("https://t.me/c/1234567890/101", text)
            self.assertIn(items[0].title, text)
            self.assertNotIn(items[1].title, text)
            self.assertNotIn(items[2].title, text)
            self.assertIn("#AI", text)
            self.assertEqual(path.read_bytes(), before)

    def test_archive_empty_and_missing_history_do_not_fabricate_posts_or_create_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.sqlite3"
            with patch.dict("os.environ", {}, clear=True), redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--channel-db", str(path), "archive-preview"]), 0)
            self.assertFalse(path.exists())
            self.assertIn("No confirmed channel posts", output.getvalue())
            self.assertNotIn("https://t.me/c/", output.getvalue())

    def test_archive_rejects_private_history_and_invalid_filters(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private.sqlite3"
            with closing(Store(path)) as store:
                store.bind_owner(123)
            with patch("sys.stderr", new_callable=io.StringIO), redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--channel-db", str(path), "archive-preview"]), 1)
                self.assertEqual(main(["archive-preview", "--topic", "bad-topic"]), 1)
                self.assertEqual(main(["archive-preview", "--limit", "0"]), 1)

    def test_archive_requires_bound_channel_id_before_creating_links(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            item = article(1)
            with closing(Store(path)) as store:
                store.bind_channel()
                store.add_articles([item])
                store.plan("2026-12-07", [(item, "Matched")])
                store.finish("2026-12-07", 1, "sent", 101)
            with patch("sys.stderr", new_callable=io.StringIO), redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--channel-db", str(path), "archive-preview"]), 1)
            self.assertNotIn("https://t.me/c/", output.getvalue())

    def test_chat_index_size_stays_within_telegram_budget_with_unicode_titles(self):
        from techscout.archive import archive_text
        from techscout.topics import TOPICS
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "channel.sqlite3"
            items = [replace(article(n), title="🧠" * 290 + str(n), source="GitHub",
                             topics=tuple(TOPICS)) for n in range(5)]
            with closing(Store(path)) as store:
                store.bind_channel(-1001234567890)
                store.add_articles(items)
                store.plan("2026-12-07", [(item, "Matched") for item in items])
                for slot in range(1, 6):
                    store.finish("2026-12-07", slot, "sent", 100 + slot)
            self.assertLessEqual(len(archive_text(path, limit=5).encode("utf-16-le")) // 2, 4096)

    def test_public_topics_and_index_are_available_without_private_profile_access(self):
        with tempfile.TemporaryDirectory() as folder, closing(Store(":memory:")) as private:
            path = Path(folder) / "missing-channel.sqlite3"
            item = article(1)
            private.add_articles([item])
            private.vote(item.id, -1)
            before = list(private.db.iterdump())
            telegram = FakeTelegram()
            with patch.dict("os.environ", {"TECHSCOUT_CHANNEL_DB": str(path),
                                           "TECHSCOUT_CHANNEL": "@techScoutt"}):
                for command in ("/topics", "/index ai", "/index invalid"):
                    handle_update({"message": {"from": {"id": 999},
                                  "chat": {"id": 999, "type": "private"}, "text": command}},
                                  private, telegram, 123)
            self.assertEqual(len(telegram.calls), 3)
            self.assertIn("#AI", telegram.calls[0][1]["text"])
            self.assertIn("No confirmed channel posts", telegram.calls[1][1]["text"])
            self.assertIn("/topics", telegram.calls[2][1]["text"])
            self.assertTrue(all(payload["chat_id"] == 999 for _, payload in telegram.calls))
            self.assertEqual(list(private.db.iterdump()), before)
            self.assertFalse(path.exists())
