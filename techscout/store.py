"""SQLite state; votes replace previous votes, and sends have durable claims."""

import json
import math
import sqlite3
from collections import Counter
from pathlib import Path

from .model import Article


class Store:
    def __init__(self, path):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS articles (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS votes (
                article_id TEXT PRIMARY KEY REFERENCES articles(id),
                value INTEGER NOT NULL CHECK(value IN (-1, 1)));
            CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS deliveries (
                day TEXT NOT NULL, slot INTEGER NOT NULL,
                article_id TEXT NOT NULL UNIQUE REFERENCES articles(id),
                kind TEXT NOT NULL CHECK(kind IN ('Matched','Discovery')),
                state TEXT NOT NULL DEFAULT 'queued'
                    CHECK(state IN ('queued','sending','sent','uncertain')),
                message_id INTEGER, PRIMARY KEY(day, slot));
        """)

    def close(self):
        self.db.close()

    def get_meta(self, key, default=None):
        row = self.db.execute("SELECT value FROM metadata WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def set_meta(self, key, value):
        with self.db:
            self.db.execute("INSERT INTO metadata VALUES (?, ?) ON CONFLICT(key) "
                            "DO UPDATE SET value=excluded.value", (key, str(value)))

    def bind_owner(self, owner):
        if isinstance(owner, bool) or not isinstance(owner, int) or owner <= 0:
            raise ValueError("Owner must be a positive private Telegram user ID")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO metadata VALUES ('owner', ?)", (str(owner),))
        if self.get_meta("owner") != str(owner):
            raise ValueError("Database belongs to a different owner; use a separate database")

    def add_articles(self, items):
        with self.db:
            self.db.executemany("INSERT INTO articles VALUES (?, ?) ON CONFLICT(id) "
                                "DO UPDATE SET payload=excluded.payload",
                                [(item.id, json.dumps(item.to_dict())) for item in items])

    def articles(self):
        return [Article.from_dict(json.loads(row[0]))
                for row in self.db.execute("SELECT payload FROM articles ORDER BY id")]

    def seen(self):
        return {row[0] for row in self.db.execute("SELECT article_id FROM deliveries")}

    def vote(self, article_id, value):
        if type(value) is not int or value not in (-1, 0, 1):
            raise ValueError("Vote must be -1, 0 or 1")
        with self.db:
            if value == 0:
                self.db.execute("DELETE FROM votes WHERE article_id=?", (article_id,))
            else:
                self.db.execute("INSERT INTO votes VALUES (?, ?) ON CONFLICT(article_id) "
                                "DO UPDATE SET value=excluded.value", (article_id, value))

    def profile(self):
        totals, counts = Counter(), Counter()
        rows = self.db.execute("SELECT a.payload, v.value FROM votes v "
                               "JOIN articles a ON a.id=v.article_id")
        for payload, vote in rows:
            for feature in set(Article.from_dict(json.loads(payload)).features):
                totals[feature] += vote
                counts[feature] += 1
        return {feature: max(-2, min(2, value / math.sqrt(counts[feature])))
                for feature, value in totals.items()}

    def plan(self, day, picks):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if not self.db.execute("SELECT 1 FROM deliveries WHERE day=?", (day,)).fetchone():
                self.db.executemany(
                    "INSERT INTO deliveries(day,slot,article_id,kind) VALUES (?,?,?,?)",
                    [(day, slot, item.id, kind) for slot, (item, kind) in enumerate(picks, 1)],
                )
        return self.deliveries(day)

    def deliveries(self, day):
        rows = self.db.execute("SELECT d.*, a.payload FROM deliveries d JOIN articles a "
                               "ON a.id=d.article_id WHERE d.day=? ORDER BY d.slot", (day,))
        return [dict(row) for row in rows]

    def claim(self, day, slot):
        with self.db:
            result = self.db.execute("UPDATE deliveries SET state='sending' "
                                     "WHERE day=? AND slot=? AND state='queued'", (day, slot))
        return result.rowcount == 1

    def finish(self, day, slot, state, message_id=None):
        if state not in {"sent", "queued", "uncertain"}:
            raise ValueError("Invalid delivery state")
        with self.db:
            self.db.execute("UPDATE deliveries SET state=?, message_id=? WHERE day=? AND slot=?",
                            (state, message_id, day, slot))

    def was_delivered(self, article_id, message_id):
        return self.db.execute("SELECT 1 FROM deliveries WHERE article_id=? "
                               "AND state='sent' AND message_id=?",
                               (article_id, message_id)).fetchone() is not None

    def resolve(self, day, slot, action):
        if action not in {"skip", "retry"}:
            raise ValueError("Resolution must be skip or retry")
        with self.db:
            result = self.db.execute(
                "UPDATE deliveries SET state=?, message_id=NULL WHERE day=? AND slot=? "
                "AND state IN ('uncertain','sending')",
                ("sent" if action == "skip" else "queued", day, slot),
            )
            if result.rowcount != 1:
                raise ValueError("Only an uncertain delivery can be resolved")
