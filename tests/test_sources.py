import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from techscout.network import RemoteError, request
from techscout.sources import collect, parse_feed, parse_github


RSS = b'''<rss><channel><item>
<title>Show HN: A web automation builder</title>
<link>https://example.com/builder?utm_source=hn</link>
<description>&lt;p&gt;Article URL: https://example.com/builder&lt;/p&gt;
&lt;p&gt;Comments URL: https://news.ycombinator.com/item?id=1&lt;/p&gt;</description>
<pubDate>Mon, 07 Dec 2026 05:00:00 GMT</pubDate>
<comments>https://news.ycombinator.com/item?id=123</comments>
</item><item><title>Bad URL</title><link>javascript:alert(1)</link></item>
</channel></rss>'''


class SourceTests(unittest.TestCase):
    def test_rss_uses_title_when_description_is_only_hn_metadata(self):
        items = parse_feed(RSS)
        self.assertEqual(len(items), 1)
        self.assertNotIn("Article URL", items[0].summary)
        self.assertIn("automation", items[0].topics)
        self.assertEqual(items[0].published.tzinfo, timezone.utc)
        self.assertEqual(items[0].url, "https://example.com/builder")
        self.assertEqual(items[0].discussion_id, 123)

    def test_atom_html_is_plain_text_and_missing_date_stays_unknown(self):
        xml = b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry>
        <title>New hardware debugger</title><link href="https://example.com/chip"/>
        <summary>&lt;b&gt;Inspect a chip&lt;/b&gt;&lt;script&gt;evil()&lt;/script&gt;</summary>
        </entry></feed>'''
        item = parse_feed(xml)[0]
        self.assertEqual(item.summary, "Inspect a chip")
        self.assertIsNone(item.published)

    def test_github_creation_date_is_not_replaced_with_last_push(self):
        raw = {"items": [{"full_name": "maker/tool", "html_url": "https://github.com/maker/tool",
                          "description": "A web builder", "topics": ["automation"],
                          "created_at": "2020-01-01T00:00:00Z",
                          "pushed_at": "2026-12-07T00:00:00Z",
                          "stargazers_count": 20, "license": {"spdx_id": "MIT"}}]}
        item = parse_github(json.dumps(raw).encode())[0]
        self.assertEqual(item.published.year, 2020)
        self.assertIn("MIT", item.pricing)
        self.assertIn("unverified", item.pricing)

    def test_one_failed_source_does_not_discard_successful_sources(self):
        def fake_request(url, **kwargs):
            if "hnrss.org" in url:
                return RSS
            raise RemoteError("Temporary source failure")
        warnings = []
        with patch("techscout.sources.request", side_effect=fake_request):
            items = collect(warnings.append)
        self.assertEqual(len(items), 1)
        self.assertEqual(len(warnings), 5)

    def test_malformed_xml_reports_an_error(self):
        with self.assertRaises(RemoteError):
            parse_feed(b"<broken>")
        with self.assertRaises(RemoteError):
            parse_feed(b'<!DOCTYPE rss [<!ENTITY x "boom">]><rss>&x;</rss>')

    def test_non_english_descriptions_are_not_used_as_english_cards(self):
        raw = {"items": [{"full_name": "maker/tool", "html_url": "https://github.com/maker/tool",
                          "description": "这是一个自动化工具，每天帮助您处理任务和构建项目", "topics": ["automation"]}]}
        self.assertEqual(parse_github(json.dumps(raw).encode()), [])

    def test_official_hn_api_is_used_if_rss_is_unavailable(self):
        def fake_request(url, **kwargs):
            if url.endswith("/showstories.json"):
                return b"[123]"
            if url.endswith("/item/123.json"):
                return json.dumps({"id": 123, "type": "story", "title": "Show HN: A hardware debugger",
                                   "url": "https://example.com/debugger", "time": 1796620000,
                                   "score": 20}).encode()
            raise RemoteError("Source unavailable")
        warnings = []
        with patch("techscout.sources.request", side_effect=fake_request):
            items = collect(warnings.append)
        self.assertEqual(len(items), 1)
        self.assertIn("hardware", items[0].topics)
        self.assertEqual(items[0].discussion_id, 123)

    def test_requests_cannot_fetch_story_urls_or_local_services(self):
        for url in ("http://api.github.com/", "https://127.0.0.1/", "https://evil.com/",
                    "https://api.github.com@evil.com/", "https://api.github.com:444/"):
            with self.subTest(url=url), self.assertRaises(RemoteError):
                request(url)


if __name__ == "__main__":
    unittest.main()
