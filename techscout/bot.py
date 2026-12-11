"""Telegram presentation, delivery, and owner-only feedback handling."""

import html
import json
import os
import sqlite3
import re
import time
from datetime import datetime, timezone

from .descriptions import excerpt, is_setup_note, prepare_digest
from .glossary import term_notes
from .model import Article, tehran_day
from .network import RemoteError, request
from .welcome import archive_welcome
from .topics import TOPICS, topic_tags
from .archive import archive_text
from .sources import plain_text
from .bookmarks import bookmark_reply
from .filters import filter_reply, private_items
from .weekly import weekly_text


class Telegram:
    def __init__(self, token):
        if not isinstance(token, str) or not re.fullmatch(r"\d{5,20}:[A-Za-z0-9_-]{20,100}", token):
            raise ValueError("Set a valid TELEGRAM_BOT_TOKEN in your environment; never in a file")
        self._token = token

    def call(self, method, **payload):
        if method not in {"sendMessage", "getUpdates", "getMe", "getWebhookInfo",
                          "answerCallbackQuery", "editMessageReplyMarkup", "getChat", "getChatMember",
                          "pinChatMessage", "editMessageText"}:
            raise ValueError("Unsupported Telegram operation")
        body = request(f"https://api.telegram.org/bot{self._token}/{method}", payload=payload,
                       timeout=45 if method == "getUpdates" else 30)
        try:
            response = json.loads(body)
            if not isinstance(response, dict) or type(response.get("ok")) is not bool:
                raise ValueError
            if not response["ok"]:
                code = response.get("error_code", "unknown")
                code = code if type(code) is int else "unknown"
                parameters = response.get("parameters") or {}
                delay = parameters.get("retry_after", 10) if isinstance(parameters, dict) else 10
                delay = max(1, min(3600, delay)) if type(delay) is int else 10
                raise RemoteError(f"Telegram rejected {method} (code {code})",
                                  definite=True, retry_after=delay, status_code=code)
            return response["result"]
        except (ValueError, KeyError, UnicodeError):
            raise RemoteError("Telegram returned an invalid response") from None


def keyboard(item_id):
    return {"inline_keyboard": [[
        {"text": "👍 Like", "callback_data": f"vote:{item_id}:1"},
        {"text": "😐 Neutral", "callback_data": f"vote:{item_id}:0"},
        {"text": "👎 Dislike", "callback_data": f"vote:{item_id}:-1"},
    ], [{"text": "🔖 Save", "callback_data": f"save:{item_id}"}]]}


def render_card(item, now):
    explanation = excerpt(item.details or item.summary) or plain_text(item.title)
    description = f"<b>What it does:</b> {html.escape(explanation)}"
    if item.use_case and not is_setup_note(item.use_case):
        description += f"\n\n<b>Use it for:</b> {html.escape(excerpt(item.use_case, 320, 2))}"
    elif not item.details and item.summary.casefold().rstrip(".") == item.title.casefold().rstrip("."):
        description += "\n<i>Limited source detail — no reliable practical example was provided.</i>"
    if item.published:
        age = max(0, (now - item.published).days)
        label = "Repo created" if item.source == "GitHub" else "Shared"
        date = f"{label} {item.published.date().isoformat()}"
        if age > 30:
            date = f"Older gem · {date}"
    else:
        date = "Date unverified"
    card = (f"<b>{html.escape(item.title)}</b>\n\n"
            f"{description}\n\n"
            f"{html.escape(item.source)} · {html.escape(date)}\n"
            f"{html.escape(item.pricing)}\n"
            f'<a href="{html.escape(item.url, quote=True)}">Open project / source</a>')
    tags = topic_tags(item.topics)
    if tags:
        card += "\n\n" + " ".join(tags)
    visible = html.unescape(re.sub(r"<[^>]+>", "", card))
    available = 4096 - len(visible.encode("utf-16-le")) // 2 - 32
    notes = term_notes(visible, budget=min(1800, available))
    if notes:
        card += f"\n\n<blockquote expandable><b>Terms explained</b>\n{notes}</blockquote>"
    return card


def deliver_digest(store, telegram, owner, now=None, *, pause=time.sleep, channel_id=None,
                   reviewed_cards=None):
    now = now or datetime.now(timezone.utc)
    day = tehran_day(now)
    if channel_id is None:
        store.require_private()
    else:
        store.bind_channel(channel_id)
        if store.get_meta("publishing_paused", "0") != "0":
            raise ValueError("Channel publishing is paused; use /resume before a fresh preview")
    store.bind_owner(owner)
    rows = store.deliveries(day)
    if not rows:
        profile = store.profile() if channel_id is None else {}
        items = private_items(store) if channel_id is None else store.articles()
        picks = prepare_digest(items, profile, store.seen(), now)
        store.add_articles([item for item, _ in picks])
        rows = store.plan(day, picks)
    sent = 0
    if reviewed_cards is not None and any(row["slot"] not in reviewed_cards for row in rows):
        raise ValueError("Reviewed cards do not match the daily plan; obtain a fresh preview")
    for row in rows:
        if row["state"] == "sent":
            continue
        if row["state"] in ("sending", "uncertain"):
            raise ValueError(f"Delivery {day}/{row['slot']} is uncertain; inspect Telegram "
                             "and resolve it before retrying (see docs/setup.md)")
        if not store.claim(day, row["slot"], channel=channel_id is not None):
            raise ValueError("Another process claimed this delivery or channel publishing is paused; stopping")
        item = Article.from_dict(json.loads(row["payload"]))
        try:
            payload = {"chat_id": owner if channel_id is None else channel_id,
                       "text": (reviewed_cards[row["slot"]] if reviewed_cards is not None
                                else render_card(item, now)),
                       "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}}
            if channel_id is None:
                payload["reply_markup"] = keyboard(item.id)
            result = telegram.call("sendMessage", **payload)
            if not isinstance(result, dict) or type(result.get("message_id")) is not int:
                raise RemoteError("Telegram did not confirm the delivered message ID")
            if channel_id is not None:
                chat = result.get("chat")
                if not isinstance(chat, dict) or chat.get("id") != channel_id or chat.get("type") != "channel":
                    raise RemoteError("Telegram did not confirm the destination channel")
        except RemoteError as error:
            store.finish(day, row["slot"], "queued" if error.definite else "uncertain")
            raise
        store.finish(day, row["slot"], "sent", result["message_id"])
        sent += 1
        pause(1.1)
    return sent


def owner_message(message, owner):
    if not isinstance(message, dict):
        return False
    chat, sender = message.get("chat"), message.get("from")
    return (isinstance(chat, dict) and chat.get("type") == "private" and chat.get("id") == owner
            and isinstance(sender, dict) and sender.get("id") == owner)


def handle_update(update, store, telegram, owner, *, controls=None, channel_db=None):
    if not isinstance(update, dict) or store.is_channel:
        return
    callback = update.get("callback_query")
    if isinstance(callback, dict):
        sender, message = callback.get("from"), callback.get("message")
        if not isinstance(sender, dict) or sender.get("id") != owner or not isinstance(message, dict):
            return
        chat = message.get("chat")
        if not isinstance(chat, dict) or chat.get("type") != "private" or chat.get("id") != owner:
            return
        data = callback.get("data")
        match = re.fullmatch(r"vote:([0-9a-f]{20}):(-1|0|1)", data) if isinstance(data, str) else None
        saved = re.fullmatch(r"save:([0-9a-f]{20})", data) if isinstance(data, str) else None
        callback_id = callback.get("id")
        if (not (match or saved) or not isinstance(callback_id, str)
                or not 1 <= len(callback_id) <= 200):
            return
        item_id = match[1] if match else saved[1]
        if not store.was_delivered(item_id, message.get("message_id")):
            return
        if saved:
            try:
                store.set_bookmark(item_id, True)
                text = "🔖 Saved for later. Use /saved to view bookmarks."
            except (ValueError, sqlite3.Error, OSError):
                text = "Bookmark unavailable. Use /saved; if full, remove a bookmark first."
            telegram.call("answerCallbackQuery", callback_query_id=callback_id, text=text)
            return
        value = match[2]
        store.vote(item_id, int(value))
        text = {"1": "👍 Saved — more like this.",
                "0": "😐 Saved — neutral. No like or dislike counted.",
                "-1": "👎 Saved — fewer like this."}[value]
        telegram.call("answerCallbackQuery", callback_query_id=callback_id, text=text)
        return
    message = update.get("message")
    if not isinstance(message, dict):
        return
    sender = message.get("from")
    user = sender.get("id") if isinstance(sender, dict) else None
    chat = message.get("chat")
    if (type(user) is not int or not 0 < user < 2**63 or not isinstance(chat, dict)
            or type(chat.get("id")) is not int or not owner_message(message, user)):
        return
    text = message.get("text", "")
    if not isinstance(text, str):
        return
    command = text.split(maxsplit=1)[0].split("@")[0] if text.strip() else ""
    if command in ("/topics", "/index", "/search", "/latest"):
        if command == "/topics":
            reply = "Browse TechScout topics:\n" + "\n".join(
                f"{tag} — /index {key}" for key, tag in TOPICS.items())
        else:
            parts = text.split(maxsplit=1)
            argument = parts[1] if len(parts) == 2 else None
            try:
                if command == "/search" and not argument:
                    raise ValueError("Missing search query")
                if command == "/latest" and argument:
                    raise ValueError("Latest has no arguments")
                reply = archive_text(channel_db or os.environ.get("TECHSCOUT_CHANNEL_DB", "data/channel.sqlite3"),
                                     topic=argument if command == "/index" else None, limit=5,
                                     query=argument if command == "/search" else None,
                                     latest=command == "/latest")
            except (ValueError, sqlite3.Error, OSError):
                reply = ("Archive unavailable for this request. Use /latest without arguments, "
                         "/search WORDS (1–80 characters, up to 8 words), or /topics.")
        telegram.call("sendMessage", chat_id=user, text=reply,
                      link_preview_options={"is_disabled": True})
        return
    if command == "/archive":
        welcome = archive_welcome(os.environ.get("TECHSCOUT_CHANNEL", ""))
        if welcome:
            telegram.call("sendMessage", chat_id=user, **welcome)
        return
    if user != owner:
        welcome = archive_welcome(os.environ.get("TECHSCOUT_CHANNEL", ""))
        if command in ("/start", "/help") and welcome:
            telegram.call("sendMessage", chat_id=user, **welcome)
        return
    if command == "/weekly":
        try:
            reply = weekly_text(channel_db or os.environ.get("TECHSCOUT_CHANNEL_DB", "data/channel.sqlite3"),
                                text.split()[1:])
        except (ValueError, KeyError, TypeError, AttributeError, sqlite3.Error, OSError):
            reply = "Weekly preview unavailable. Use /weekly, then up to five candidate IDs from that draft."
        telegram.call("sendMessage", chat_id=owner, text=reply,
                      link_preview_options={"is_disabled": True})
        return
    if command in ("/filters", "/filter"):
        try:
            reply = filter_reply(text, store)
        except ValueError as error:
            reply = str(error)
        except (sqlite3.Error, OSError):
            reply = "Filter settings unavailable. Check the local database and permissions."
        telegram.call("sendMessage", chat_id=owner, text=reply,
                      link_preview_options={"is_disabled": True})
        return
    if command in ("/save", "/saved", "/unsave"):
        try:
            reply = bookmark_reply(message, store)
        except ValueError:
            reply = "Bookmark request unavailable. Reply to a personal card with /save or /unsave; " \
                    "use /saved or /saved PAGE (1–100). If full, remove an existing bookmark."
        except (sqlite3.Error, OSError, KeyError, TypeError):
            reply = "Saved collection unavailable. Check local state and permissions before retrying."
        telegram.call("sendMessage", chat_id=owner, text=reply, parse_mode="HTML",
                      link_preview_options={"is_disabled": True})
        return
    if controls is not None and controls.handle(message):
        return
    if command in ("/start", "/help"):
        telegram.call("sendMessage", chat_id=owner, text=(
            "TechScout is ready. Each day at 9 AM Tehran time: 3 matched picks and 2 discoveries. "
            "Tap 👍 Like, 😐 Neutral or 👎 Dislike. Neutral clears an earlier vote without "
            "counting for or against the topic. You can change your vote; repeated taps count once. "
            "Unrated cards stay neutral. "
            "Daily delivery requires the VPS timer to be enabled. "
            "Owner channel controls: /preview, /publish, /pause, /resume, /status. "
            "Preview is private; manual chat publishing needs confirmation and operator enablement. "
            "Archive: /latest or /search WORDS. Weekly draft: /weekly. Private filters: /filters or /filter reset. "
            "Bookmarks: tap 🔖 Save or reply /save to a personal card; /saved lists bookmarks, "
            "/unsave removes one. Saving does not change ratings."))


def listen(store, telegram, owner, *, controls=None, channel_db=None):
    store.require_private()
    store.bind_owner(owner)
    webhook = telegram.call("getWebhookInfo")
    if not isinstance(webhook, dict) or webhook.get("url"):
        raise ValueError("This bot has a webhook or invalid configuration; use a fresh bot "
                         "or remove its webhook before starting this listener")
    print("Listening for owner commands and votes. Press Ctrl+C to stop.", flush=True)
    while True:
        try:
            updates = telegram.call("getUpdates", offset=int(store.get_meta("offset", "0")),
                                    timeout=30, allowed_updates=["message", "callback_query"])
            if not isinstance(updates, list):
                raise RemoteError("Telegram returned an invalid update list")
            for update in updates:
                if not isinstance(update, dict) or type(update.get("update_id")) is not int:
                    continue
                if update["update_id"] < int(store.get_meta("offset", "0")):
                    continue
                handle_update(update, store, telegram, owner, controls=controls, channel_db=channel_db)
                store.set_meta("offset", update["update_id"] + 1)
        except RemoteError as error:
            if error.status_code == 409:
                raise ValueError("Conflict: another listener is using this bot, or a webhook was enabled. "
                                 "Stop the other copy, then restart this one. Polling stopped; no automatic retry.") from None
            print(f"Listener: {error}; retrying in {error.retry_after}s", flush=True)
            time.sleep(error.retry_after)
