"""Private saved-list replies; the caller authenticates the owner's private chat."""

import html
import re


def bookmark_reply(message, store):
    parts = message["text"].split()
    command = parts[0].split("@")[0]
    if command == "/saved":
        if len(parts) > 2 or (len(parts) == 2 and not re.fullmatch(r"[1-9][0-9]{0,2}", parts[1])):
            raise ValueError("Use /saved or /saved PAGE (1–100).")
        page = int(parts[1]) if len(parts) == 2 else 1
        if page > 100:
            raise ValueError("Choose a saved-list page from 1 to 100.")
        items = store.saved_articles()
        selected = items[(page - 1) * 5:page * 5]
        if not selected:
            return "No bookmarks on this page. Tap 🔖 Save on a personal card; use /saved for page 1."
        lines = [f"🔖 Saved for later — page {page}/{(len(items) + 4) // 5}"]
        for item in selected:
            lines.append(f'<a href="{html.escape(item.url, quote=True)}">{html.escape(item.title)}</a>'
                         f"\nRemove: /unsave {item.id}")
        if page * 5 < len(items):
            lines.append(f"Next: /saved {page + 1}")
        return "\n\n".join(lines)
    if len(parts) > 2:
        raise ValueError("Reply to a personal card with /save or /unsave, or supply its saved-list ID.")
    if len(parts) == 2:
        item_id = parts[1]
    else:
        reply = message.get("reply_to_message")
        message_id = reply.get("message_id") if isinstance(reply, dict) else None
        if type(message_id) is not int or message_id <= 0:
            raise ValueError("Reply to a personal card with /save or /unsave, or tap 🔖 Save.")
        row = store.db.execute("SELECT article_id FROM deliveries WHERE state='sent' "
                               "AND message_id=?", (message_id,)).fetchone()
        if row is None:
            raise ValueError("Reply to one of your confirmed personal cards.")
        item_id = row[0]
    store.set_bookmark(item_id, command == "/save")
    return "🔖 Saved for later. Use /saved to view bookmarks." if command == "/save" else "Bookmark removed."
