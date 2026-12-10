"""Read-only index snapshots of confirmed channel posts, without public edits."""

import json
from collections import Counter
from contextlib import closing
from pathlib import Path

from .history import is_channel, open_history
from .model import Article
from .sources import plain_text
from .topics import TOPICS, topic_filter, topic_tags


def archive_text(database, *, topic=None, limit=20, query=None, latest=False):
    topic = topic_filter(topic)
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Archive preview limit must be between 1 and 50")
    words = []
    if query is not None:
        if (not isinstance(query, str) or not 1 <= len(query.strip()) <= 80
                or any(ord(char) < 32 for char in query) or len(query.split()) > 8):
            raise ValueError("Search needs 1–80 characters and at most eight words")
        query = query.strip()
        words = query.casefold().split()
    posts = []
    if Path(database).exists():
        with closing(open_history(database)) as db:
            if not is_channel(db):
                raise ValueError("Use the public channel database for the archive index")
            rows = db.execute(
                "SELECT a.id,a.payload,d.message_id FROM deliveries d JOIN articles a "
                "ON a.id=d.article_id WHERE d.state='sent' AND d.message_id IS NOT NULL "
                "ORDER BY d.day DESC,d.slot " + ("DESC" if latest or words else "ASC") +
                " LIMIT 500").fetchall()
            if rows:
                bound = db.execute("SELECT value FROM metadata WHERE key='channel_id'").fetchone()
                try:
                    channel_id = int(bound[0])
                    internal_id = -channel_id - 1_000_000_000_000
                    if not -(2**63) <= channel_id < 0 or internal_id <= 0:
                        raise ValueError
                except (TypeError, ValueError):
                    raise ValueError("Archive history needs a valid bound channel ID before linking posts") from None
                for item_id, payload, message_id in rows:
                    try:
                        item = Article.from_dict(json.loads(payload))
                        if item.id != item_id or type(message_id) is not int or message_id <= 0:
                            raise ValueError
                        if item.source not in {"GitHub", "Show HN"} or (topic and topic not in item.topics):
                            continue
                        searchable = " ".join((item.title, item.summary, item.details, item.use_case,
                                               " ".join(item.topics), " ".join(topic_tags(item.topics)))).casefold()
                        if words and not all(word in searchable for word in words):
                            continue
                        tags = topic_tags(item.topics)
                        title = plain_text(item.title)[:200]
                    except (ValueError, KeyError, TypeError, AttributeError):
                        raise ValueError("Saved public post data is invalid; inspect channel history") from None
                    posts.append((title, f"https://t.me/c/{internal_id}/{message_id}", tags))
                    if len(posts) >= limit:
                        break
    counts = Counter(tag for _, _, tags in posts for tag in tags)
    heading = "TechScout archive search" if words else (
        "TechScout latest channel posts" if latest else "TechScout archive index")
    lines = [heading + "\n"]
    if words:
        lines.append(f"Search: {query}")
    lines.append("Topics in this page:")
    for tag in TOPICS.values():
        lines.append(f"{tag}: {counts[tag]}")
    lines.append(f"\nShowing {len(posts)} confirmed channel posts.")
    if not posts:
        lines.append("No confirmed channel posts match this view. The archive is being prepared.")
    for title, url, tags in posts:
        lines.append(f"\n- {title}\n  {url}\n  {' '.join(tags) or 'Uncategorized'}")
    lines.append("\nRead-only snapshot; nothing posted, pinned or changed. Scans at most 500 confirmed records.")
    return "\n".join(lines)


def preview_archive(database, *, topic=None, limit=20, query=None, latest=False):
    print(archive_text(database, topic=topic, limit=limit, query=query, latest=latest))
    return 0
