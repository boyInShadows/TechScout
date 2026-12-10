"""Offline smoke journey with fictional cards and an isolated database."""

import json
from dataclasses import replace
from datetime import datetime, timezone
from xml.etree import ElementTree

from .bot import deliver_digest, handle_update
from .model import Article, tehran_day
from .sources import parse_feed, plain_text
from .store import Store


class DemoTelegram:
    def __init__(self):
        self.cards = []

    def call(self, method, **payload):
        if method == "sendMessage":
            self.cards.append(payload)
            return {"message_id": len(self.cards)}
        if method == "answerCallbackQuery":
            return True
        raise AssertionError(f"Unexpected demo operation: {method}")


def run_demo():
    now = datetime.now(timezone.utc)
    channel = ElementTree.Element("rss")
    samples = [
        ("SiteSprout website starter", "A web starter for building small sites"),
        ("LocalLens AI toolkit", "An AI toolkit for running local models"),
        ("FlowPilot automation builder", "An automation tool for repetitive tasks"),
        ("PocketCanvas mobile kit", "An Android app starter with reusable screens"),
        ("TinyBoard hardware debugger", "Inspect and debug an embedded hardware project"),
        ("ShieldBox privacy helper", "A security toolkit for checking privacy settings"),
        ("DataFern database viewer", "Explore a local SQLite database"),
        ("TermLeaf terminal helper", "A developer CLI for browsing project files"),
    ]
    for number, (title, description) in enumerate(samples):
        node = ElementTree.SubElement(channel, "item")
        for key, value in {"title": title, "description": description,
                           "link": f"https://example.com/fictional/{number}",
                           "pubDate": now.isoformat()}.items():
            ElementTree.SubElement(node, key).text = value
    items = [replace(item, source="Demo (fictional)")
             for item in parse_feed(ElementTree.tostring(channel))]
    store = Store(":memory:")
    try:
        store.bind_owner(123)
        store.add_articles(items)
        telegram = DemoTelegram()
        assert deliver_digest(store, telegram, 123, now, pause=lambda _: None) == 5
        assert deliver_digest(store, telegram, 123, now, pause=lambda _: None) == 0
        rows = store.deliveries(tehran_day(now))
        row = rows[0]
        update = {"callback_query": {"id": "demo-vote", "from": {"id": 123},
                  "data": f"vote:{row['article_id']}:1", "message": {
                      "message_id": row["message_id"], "chat": {"id": 123, "type": "private"}}}}
        handle_update(update, store, telegram, 123)
        original_profile = store.profile()
        assert original_profile
        handle_update(update, store, telegram, 123)
        assert store.profile() == original_profile
        update["callback_query"]["data"] = f"vote:{row['article_id']}:-1"
        handle_update(update, store, telegram, 123)
        item = Article.from_dict(json.loads(row["payload"]))
        assert all(store.profile()[feature] < 0 for feature in item.features)
        seen = store.seen()
        update["callback_query"]["data"] = f"vote:{row['article_id']}:0"
        handle_update(update, store, telegram, 123)
        handle_update(update, store, telegram, 123)
        assert store.profile() == {}
        assert store.seen() == seen
        assert deliver_digest(store, telegram, 123, now, pause=lambda _: None) == 0
        for card in telegram.cards:
            print(plain_text(card["text"]))
            print()
        print("Smoke passed: 5 fictional cards (3 matched + 2 discoveries), no duplicate "
              "delivery, like/dislike replacement and neutral reset, isolated SQLite; "
              "no network or credentials.")
    finally:
        store.close()
