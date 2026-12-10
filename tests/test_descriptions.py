import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from techscout.bot import render_card
from techscout.descriptions import enrich_picks, excerpt, extract_readme, prepare_digest
from techscout.model import Article
from techscout.network import RemoteError
from techscout.store import Store
from techscout.bot import deliver_digest
from test_bot import FakeTelegram
from test_selection import article, NOW


README = '''# FlowPilot
[![Build status](https://img.example.com/test.svg)](https://example.com)

## Overview
FlowPilot lets you connect apps into repeatable workflows without writing every integration.
It runs those workflows on your own computer and shows which steps succeeded or failed.

## Features
- Trigger a workflow on a schedule or when a webhook arrives.
- Send the result to email, a spreadsheet, or a chat.

## Use cases
Collect new GitHub issues each morning and send a short report to your team's chat.

## Installation
```sh
curl https://example.com/install.sh | sh
```
Set up the developer environment and install all dependencies.

## Sponsors
Please star this repository and buy a sponsor subscription.
'''


class DescriptionTests(unittest.TestCase):
    def test_readme_provides_function_and_real_use_case_without_setup_noise(self):
        details, use_case = extract_readme(README)
        self.assertIn("connect apps", details)
        self.assertIn("GitHub issues", use_case)
        self.assertNotIn("curl", details + use_case)
        self.assertNotIn("sponsor", details + use_case)
        self.assertNotIn("Build status", details + use_case)

    def test_selected_github_card_uses_readme_but_keeps_identity_and_feedback_features(self):
        original = replace(article(1, "automation"), url="https://github.com/maker/flowpilot",
                           source="GitHub")
        with patch("techscout.descriptions.request", return_value=README.encode()) as fetch:
            enriched = enrich_picks([(original, "Matched")])[0][0]
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(fetch.call_args.args[0], "https://api.github.com/repos/maker/flowpilot/readme")
        self.assertEqual(enriched.id, original.id)
        self.assertEqual(enriched.features, original.features)
        self.assertIn("connect apps", enriched.details)
        self.assertIn("GitHub issues", enriched.use_case)
        card = render_card(enriched, "Matched", 1, NOW)
        self.assertIn("What it does", card)
        self.assertIn("Useful for", card)
        self.assertIn("GitHub issues", card)
        self.assertNotIn("Matches your interest", card)

    def test_existing_database_payloads_load_with_empty_optional_details(self):
        payload = article(1).to_dict()
        for field in ("details", "use_case", "discussion_id"):
            payload.pop(field, None)
        restored = Article.from_dict(payload)
        self.assertEqual(restored.details, "")
        self.assertEqual(restored.use_case, "")
        self.assertIsNone(restored.discussion_id)

    def test_documentation_failure_preserves_a_readable_original_card(self):
        original = replace(article(1), url="https://github.com/maker/tool", source="GitHub")
        warnings = []
        with patch("techscout.descriptions.request", side_effect=RemoteError("HTTP 403")):
            enriched = enrich_picks([(original, "Discovery")], warnings.append)[0][0]
        self.assertEqual(enriched, original)
        self.assertEqual(len(warnings), 1)
        self.assertIn(original.summary, render_card(enriched, "Discovery", 4, NOW))

    def test_hn_title_only_card_can_use_creator_post(self):
        original = replace(article(1), source="Show HN", discussion_id=123)
        body = {"id": 123, "type": "story", "text":
                "<p>This browser tool finds broken links on your website.</p>"
                "<p>Use it to check links before publishing a new page.</p>"}
        with patch("techscout.descriptions.request", return_value=json.dumps(body).encode()):
            enriched = enrich_picks([(original, "Matched")])[0][0]
        self.assertIn("broken links", enriched.details)
        self.assertIn("before publishing", enriched.use_case)

    def test_sparse_source_is_honest_and_does_not_invent_use_case(self):
        original = replace(article(1), summary="A hardware debugger", title="A hardware debugger")
        card = render_card(original, "Discovery", 4, NOW)
        self.assertIn("Limited source detail", card)
        self.assertNotIn("Useful for", card)

    def test_full_source_sentences_survive_beyond_the_old_first_sentence_limit(self):
        original = replace(article(1), summary=(
            "A tool that compares screenshots of your website. "
            "It highlights changes after each deployment so you can catch layout regressions."))
        card = render_card(original, "Matched", 1, NOW)
        self.assertIn("layout regressions", card)

    def test_markdown_and_untrusted_html_do_not_become_commands_or_telegram_tags(self):
        details, use_case = extract_readme(README + "\n## Overview\n<script>steal()</script>\n")
        item = replace(article(1), details=details + " <unsafe>&", use_case=use_case)
        card = render_card(item, "Matched", 1, NOW)
        self.assertNotIn("<unsafe>", card)
        self.assertNotIn("steal()", card)
        self.assertLess(len(card), 3500)

    def test_delivery_persists_richer_cards_without_changing_votes_or_rereading_on_rerun(self):
        store = Store(":memory:")
        self.addCleanup(store.close)
        items = [replace(article(n, "automation"), url=f"https://github.com/maker/tool{n}",
                         source="GitHub") for n in range(5)]
        store.add_articles(items)
        store.vote(items[0].id, 1)
        profile = store.profile()
        telegram = FakeTelegram()
        with patch("techscout.descriptions.request", return_value=README.encode()) as fetch:
            self.assertEqual(deliver_digest(store, telegram, 123, NOW, pause=lambda _: None), 5)
            self.assertEqual(deliver_digest(store, telegram, 123, NOW), 0)
        self.assertEqual(fetch.call_count, 5)
        self.assertEqual(store.profile(), profile)
        self.assertTrue(all("Useful for" in payload["text"] for method, payload in telegram.calls
                            if method == "sendMessage"))
        self.assertTrue(all(json.loads(row["payload"])["details"]
                            for row in store.deliveries("2026-12-07")))

    def test_functional_intro_beats_reference_files_and_guide_navigation(self):
        markdown = '''# ChipLab

ChipLab emulates a network switch on your laptop so you can test firmware without buying hardware.

## Multi-switch labs
Connect virtual switches and capture traffic to test your network configuration safely.

## Reference images
The repo has files describing where each image is stored and how the archive is organized.

## Usage
The usage guide walks through the whole app step by step and explains every menu.
'''
        details, use_case = extract_readme(markdown)
        self.assertIn("emulates a network switch", details)
        self.assertIn("capture traffic", use_case)
        self.assertNotIn("guide walks", details + use_case)

    def test_title_only_picks_are_replaced_without_changing_the_three_two_split(self):
        bad = replace(article(0), title="A new web tool", summary="A new web tool", quality=1)
        candidates = [bad] + [article(n) for n in range(1, 6)]
        picks = prepare_digest(candidates, {}, set(), NOW)
        self.assertNotIn(bad.id, {item.id for item, _ in picks})
        self.assertEqual([kind for _, kind in picks], ["Matched"] * 3 + ["Discovery"] * 2)

    def test_project_description_still_leads_if_readme_focuses_on_a_small_ui_feature(self):
        original = replace(article(1), url="https://github.com/maker/desktophelper", source="GitHub",
                           summary="An app that automates mouse and keyboard actions on your desktop.")
        body = b"# DesktopHelper\n\nA soft glow is shown around the window it is working in.\n"
        with patch("techscout.descriptions.request", return_value=body):
            enriched = enrich_picks([(original, "Matched")])[0][0]
        self.assertTrue(enriched.details.startswith("An app that automates mouse and keyboard"))

    def test_project_intro_beats_a_later_cosmetic_feature(self):
        markdown = '''# MapStudio

A visual desktop playground for drawing fractals and exporting animated wallpapers.

## Features
A soft glow is shown around the active drawing window while you work on an animation.
'''
        details, _ = extract_readme(markdown)
        self.assertTrue(details.startswith("A visual desktop playground"))

    def test_api_key_configuration_is_not_presented_as_a_practical_use_case(self):
        markdown = '''# Agent

## Overview
The agent that grows with you. It is the only agent with a learning loop — it creates reusable skills from tasks and searches earlier conversations.

## Usage
You can still bring your own keys per-tool whenever you want — the gateway is per-backend.

## Use cases
Use it to collect GitHub issues each morning and draft a project status report.
'''
        details, use_case = extract_readme(markdown)
        self.assertNotIn("grows with you", details)
        self.assertNotIn("only agent", details)
        self.assertIn("creates reusable skills", details)
        self.assertIn("project status report", use_case)
        self.assertNotIn("keys", use_case)

    def test_local_api_endpoint_is_preserved_and_incomplete_code_leadin_is_omitted(self):
        text = ("Atomic Chat runs an OpenAI-compatible server at http://localhost:8080/v1 "
                "— a drop-in replacement for the OpenAI SDK. "
                "Load a model in the app, then point any client at it:")
        result = excerpt(text)
        self.assertIn("http://localhost:8080/v1", result)
        self.assertNotIn("point any client at it", result)

    def test_removing_external_links_does_not_leave_empty_parenthetical_fragments(self):
        text = "I built a map from public city data (like https://example.com/data) and live vehicle locations."
        self.assertNotIn("(like )", excerpt(text))

    def test_old_cached_key_settings_do_not_render_as_a_use_case(self):
        item = replace(article(1), details="An agent that creates reusable skills from completed tasks.",
                       use_case="You can bring your own API keys per-tool whenever you want.")
        card = render_card(item, "Matched", 1, NOW)
        self.assertNotIn("Useful for", card)
        self.assertNotIn("API keys", card)

    def test_slogan_only_candidate_is_replaced_when_documentation_is_absent(self):
        bad = replace(article(0), summary="The agent that grows with you.", quality=1)
        picks = prepare_digest([bad] + [article(n) for n in range(1, 6)], {}, set(), NOW)
        self.assertNotIn(bad.id, {item.id for item, _ in picks})

    def test_wrapped_bullet_keeps_the_beginning_of_its_sentence(self):
        markdown = '''# Starter

- **You own the frontend.** These are Vue files you edit, not PHP that renders
  someone else's components. The component library is replaceable without editing every page.
'''
        details, _ = extract_readme(markdown)
        self.assertIn("renders someone else's components", details)
        self.assertFalse(details.startswith("someone else's components"))

    def test_wrapped_feature_continuation_does_not_turn_into_a_fragment(self):
        markdown = '''# Starter

A starter kit for building web application admin dashboards with Laravel and Vue.

## Features
- shadcn-vue primitives behind a wrapper layer, so pages
  stay decoupled from the component library.
'''
        details, _ = extract_readme(markdown)
        self.assertIn("so pages stay decoupled", details)
        self.assertNotIn("so pages.", details)


if __name__ == "__main__":
    unittest.main()
