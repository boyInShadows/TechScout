import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from techscout.__main__ import main
from techscout.network import RemoteError
from techscout.ranking import select_digest
from test_selection import article, NOW


class CommandTests(unittest.TestCase):
    def test_demo_runs_without_credentials_or_network(self):
        output = io.StringIO()
        with patch("techscout.sources.request", side_effect=AssertionError("No network in demo")), \
             patch("techscout.bot.request", side_effect=AssertionError("No network in demo")):
            with redirect_stdout(output):
                result = main(["demo"])
        self.assertEqual(result, 0)
        self.assertIn("Smoke passed", output.getvalue())
        self.assertIn("fictional", output.getvalue())

    def test_missing_credentials_have_a_short_actionable_error(self):
        with patch.dict("os.environ", {}, clear=True), patch("sys.stderr", new_callable=io.StringIO) as err:
            result = main(["identify"])
        self.assertEqual(result, 1)
        self.assertIn("TELEGRAM_BOT_TOKEN", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_discovery_does_not_reward_disliked_keywords(self):
        items = [article(1, "ai"), article(2, "websites"), article(3, "mobile"),
                 article(4, "hardware", ("chip",)), article(5, "security", ("privacy",)),
                 article(6, "data", ("sqlite",)), article(7, "hardware", ("badchip",))]
        profile = {"word:badchip": -2, "topic:hardware": -1}
        picks = select_digest(items, profile, set(), NOW)
        self.assertNotIn(items[-1].id, {item.id for item, _ in picks[3:]})

    def test_preview_keeps_card_paragraphs_and_sends_nothing(self):
        output = io.StringIO()
        with patch("techscout.__main__.collect", return_value=[article(n) for n in range(5)]), \
             patch("techscout.bot.request", side_effect=AssertionError("No Telegram calls")), \
             redirect_stdout(output):
            self.assertEqual(main(["--db", ":memory:", "preview"]), 0)
        self.assertIn("Useful project", output.getvalue())
        self.assertNotIn("1/5 · Matched", output.getvalue())
        self.assertIn("\nWhat it does:", output.getvalue())
        self.assertIn("nothing sent", output.getvalue())


if __name__ == "__main__":
    unittest.main()
