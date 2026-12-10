"""Owner-only shared-feed review, explicit approval and persistent channel pause."""

import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .bot import deliver_digest, owner_message, render_card
from .channel import channel_target, check_channel
from .descriptions import prepare_digest
from .history import is_channel, open_history
from .model import Article, tehran_day
from .network import RemoteError
from .sources import collect
from .store import Store


COMMANDS = {"/preview", "/publish", "/pause", "/resume", "/status"}
ROW_FIELDS = ("slot", "article_id", "kind", "state", "message_id", "payload")


def reviewed_rows(rows):
    return [{key: row[key] for key in ROW_FIELDS} for row in rows]


class OwnerControls:
    def __init__(self, private, telegram, owner, database, target, *, clock=None):
        self.private, self.telegram, self.owner = private, telegram, owner
        self.database, self.target = str(database), target
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    def reply(self, text, *, card=False):
        payload = {"parse_mode": "HTML"} if card else {}
        self.telegram.call("sendMessage", chat_id=self.owner, text=text,
                           link_preview_options={"is_disabled": True}, **payload)

    def validate_path(self):
        self.private.require_private()
        if self.private.get_meta("owner") != str(self.owner):
            raise ValueError("Private state must belong to the configured owner")
        target = channel_target(self.target)
        path = Path(self.database).resolve()
        private_file = self.private.db.execute("PRAGMA database_list").fetchone()[2]
        if self.database == ":memory:":
            raise ValueError("Use a persistent channel database")
        if private_file:
            private_path = Path(private_file).resolve()
            if path == private_path or (path.exists() and path.samefile(private_path)):
                raise ValueError("Use a separate channel database")
        return str(target).casefold()

    def open_store(self):
        target = self.validate_path()
        store = Store(self.database)
        try:
            store.bind_channel()
            store.bind_owner(self.owner)
            previous = store.get_meta("control_target", target)
            if previous != target:
                raise ValueError("Configured channel changed; review configuration locally")
            store.set_meta("control_target", target)
            return store
        except Exception:
            store.close()
            raise

    def handle(self, message):
        if not owner_message(message, self.owner):
            return False
        text = message.get("text")
        if not isinstance(text, str) or not text.strip():
            return False
        parts = text.split()
        command = parts[0].split("@")[0]
        if command not in COMMANDS:
            return False
        try:
            if len(text) > 100 or (command != "/publish" and len(parts) != 1):
                self.reply("Use /preview, /publish, /pause, /resume or /status without extra arguments.")
            elif command == "/status":
                self.status()
            elif command == "/preview":
                self.preview()
            elif command == "/publish":
                self.publish(parts[1:])
            else:
                with closing(self.open_store()) as store:
                    with store.db:
                        store.db.execute("INSERT INTO metadata VALUES ('publishing_paused', ?) "
                                         "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                                         ("1" if command == "/pause" else "0",))
                        store.db.execute("DELETE FROM metadata WHERE key='owner_draft'")
                self.reply("Channel publishing paused; private feedback still works."
                           if command == "/pause" else
                           "Channel publishing not paused. Nothing sent or scheduled; "
                           "chat publishing still needs operator enablement and a fresh /preview.")
        except RemoteError:
            self.reply("Channel operation failed. Check /status and inspect the channel before "
                       "retrying. An uncertain delivery needs manual resolution; no blind retry.")
        except (ValueError, KeyError, TypeError, sqlite3.Error, OSError):
            self.reply("Channel controls unavailable for this request. Check configuration locally, "
                       "then use /status or a fresh /preview. Nothing is retried automatically.")
        return True

    def status(self):
        target = self.validate_path()
        counts, paused, draft = {}, False, False
        if Path(self.database).exists():
            with closing(open_history(self.database)) as db:
                if not is_channel(db):
                    raise ValueError("Not public history")
                meta = dict(db.execute("SELECT key,value FROM metadata"))
                if meta.get("owner", str(self.owner)) != str(self.owner):
                    raise ValueError("Different owner")
                if meta.get("control_target", target) != target:
                    raise ValueError("Configured channel changed")
                paused = meta.get("publishing_paused", "0") != "0"
                draft = bool(meta.get("owner_draft"))
                counts = dict(db.execute("SELECT state,COUNT(*) FROM deliveries WHERE day=? "
                                         "GROUP BY state", (tehran_day(self.clock()),)))
        gate = "enabled" if os.environ.get("TECHSCOUT_CHAT_PUBLISH_ENABLED") == "1" else "disabled"
        coupled = "enabled" if os.environ.get("TECHSCOUT_CHANNEL_WITH_DIGEST") == "1" else "disabled"
        summary = ", ".join(f"{key}: {value}" for key, value in sorted(counts.items())) or "none"
        self.reply(f"Channel publishing: {'paused' if paused else 'not paused'}.\n"
                   f"Chat publication: {gate}.\nToday's channel deliveries: {summary}.\n"
                   f"Channel stage with digest: {coupled} (configuration, not a running timer).\n"
                   f"Stored preview: {'present (may be expired)' if draft else 'none'}.\n"
                   "VPS/timer: not checked; no scheduling is activated by these commands.\n"
                   "These controls affect the shared channel, not your personal feed.")

    def preview(self):
        self.validate_path()
        channel_id = check_channel(self.telegram, self.target)
        now = self.clock()
        day = tehran_day(now)
        with closing(self.open_store()) as store:
            store.bind_channel(channel_id)
            store.set_meta("owner_draft", "")
            rows = store.deliveries(day)
            planned = bool(rows)
            if any(row["state"] in ("sending", "uncertain") for row in rows):
                self.reply("An uncertain channel delivery needs inspection and manual resolution first.")
                return
            if rows and all(row["state"] == "sent" for row in rows):
                self.reply("Today's channel batch is already finished; no pending cards to preview.")
                return
            warnings = []
            if not rows:
                items = collect(warnings.append)
                store.add_articles(items)
                picks = prepare_digest(store.articles(), {}, store.seen(), now, warnings.append)
                rows = [{"slot": slot, "article_id": item.id, "kind": kind, "state": "queued",
                         "message_id": None, "payload": json.dumps(item.to_dict())}
                        for slot, (item, kind) in enumerate(picks, 1)]
            cards = [{"slot": row["slot"], "text": render_card(
                Article.from_dict(json.loads(row["payload"])), now)}
                     for row in rows]
            token = secrets.token_hex(4)
            draft = {"version": 1, "day": day, "channel_id": channel_id,
                     "expires": (now + timedelta(minutes=15)).isoformat(), "token": token,
                     "planned": planned, "rows": reviewed_rows(rows), "cards": cards}
            self.reply(f"PRIVATE CHANNEL PREVIEW — nothing published. Source warnings: {len(warnings)}. "
                       "Only the pending cards below would be published.")
            for row, card in zip(rows, cards):
                if row["state"] != "sent":
                    self.reply(card["text"], card=True)
            store.set_meta("owner_draft", json.dumps(draft))
            self.reply("Preview saved for 15 minutes, until the Tehran date changes at the latest. "
                       "Use /publish to review the explicit confirmation step. "
                       "Manual chat publication needs its own operator enablement.")

    def publish(self, arguments):
        if os.environ.get("TECHSCOUT_CHAT_PUBLISH_ENABLED") != "1":
            self.reply("Manual chat publication is disabled by the operator. "
                       "/preview and /status are available; /resume does not enable it. "
                       "The automatic channel stage of digest is configured separately.")
            return
        if arguments and (len(arguments) != 2 or arguments[0] != "confirm"
                          or not re.fullmatch(r"[0-9a-f]{8}", arguments[1])):
            self.reply("Use /publish first, then its exact confirmation command.")
            return
        with closing(self.open_store()) as store:
            if store.get_meta("publishing_paused", "0") != "0":
                self.reply("Channel publishing is paused. Use /resume and a fresh /preview.")
                return
            draft = json.loads(store.get_meta("owner_draft") or "null")
            now = self.clock()
            if (not draft or draft["version"] != 1 or draft["day"] != tehran_day(now)
                    or datetime.fromisoformat(draft["expires"]) <= now):
                self.reply("No current approval preview. Run /preview first.")
                return
            if not arguments:
                self.reply("This publishes the reviewed pending cards to the shared channel. "
                           "To approve, send:\n/publish confirm " + draft["token"])
                return
            if not secrets.compare_digest(arguments[1], draft["token"]):
                self.reply("That confirmation does not match the latest preview. Use /publish.")
                return
            channel_id = check_channel(self.telegram, self.target)
            store.bind_channel(channel_id)
            if draft["channel_id"] != channel_id:
                raise ValueError("Preview destination changed")
            with store.db:
                store.db.execute("BEGIN IMMEDIATE")
                now = self.clock()
                if draft["day"] != tehran_day(now) or datetime.fromisoformat(draft["expires"]) <= now:
                    raise ValueError("Preview expired during permission checks; preview again")
                if (store.get_meta("owner_draft") != json.dumps(draft)
                        or store.get_meta("publishing_paused", "0") != "0"):
                    raise ValueError("Approval changed")
                rows = reviewed_rows(store.deliveries(draft["day"]))
                if (draft["planned"] and rows != draft["rows"]) or (not draft["planned"] and rows):
                    raise ValueError("Daily plan changed; preview again")
                if not rows:
                    for row in draft["rows"]:
                        store.db.execute("INSERT INTO articles VALUES (?,?) ON CONFLICT(id) "
                                         "DO UPDATE SET payload=excluded.payload",
                                         (row["article_id"], row["payload"]))
                        store.db.execute("INSERT INTO deliveries(day,slot,article_id,kind) VALUES (?,?,?,?)",
                                         (draft["day"], row["slot"], row["article_id"], row["kind"]))
                store.db.execute("DELETE FROM metadata WHERE key='owner_draft'")
            count = deliver_digest(store, self.telegram, self.owner, now, channel_id=channel_id,
                                   reviewed_cards={card["slot"]: card["text"] for card in draft["cards"]})
            self.reply(f"Published {count} reviewed channel cards. Approval consumed; no timer enabled.")
