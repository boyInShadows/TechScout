import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from techscout.model import Article, canonical_url, tehran_day
from techscout.ranking import affinity, select_digest
from techscout.store import Store


NOW = datetime(2026, 12, 7, 5, 30, tzinfo=timezone.utc)


def article(number, topic="websites", words=("react",), days=0):
    return Article(
        title=f"Useful project {number}", url=f"https://example.com/project/{number}",
        summary="A practical tool for building projects", source="Fixture",
        published=NOW - timedelta(days=days), topics=(topic,), keywords=words,
    )


class SelectionTests(unittest.TestCase):
    def test_tracking_links_share_one_identity(self):
        self.assertEqual(
            canonical_url("https://GitHub.com/Owner/Repo/?utm_source=hn#readme"),
            "https://github.com/owner/repo",
        )
        self.assertNotEqual(canonical_url("https://example.com/?id=1"),
                            canonical_url("https://example.com/?id=2"))

    def test_dangerous_links_are_rejected(self):
        for url in ("javascript:alert(1)", "http://127.0.0.1/x", "https://u:p@example.com"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                canonical_url(url)

    def test_three_matched_and_two_distinct_discoveries(self):
        items = [article(1), article(2, "ai"), article(3, "mobile"),
                 article(4, "hardware"), article(5, "security"), article(6)]
        picks = select_digest(items, {}, set(), NOW)
        self.assertEqual([kind for _, kind in picks], ["Matched"] * 3 + ["Discovery"] * 2)
        self.assertEqual(len({item.id for item, _ in picks}), 5)
        self.assertTrue(any("hardware" in item.topics for item, _ in picks[3:]))

    def test_seen_items_never_return_and_shortage_is_explicit(self):
        items = [article(n) for n in range(6)]
        picks = select_digest(items, {}, {items[0].id}, NOW)
        self.assertNotIn(items[0].id, {item.id for item, _ in picks})
        with self.assertRaisesRegex(ValueError, "five unseen"):
            select_digest(items[:4], {}, set(), NOW)

    def test_votes_change_affinity_without_erasing_discovery(self):
        target = article(1)
        baseline = affinity(target, {})
        self.assertGreater(affinity(target, {"word:react": 1}), baseline)
        self.assertLess(affinity(target, {"word:react": -1}), baseline)

    def test_tehran_day_changes_at_local_midnight(self):
        self.assertEqual(tehran_day(datetime(2026, 12, 7, 20, 29, tzinfo=timezone.utc)), "2026-12-07")
        self.assertEqual(tehran_day(datetime(2026, 12, 7, 20, 30, tzinfo=timezone.utc)), "2026-12-08")

    def test_bank_bonus_listing_is_not_tech_even_with_website_and_data_tags(self):
        listing = replace(article(0), title="How I earned money opening US bank accounts",
                          summary="A website listing bank bonuses and checking account promotions.",
                          topics=("data", "websites"), quality=1)
        picks = select_digest([listing] + [article(n) for n in range(1, 6)], {}, set(), NOW)
        self.assertNotIn(listing.id, {item.id for item, _ in picks})

    def test_banking_developer_sdk_is_still_a_technology_project(self):
        sdk = replace(article(0), title="Bank integration SDK",
                      summary="An open-source SDK for a bank accounts API with typed client libraries.",
                      topics=("developer-tools",), quality=1)
        picks = select_digest([sdk] + [article(n) for n in range(1, 5)], {}, set(), NOW)
        self.assertIn(sdk.id, {item.id for item, _ in picks})

    def test_discovery_prefers_two_different_topics_outside_matched_ai(self):
        matched = [replace(article(n, "ai", (f"model{n}",)), quality=1) for n in range(3)]
        more_ai = [article(n, "ai", ("endpoint", "inference", "provider", "cloud", f"agent{n}"))
                   for n in range(3, 5)]
        others = [article(5, "hardware", ("chip",), days=60),
                  article(6, "security", ("privacy",), days=60)]
        picks = select_digest(matched + more_ai + others, {}, set(), NOW)
        self.assertEqual({item.topics[0] for item, _ in picks[3:]}, {"hardware", "security"})

    def test_discovery_can_fall_back_when_only_one_topic_is_available(self):
        picks = select_digest([article(n, "ai") for n in range(5)], {}, set(), NOW)
        self.assertEqual(len(picks), 5)

    def test_topic_novelty_does_not_force_a_disliked_topic(self):
        items = [replace(article(n, "ai"), quality=1) for n in range(3)]
        items += [article(3, "ai"), article(4, "ai"), article(5, "hardware", ("chip",))]
        picks = select_digest(items, {"topic:hardware": -2}, set(), NOW)
        self.assertNotIn(items[-1].id, {item.id for item, _ in picks[3:]})


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)

    def test_votes_replace_instead_of_accumulating(self):
        item = article(1)
        self.store.add_articles([item])
        self.store.vote(item.id, 1)
        first = self.store.profile()
        self.store.vote(item.id, 1)
        self.assertEqual(first, self.store.profile())
        self.store.vote(item.id, -1)
        self.assertLess(self.store.profile()["word:react"], 0)

    def test_owner_binding_prevents_reusing_another_profile(self):
        self.store.bind_owner(123)
        self.store.bind_owner(123)
        with self.assertRaisesRegex(ValueError, "different owner"):
            self.store.bind_owner(456)

    def test_neutral_preserves_other_ratings_and_is_idempotent(self):
        item = article(1)
        other = article(2, "websites", ("react", "model"))
        self.store.add_articles([item, other])
        self.store.vote(other.id, 1)
        baseline = self.store.profile()
        for previous in (None, 1, -1):
            with self.subTest(previous=previous):
                if previous is not None:
                    self.store.vote(item.id, previous)
                self.store.vote(item.id, 0)
                self.assertEqual(self.store.profile(), baseline)
                self.store.vote(item.id, 0)
                self.assertEqual(self.store.profile(), baseline)

    def test_vote_rejects_non_integer_or_out_of_range_values(self):
        item = article(1)
        self.store.add_articles([item])
        for value in (True, False, "0", None, 2, -2, 0.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.store.vote(item.id, value)

    def test_real_saved_votes_change_future_matched_picks(self):
        rated = article(99)
        candidates = [article(1), article(2, "websites", ("vue",)), article(3, "ai"),
                      article(4, "automation"), article(5, "mobile"),
                      article(6, "hardware"), article(7, "security")]
        self.store.add_articles([rated] + candidates)
        self.store.vote(rated.id, 1)
        liked = select_digest(candidates, self.store.profile(), set(), NOW)
        self.assertEqual(liked[0][0].id, candidates[0].id)
        self.store.vote(rated.id, -1)
        disliked = select_digest(candidates, self.store.profile(), set(), NOW)
        self.assertNotIn(candidates[0].id, {item.id for item, _ in disliked[:3]})


if __name__ == "__main__":
    unittest.main()
