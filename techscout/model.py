"""Validated article data shared by collection, selection, and delivery."""

import hashlib
import ipaddress
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


TOPIC_WORDS = {
    "websites": {"web", "website", "frontend", "backend", "javascript", "typescript",
                 "react", "css", "nextjs", "web-development", "browser"},
    "ai": {"ai", "llm", "llms", "inference", "agent", "agents", "machine-learning",
           "artificial-intelligence", "transformer", "ollama", "model", "models"},
    "automation": {"automation", "automate", "workflow", "workflows", "scripting",
                   "scraper", "bot", "bots", "scheduler"},
    "mobile": {"mobile", "android", "ios", "flutter", "swift", "kotlin", "react-native"},
    "hardware": {"hardware", "gpu", "cpu", "raspberry", "arduino", "firmware", "fpga",
                 "microcontroller", "embedded", "risc-v"},
    "security": {"security", "encryption", "privacy", "authentication", "password", "vpn"},
    "developer-tools": {"developer-tools", "developer", "cli", "terminal", "debugger",
                        "compiler", "editor", "git", "programming", "sdk", "api", "code"},
    "data": {"database", "sqlite", "postgres", "postgresql", "analytics", "sql", "data"},
}
STOP_WORDS = set("the and for with that this your from into using use new tool tools project "
                 "open source build built make more can you not are has have its our show "
                 "how what which all any will just about than also simple free based".split())


def canonical_url(value: str) -> str:
    if not isinstance(value, str) or len(value) > 2048 or any(ord(c) < 33 for c in value):
        raise ValueError("Invalid article URL")
    parts = urlsplit(value)
    host = (parts.hostname or "").lower()
    if parts.scheme not in ("http", "https") or not host or parts.username or parts.password:
        raise ValueError("Article URL must be a public HTTP(S) link")
    if host == "localhost" or "." not in host or host.endswith((".local", ".internal")):
        raise ValueError("Article URL must be public")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and not address.is_global:
        raise ValueError("Article URL must be public")
    port = parts.port
    netloc = host if port in (None, 80 if parts.scheme == "http" else 443) else f"{host}:{port}"
    path = parts.path.rstrip("/")
    if host in ("github.com", "www.github.com"):
        netloc, path = "github.com", path.lower().removesuffix(".git")
    query = [(key, val) for key, val in parse_qsl(parts.query, keep_blank_values=True)
             if not key.lower().startswith("utm_") and key.lower() not in {"fbclid", "gclid"}]
    return urlunsplit((parts.scheme.lower(), netloc, path, urlencode(sorted(query)), ""))


def classify(text: str, hints=()) -> tuple[tuple[str, ...], tuple[str, ...]]:
    words = set(re.findall(r"[a-z][a-z0-9+#.-]*", text.lower())) | set(hints)
    topics = tuple(sorted(topic for topic, terms in TOPIC_WORDS.items() if words & terms))
    keywords = tuple(sorted(word for word in words if 3 <= len(word) <= 35
                            and word not in STOP_WORDS)[:60])
    return topics, keywords


def english_text(text):
    letters = [char for char in text if char.isalpha()]
    # shortcut: script filtering is not translation; add a language model if Latin-language errors matter.
    return bool(letters) and sum(char.isascii() for char in letters) / len(letters) >= 0.95


def is_tech_item(item):
    text = f"{item.title} {item.summary}".lower()
    finance_listing = re.search(r"\bbank (?:bonuses|bonus|accounts?)\b|"
                                r"\b(?:checking|savings) accounts?\b|\baffiliate payouts?\b", text)
    engineering = re.search(r"\b(?:apis?|sdk|library|libraries|framework|source code|"
                            r"open.source|firmware|compiler|debugger)\b", text)
    # Broad website/data tags alone do not make a financial promotion a technology discovery.
    return not finance_listing or bool(engineering)


@dataclass(frozen=True)
class Article:
    title: str
    url: str
    summary: str
    source: str
    published: datetime | None
    topics: tuple[str, ...]
    keywords: tuple[str, ...]
    pricing: str = "Pricing unverified"
    quality: float = 0.0
    details: str = ""
    use_case: str = ""
    discussion_id: int | None = None

    def __post_init__(self):
        object.__setattr__(self, "url", canonical_url(self.url))
        if not self.title.strip() or len(self.title) > 300 or len(self.summary) > 2000:
            raise ValueError("Invalid article text length")
        if self.published is not None and self.published.tzinfo is None:
            raise ValueError("Publication date must have a timezone")
        if any(not isinstance(text, str) or len(text) > 1800
               for text in (self.details, self.use_case)):
            raise ValueError("Invalid source detail length")
        if self.discussion_id is not None and (type(self.discussion_id) is not int
                                               or not 0 < self.discussion_id < 2**63):
            raise ValueError("Invalid Hacker News discussion ID")

    @property
    def id(self):
        return hashlib.sha256(self.url.encode()).hexdigest()[:20]

    @property
    def features(self):
        return tuple(f"topic:{topic}" for topic in self.topics) + tuple(
            f"word:{word}" for word in self.keywords)

    def to_dict(self):
        result = asdict(self)
        result["published"] = self.published.isoformat() if self.published else None
        return result

    @classmethod
    def from_dict(cls, data):
        data = dict(data)
        data["published"] = datetime.fromisoformat(data["published"]) if data["published"] else None
        data["topics"] = tuple(data["topics"])
        data["keywords"] = tuple(data["keywords"])
        return cls(**data)


def tehran_day(now=None):
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    try:
        zone = ZoneInfo("Asia/Tehran")
    except ZoneInfoNotFoundError:
        # shortcut: Windows without IANA data uses Iran's current +03:30; add tzdata if DST returns.
        zone = timezone(timedelta(hours=3, minutes=30))
    return (now or datetime.now(timezone.utc)).astimezone(zone).date().isoformat()
