import io
import json
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from techscout.__main__ import main
from techscout.store import Store
from test_selection import article, NOW


class BackfillTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.private = Path(self.folder.name) / "private.sqlite3"
        self.public = Path(self.folder.name) / "channel.sqlite3"
        self.items = [replace(article(n), source="GitHub", published=NOW.replace(day=1)) for n in range(1, 5)]
        with closing(Store(self.private)) as store:
            store.bind_owner(123)
            store.add_articles(self.items)
            store.plan("2026-12-07", [(item, "Matched") for item in self.items])
            store.finish("2026-12-07", 1, "sent", 101)
            store.finish("2026-12-07", 2, "sent", 102)
            store.finish("2026-12-07", 3, "uncertain")
            store.finish("2026-12-07", 4, "sent")
            store.vote(self.items[0].id, -1)

    def preview(self, *extra):
        output = io.StringIO()
        with patch.dict("os.environ", {}, clear=True), \
             patch("techscout.bot.request", side_effect=AssertionError("No Telegram")), \
             patch("techscout.sources.request", side_effect=AssertionError("No collection")), \
             redirect_stdout(output):
            result = main(["--db", str(self.private), "--channel-db", str(self.public),
                           "backfill-preview", *extra])
        return result, output.getvalue()

    def test_preview_reads_only_confirmed_public_cards_without_creating_channel_state(self):
        before = self.private.read_bytes()
        result, text = self.preview()
        self.assertEqual(result, 0)
        self.assertIn(self.items[0].id, text)
        self.assertIn(self.items[1].id, text)
        self.assertNotIn(self.items[2].id, text)
        self.assertNotIn(self.items[3].id, text)
        self.assertIn("What it does:", text)
        self.assertNotIn("1/2 · Archive candidate", text)
        self.assertNotIn("2026-12-07", text)  # private delivery date is not a public field
        self.assertIn("nothing sent", text)
        self.assertEqual(self.private.read_bytes(), before)
        self.assertFalse(self.public.exists())

    def test_channel_reservations_are_excluded_even_when_uncertain(self):
        with closing(Store(self.public)) as store:
            store.bind_channel(-100123)
            store.add_articles([self.items[0]])
            store.plan("2026-12-08", [(self.items[0], "Matched")])
            store.finish("2026-12-08", 1, "uncertain")
        before = self.public.read_bytes()
        result, text = self.preview()
        self.assertEqual(result, 0)
        self.assertNotIn(self.items[0].id, text)
        self.assertIn(self.items[1].id, text)
        self.assertEqual(self.public.read_bytes(), before)

    def test_explicit_selection_preserves_order_and_removes_duplicate_ids(self):
        result, text = self.preview(self.items[1].id, self.items[0].id, self.items[1].id)
        self.assertEqual(result, 0)
        self.assertLess(text.index(self.items[1].id), text.index(self.items[0].id))
        self.assertEqual(text.count("Candidate ID:"), 2)

    def test_unavailable_selection_errors_without_partial_output(self):
        with patch("sys.stderr", new_callable=io.StringIO) as error:
            result, text = self.preview(self.items[0].id, self.items[2].id)
        self.assertEqual(result, 1)
        self.assertNotIn("Candidate ID:", text)
        self.assertIn("unavailable", error.getvalue())

    def test_limit_is_bounded_and_missing_source_is_not_created(self):
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(self.preview("--limit", "0")[0], 1)
            self.assertEqual(self.preview("--limit", "51")[0], 1)
        self.assertEqual(self.preview("--limit", "1")[1].count("Candidate ID:"), 1)
        self.private.unlink()
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(self.preview()[0], 1)
        self.assertFalse(self.private.exists())

    def test_same_file_and_channel_source_are_rejected(self):
        self.public = self.private
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(self.preview()[0], 1)
        self.public = Path(self.folder.name) / "different.sqlite3"
        with closing(Store(self.public)) as store:
            store.bind_channel(-100123)
        self.private, self.public = self.public, self.private
        with patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(self.preview()[0], 1)

    def test_non_public_source_is_not_exposed(self):
        item = replace(self.items[0], source="Private notes", summary="SECRET PERSONAL NOTE")
        with closing(Store(self.private)) as store:
            store.add_articles([item])
        result, text = self.preview()
        self.assertEqual(result, 0)
        self.assertNotIn("SECRET PERSONAL NOTE", text)
        self.assertNotIn(item.id, text)

    def test_corrupt_saved_card_fails_cleanly_before_any_candidate_output(self):
        payload = self.items[1].to_dict()
        payload["topics"] = [None]
        with closing(Store(self.private)) as store, store.db:
            store.db.execute("UPDATE articles SET payload=? WHERE id=?",
                             (json.dumps(payload), self.items[1].id))
        with patch("sys.stderr", new_callable=io.StringIO) as error:
            result, text = self.preview()
        self.assertEqual(result, 1)
        self.assertNotIn("Candidate ID:", text)
        self.assertNotIn("Traceback", error.getvalue())
