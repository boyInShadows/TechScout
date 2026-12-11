"""Run from the project root: python -m techscout --help."""

import argparse
import html
import os
import re
import secrets
import sqlite3
import sys
import time
from contextlib import closing
from datetime import date, datetime, timezone

from .bot import Telegram, deliver_digest, listen, owner_message, render_card
from .channel import channel_target, run_channel, separate_databases
from .demo import run_demo
from .descriptions import prepare_digest
from .model import tehran_day
from .network import RemoteError
from .sources import collect
from .store import Store
from .welcome import channel_guide
from .backfill import preview_backfill
from .archive import preview_archive
from .controls import OwnerControls
from .filters import private_items
from .weekly import preview_weekly


def get_owner():
    value = os.environ.get("TECHSCOUT_OWNER_ID", "")
    if not value.isascii() or not value.isdigit() or not 1 <= int(value) < 2**63:
        raise ValueError("Set TECHSCOUT_OWNER_ID to your positive Telegram user ID; "
                         "run 'python -m techscout identify' first")
    return int(value)


def identify(telegram):
    webhook = telegram.call("getWebhookInfo")
    if not isinstance(webhook, dict) or webhook.get("url"):
        raise ValueError("Use a fresh bot without an existing webhook")
    challenge = secrets.token_hex(4)
    print(f"Open your bot in Telegram and send: /start {challenge}", flush=True)
    print("Waiting up to 5 minutes. This command does not send Telegram messages.", flush=True)
    offset, deadline = 0, time.monotonic() + 300
    while time.monotonic() < deadline:
        updates = telegram.call("getUpdates", offset=offset, timeout=30,
                                allowed_updates=["message", "callback_query"])
        if not isinstance(updates, list):
            raise RemoteError("Telegram returned an invalid update list")
        for update in updates:
            if not isinstance(update, dict) or type(update.get("update_id")) is not int:
                continue
            offset = max(offset, update["update_id"] + 1)
            message = update.get("message")
            sender = message.get("from", {}) if isinstance(message, dict) else {}
            user_id = sender.get("id") if isinstance(sender, dict) else None
            if (type(user_id) is int and user_id > 0 and owner_message(message, user_id)
                    and message.get("text") == f"/start {challenge}"):
                print(f"Your TECHSCOUT_OWNER_ID is: {user_id}")
                return
    raise ValueError("No matching /start received; try identify again")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Your personal Telegram technology scout")
    parser.add_argument("--db", default=os.environ.get("TECHSCOUT_DB", "data/techscout.sqlite3"),
                        help="SQLite path (or TECHSCOUT_DB environment variable)")
    parser.add_argument("--channel-db", default=os.environ.get("TECHSCOUT_CHANNEL_DB", "data/channel.sqlite3"),
                        help="Separate public-channel SQLite path")
    parser.add_argument("--channel", default=os.environ.get("TECHSCOUT_CHANNEL", ""),
                        help="Public channel @username or numeric ID")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in {
        "demo": "Offline smoke check with fictional data; no token needed",
        "preview": "Collect real public sources and print picks; send nothing",
        "identify": "Find your Telegram user ID; requires token only",
        "listen": "Receive owner commands and Like/Neutral/Dislike feedback",
        "digest": "Send today's five cards; reruns avoid duplicates",
        "channel-check": "Check channel posting permission; send nothing",
        "channel-preview": "Preview the independent shared feed; send nothing",
        "channel-digest": "Publish today's five shared channel cards",
        "guide-preview": "Print the proposed pinned guide; no network or publication",
    }.items():
        commands.add_parser(name, help=description)
    pin = commands.add_parser("channel-pin-guide", help="Pin an explicitly selected existing guide post")
    pin.add_argument("message_id", type=int, help="ID of the reviewed guide already posted in the channel")
    backfill = commands.add_parser("backfill-preview", help="Review confirmed older discoveries; no sends or writes")
    backfill.add_argument("ids", nargs="*", help="Optional public candidate IDs from an earlier preview")
    backfill.add_argument("--limit", type=int, default=10, help="Maximum preview cards, from 1 to 50")
    archive = commands.add_parser("archive-preview", help="Print a read-only channel post index; no API calls")
    archive.add_argument("--topic", help="Optional topic key or hashtag")
    archive.add_argument("--limit", type=int, default=20, help="Maximum indexed posts, from 1 to 50")
    archive.add_argument("--search", help="Literal public archive search, 1–80 characters")
    archive.add_argument("--latest", action="store_true", help="Newest confirmed posts first")
    weekly = commands.add_parser("weekly-preview", help="Review the weekly public shortlist offline; never posts")
    weekly.add_argument("ids", nargs="*", help="Optional ordered selection of up to five candidate IDs")
    resolve = commands.add_parser("resolve", help="Manually resolve an uncertain delivery")
    resolve.add_argument("day", type=date.fromisoformat)
    resolve.add_argument("slot", type=int, choices=range(1, 6))
    resolve.add_argument("action", choices=("skip", "retry"),
                         help="Inspect Telegram first; retry can duplicate an already delivered card")
    args = parser.parse_args(argv)
    try:
        coupled = False
        if args.command == "weekly-preview":
            return preview_weekly(args.channel_db, args.ids)
        if args.command == "digest":
            flag = os.environ.get("TECHSCOUT_CHANNEL_WITH_DIGEST", "0")
            if flag not in ("0", "1"):
                raise ValueError("Set TECHSCOUT_CHANNEL_WITH_DIGEST to 0 or 1")
            coupled = flag == "1"
            if coupled:
                channel_target(args.channel)
                separate_databases(args.db, args.channel_db)
                if (not args.db.strip() or not args.channel_db.strip()
                        or args.db == ":memory:" or args.channel_db == ":memory:"):
                    raise ValueError("Coupled delivery needs persistent private and channel history")
        if args.command == "archive-preview":
            return preview_archive(args.channel_db, topic=args.topic, limit=args.limit,
                                   query=args.search, latest=args.latest)
        if args.command == "backfill-preview":
            return preview_backfill(args.db, args.channel_db, args.ids, args.limit)
        if args.command == "guide-preview":
            print(channel_guide())
            return 0
        if args.command == "demo":
            run_demo()
            return 0
        if args.command.startswith("channel-"):
            if args.command == "channel-preview":
                return run_channel(args)
            return run_channel(args, Telegram(os.environ.get("TELEGRAM_BOT_TOKEN", "")), get_owner())
        telegram = None
        owner = None
        if args.command in ("identify", "listen", "digest"):
            telegram = Telegram(os.environ.get("TELEGRAM_BOT_TOKEN", ""))
            if args.command == "identify":
                identify(telegram)
                return 0
            owner = get_owner()
        with closing(Store(args.db)) as store:
            if args.command != "resolve":
                store.require_private()
            if owner is not None:
                store.bind_owner(owner)
            if args.command == "listen":
                controls = OwnerControls(store, telegram, owner, args.channel_db, args.channel)
                listen(store, telegram, owner, controls=controls, channel_db=args.channel_db)
            elif args.command == "resolve":
                store.resolve(args.day.isoformat(), args.slot, args.action)
                resume = "channel-digest" if store.is_channel else "digest"
                print(f"Delivery resolved. Run {resume} again to resume today's queued cards.")
            else:
                now = datetime.now(timezone.utc)
                if args.command == "preview" or not store.deliveries(tehran_day(now)):
                    warnings = []
                    items = collect(warnings.append)
                    for warning in warnings:
                        print(f"Source warning: {warning}", file=sys.stderr)
                    if not items and not store.articles():
                        raise ValueError("No source data available; check connectivity and try later")
                    store.add_articles(items)
                    print(f"Collected {len(items)} public items; {len(warnings)} source warnings.")
                if args.command == "preview":
                    picks = prepare_digest(private_items(store), store.profile(), store.seen(), now,
                                           lambda warning: print(warning, file=sys.stderr))
                    for item, _ in picks:
                        print(html.unescape(re.sub(r"<[^>]+>", "", render_card(item, now))))
                        print(item.url, "\n")
                    print("Preview only: nothing sent and no deliveries reserved.")
                else:
                    count = deliver_digest(store, telegram, owner, now)
                    print(f"Sent {count} new cards; already delivered cards were skipped.")
        if coupled:
            channel_args = argparse.Namespace(**(vars(args) | {"command": "channel-digest"}))
            return run_channel(channel_args, telegram, owner)
        return 0
    except (ValueError, RemoteError) as error:
        print(f"TechScout: {error}", file=sys.stderr)
        return 1
    except (sqlite3.Error, OSError):
        print("TechScout: local database/filesystem unavailable; check the path and permissions.",
              file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Stopped.")
        return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
