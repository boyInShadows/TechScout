"""Public GitHub projects and Show HN discoveries; no scraping of story pages."""

import json
import math
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlencode
from xml.etree import ElementTree

from .model import Article, classify, english_text
from .network import RemoteError, request


GITHUB_TOPICS = ("web-development", "llm", "automation", "mobile", "hardware")


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        if tag in ("p", "br", "li", "div"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)
        self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def plain_text(value):
    if not isinstance(value, str):
        return ""
    parser = PlainText()
    parser.feed(value[:20000])
    text = "".join(parser.parts)
    return " ".join("".join(c for c in text if not unicodedata.category(c).startswith("C")
                             or c.isspace()).split())


def parse_date(value):
    if not isinstance(value, str) or not value:
        return None
    try:
        try:
            result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            result = parsedate_to_datetime(value)
        if result.tzinfo is None:
            return None
        result = result.astimezone(timezone.utc)
        if result > datetime.now(timezone.utc) + timedelta(days=1):
            return None
        return result
    except (ValueError, TypeError, OverflowError):
        return None


def pricing_from_text(text):
    text = text.lower()
    if re.search(r"\bfree tier\b|\bfreemium\b", text):
        return "Free tier (source-reported)"
    if re.search(r"\bpaid (?:tool|service|subscription|app)\b|\$\d+\s*/\s*month", text):
        return "Paid (source-reported)"
    if "open-source" in text or "open source" in text:
        return "Open-source claim; pricing unverified"
    return "Pricing unverified"


def parse_github(body):
    try:
        data = json.loads(body)
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError
    except (ValueError, UnicodeError):
        raise RemoteError("GitHub returned an invalid repository list") from None
    result = []
    for repo in data["items"][:30]:
        try:
            if not isinstance(repo, dict) or repo.get("archived") or repo.get("fork"):
                continue
            title = plain_text(repo.get("full_name", ""))[:160]
            description = plain_text(repo.get("description"))[:1500]
            if not english_text(description):
                continue
            hints = [tag for tag in repo.get("topics", []) if isinstance(tag, str)]
            topics, words = classify(f"{title} {description}", hints)
            license_id = (repo.get("license") or {}).get("spdx_id")
            pricing = (f"Code license: {license_id}; hosted pricing unverified"
                       if license_id and license_id != "NOASSERTION" else pricing_from_text(description))
            item = Article(title, repo["html_url"], description or title, "GitHub",
                           parse_date(repo.get("created_at")), topics, words, pricing,
                           min(1.0, math.log10(max(1, int(repo.get("stargazers_count", 0)))) / 4))
            if item.topics:
                result.append(item)
        except (KeyError, ValueError, TypeError, AttributeError):
            continue
    return result


def child_text(node, names):
    for name in names:
        child = node.find(f"{{*}}{name}")
        if child is not None:
            return "".join(child.itertext())
    return ""


def discussion_id(value):
    match = re.fullmatch(r"https://news\.ycombinator\.com/item\?id=(\d{1,15})", value.strip())
    return int(match[1]) if match and int(match[1]) > 0 else None


def parse_feed(body):
    try:
        if b"\x00" in body or b"<!DOCTYPE" in body.upper() or b"<!ENTITY" in body.upper():
            raise ValueError
        root = ElementTree.fromstring(body)
    except (ElementTree.ParseError, ValueError):
        raise RemoteError("RSS/Atom feed is malformed or contains an unsafe declaration") from None
    nodes = root.findall(".//{*}item") + root.findall(".//{*}entry")
    result = []
    for node in nodes[:100]:
        try:
            title = re.sub(r"^Show HN:\s*", "", plain_text(child_text(node, ("title",))))[:160]
            links = node.findall("{*}link")
            link = next((el.get("href") for el in links
                         if el.get("href") and el.get("rel", "alternate") == "alternate"), None)
            link = link or child_text(node, ("link",))
            description = plain_text(child_text(node, ("description", "summary", "content")))
            if "Article URL:" in description or "Comments URL:" in description:
                description = ""
            description = description[:1500] or title
            if not english_text(title) or not english_text(description):
                continue
            topics, words = classify(f"{title} {description}")
            if not topics:
                continue
            result.append(Article(title, link, description, "Show HN",
                                  parse_date(child_text(node, ("pubDate", "published", "updated"))),
                                  topics, words, pricing_from_text(description),
                                  discussion_id=discussion_id(child_text(node, ("comments", "guid")))))
        except (ValueError, TypeError):
            continue
    return result


def collect_hn_api(warn):
    base = "https://hacker-news.firebaseio.com/v0"
    try:
        story_ids = json.loads(request(f"{base}/showstories.json", timeout=15))
        if not isinstance(story_ids, list):
            raise ValueError
    except (ValueError, UnicodeError, RemoteError):
        warn("Show HN/API: could not read the public story list")
        return []
    result = []
    for story_id in story_ids[:12]:
        if type(story_id) is not int or story_id <= 0:
            continue
        try:
            story = json.loads(request(f"{base}/item/{story_id}.json", timeout=10))
            if not isinstance(story, dict) or story.get("deleted") or story.get("dead"):
                continue
            if story.get("type") != "story":
                continue
            title = re.sub(r"^Show HN:\s*", "", plain_text(story.get("title")))[:160]
            description = plain_text(story.get("text"))[:1500] or title
            topics, words = classify(f"{title} {description}")
            if not topics or not english_text(title) or not english_text(description):
                continue
            stamp = story.get("time")
            published = (parse_date(datetime.fromtimestamp(stamp, timezone.utc).isoformat())
                         if type(stamp) is int else None)
            result.append(Article(title, story.get("url") or
                                  f"https://news.ycombinator.com/item?id={story_id}",
                                  description, "Show HN", published, topics, words,
                                  pricing_from_text(description),
                                  min(1.0, math.log10(max(1, int(story.get("score", 0)))) / 3),
                                  discussion_id=story_id))
        except RemoteError as error:
            warn(f"Show HN/API story: {error}")
        except (ValueError, TypeError, OverflowError, OSError):
            continue
    return result


def collect(warn=print):
    items = {}
    since = (datetime.now(timezone.utc) - timedelta(days=30)).date().isoformat()
    for topic in GITHUB_TOPICS:
        query = urlencode({"q": f"topic:{topic} archived:false fork:false stars:>=20 pushed:>={since}",
                           "sort": "updated", "order": "desc", "per_page": 20})
        try:
            body = request(f"https://api.github.com/search/repositories?{query}",
                           headers={"Accept": "application/vnd.github+json"})
            for item in parse_github(body):
                items.setdefault(item.id, item)
        except RemoteError as error:
            warn(f"GitHub/{topic}: {error}")
    try:
        hn_items = parse_feed(request("https://hnrss.org/show?count=60"))
    except RemoteError as error:
        warn(f"Show HN: {error}")
        hn_items = []
    if not hn_items:
        hn_items = collect_hn_api(warn)
    for item in hn_items:
        items.setdefault(item.id, item)
    return list(items.values())
