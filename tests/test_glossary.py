import html
import re
import unittest
from dataclasses import replace

from techscout.bot import render_card
from techscout.glossary import TERMS, term_notes
from test_selection import article, NOW


class GlossaryTests(unittest.TestCase):
    def test_inference_terms_are_explained_without_replacing_technical_text(self):
        text = "Serves LLMs on GPUs using Metal, CUDA and Vulkan, with Zig kernels."
        notes = term_notes(text)
        for name in ("LLM", "GPU", "Metal", "CUDA", "Vulkan", "Zig", "Kernel"):
            self.assertIn(name + ":", notes)
        item = replace(article(1), summary=text)
        card = render_card(item, "Matched", 1, NOW)
        self.assertIn(text, card)
        self.assertIn('<blockquote expandable>', card)
        self.assertIn("Terms explained", card)

    def test_plural_aliases_are_deduplicated_in_first_mention_order(self):
        notes = term_notes("APIs, SDKs and a CLI call an API. Another api uses the SDK.")
        self.assertEqual(notes.count("API:"), 1)
        self.assertEqual(notes.count("SDK:"), 1)
        self.assertLess(notes.index("API:"), notes.index("SDK:"))
        self.assertLess(notes.index("SDK:"), notes.index("CLI:"))

    def test_diagram_and_web_terms_in_the_users_example_are_recognized(self):
        notes = term_notes("Editable SVG and PNG with BPMN, Terraform, HTML, CSS and JSON.")
        for name in ("SVG", "PNG", "BPMN", "Terraform", "HTML", "CSS", "JSON"):
            self.assertIn(name + ":", notes)

    def test_container_terms_in_the_users_example_are_recognized(self):
        notes = term_notes("gVisor uses OCI and EROFS on APFS or NTFS, without a VM or WSL2.")
        for name in ("gVisor", "OCI", "EROFS", "APFS", "NTFS", "VM", "WSL2"):
            self.assertIn(name + ":", notes)

    def test_substrings_and_ordinary_uses_of_metal_or_go_do_not_trigger_notes(self):
        self.assertEqual(term_notes("Go to the metal shelf and inspect the ragdoll."), "")
        self.assertEqual(term_notes("metasdk and rapidapi are names, not separate abbreviations"), "")

    def test_everyday_description_has_no_empty_terms_block(self):
        card = render_card(article(1), "Matched", 1, NOW)
        self.assertNotIn("Terms explained", card)
        self.assertNotIn("blockquote", card)

    def test_notes_respect_their_text_budget(self):
        notes = term_notes("LLM RAG CLI API SDK SVG PNG CUDA GPU", budget=150)
        self.assertLessEqual(len(html.unescape(notes).encode("utf-16-le")) // 2, 150)

    def test_whole_card_stays_within_telegram_text_limit_including_unicode(self):
        words = " ".join(TERMS)
        item = replace(article(1), title="🚀" * 299 + "X",
                       summary=(words + " " + "🚀" * 400)[:1900],
                       use_case=("Use these APIs and SDKs to build a local chatbot. " * 8)[:1000])
        card = render_card(item, "Matched", 1, NOW)
        visible = html.unescape(re.sub(r"<[^>]+>", "", card))
        self.assertLessEqual(len(visible.encode("utf-16-le")) // 2, 4096)


if __name__ == "__main__":
    unittest.main()
