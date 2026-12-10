"""Read-only selection preview of earlier public discoveries; never publishes."""

import html
import json
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .bot import render_card
from .model import Article


def open_history(path):
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError("History database not found; no replacement was created")
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)


def is_channel(db):
    return db.execute("SELECT 1 FROM metadata WHERE key IN ('channel_id','channel_role') LIMIT 1").fetchone() is not None


def preview_backfill(private_database, channel_database, selected=(), limit=10):
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Backfill preview limit must be between 1 and 50")
    if len(selected) > 50 or any(not re.fullmatch(r"[0-9a-f]{20}", value) for value in selected):
        raise ValueError("Choose at most 50 candidate IDs printed by backfill-preview")
    selected = list(dict.fromkeys(selected))
    if selected and len(selected) > limit:
        raise ValueError("Selection exceeds the preview limit; increase --limit up to 50")
    private, public = Path(private_database).resolve(), Path(channel_database).resolve()
    if private == public or (private.exists() and public.exists() and private.samefile(public)):
        raise ValueError("Private and channel history must use different files")
    excluded = set()
    if public.exists():
        with closing(open_history(public)) as db:
            if not is_channel(db):
                raise ValueError("Channel history is not marked public; check --channel-db")
            excluded = {row[0] for row in db.execute("SELECT article_id FROM deliveries")}
    with closing(open_history(private)) as db:
        if is_channel(db):
            raise ValueError("Use private delivery history as the backfill source")
        query = ("SELECT a.id,a.payload FROM deliveries d JOIN articles a ON a.id=d.article_id "
                 "WHERE d.state='sent' AND d.message_id IS NOT NULL")
        parameters = []
        if selected:
            query += " AND a.id IN (" + ",".join("?" for _ in selected) + ")"
            parameters.extend(selected)
        query += " ORDER BY d.day DESC,d.slot ASC LIMIT 500"
        candidates = {}
        for item_id, payload in db.execute(query, parameters):
            if item_id in excluded:
                continue
            try:
                item = Article.from_dict(json.loads(payload))
                if item.id != item_id:
                    raise ValueError
                if item.source not in {"GitHub", "Show HN"}:
                    continue
            except (ValueError, KeyError, TypeError, AttributeError):
                raise ValueError("Saved article data is invalid; inspect the history database") from None
            candidates[item_id] = item
            if len(candidates) >= limit:
                break
    if selected:
        if any(item_id not in candidates for item_id in selected):
            raise ValueError("Selected candidates are unavailable, unconfirmed or already reserved in the channel")
        items = [candidates[item_id] for item_id in selected]
    else:
        items = list(candidates.values())
    now = datetime.now(timezone.utc)
    try:
        cards = [render_card(item, "Archive candidate", slot, now, total=len(items))
                 for slot, item in enumerate(items, 1)]
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Saved article data cannot be rendered; inspect the history database") from None
    print(f"Backfill review: {len(items)} candidates. Public source fields only; no private ratings or chat data.")
    for item, card in zip(items, cards):
        print(f"\nCandidate ID: {item.id}")
        print(html.unescape(re.sub(r"<[^>]+>", "", card)))
        print(item.url)
    print("\nPreview only: nothing sent, copied or reserved; both histories opened read-only.")
    print("Scans up to 500 confirmed records; use explicit IDs to review older selections.")
    return 0
