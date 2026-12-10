"""Owner-operated channel publication with separate state and no personal voting."""

import html
import re
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .bot import deliver_digest, render_card
from .descriptions import prepare_digest
from .model import tehran_day
from .sources import collect
from .store import Store


def channel_target(value):
    value = value.strip() if isinstance(value, str) else ""
    if re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{4,31}", value):
        return value
    if re.fullmatch(r"-[1-9][0-9]{0,18}", value) and -(2**63) <= int(value) < 0:
        return int(value)
    raise ValueError("Set TECHSCOUT_CHANNEL to @channel_username or a negative channel ID")


def check_channel(telegram, target, *, require_edit=False):
    target = channel_target(str(target))
    bot = telegram.call("getMe")
    if (not isinstance(bot, dict) or type(bot.get("id")) is not int
            or bot["id"] <= 0 or bot.get("is_bot") is not True):
        raise ValueError("Telegram did not confirm the bot identity")
    chat = telegram.call("getChat", chat_id=target)
    if (not isinstance(chat, dict) or chat.get("type") != "channel"
            or type(chat.get("id")) is not int or not -(2**63) <= chat["id"] < 0):
        raise ValueError("Configured destination must be a Telegram channel")
    if isinstance(target, int) and chat["id"] != target:
        raise ValueError("Telegram returned a different destination channel")
    member = telegram.call("getChatMember", chat_id=chat["id"], user_id=bot["id"])
    if (not isinstance(member, dict) or member.get("status") != "administrator"
            or member.get("can_post_messages") is not True
            or not isinstance(member.get("user"), dict)
            or type(member["user"].get("id")) is not int or member["user"]["id"] != bot["id"]):
        raise ValueError("Make this bot a channel administrator with permission to post messages")
    if require_edit and member.get("can_edit_messages") is not True:
        raise ValueError("The bot needs channel Edit Messages permission to pin the guide")
    return chat["id"]


def separate_databases(private_path, channel_path):
    if str(channel_path) != ":memory:" and str(private_path) != ":memory:":
        public, private = Path(channel_path).resolve(), Path(private_path).resolve()
        if public == private or (public.exists() and private.exists() and public.samefile(private)):
            raise ValueError("Channel and private databases must use different files")


def run_channel(args, telegram=None, owner=None):
    target = channel_target(args.channel)
    separate_databases(args.db, args.channel_db)
    channel_id = None
    if args.command != "channel-preview":
        if args.command == "channel-pin-guide" and args.message_id <= 0:
            raise ValueError("Choose a positive message ID for the reviewed guide")
        channel_id = check_channel(telegram, target, require_edit=args.command == "channel-pin-guide")
        if args.command == "channel-check":
            print(f"Posting allowed in {target}; permission check only, nothing sent.")
            return 0
        if args.command == "channel-pin-guide":
            result = telegram.call("pinChatMessage", chat_id=channel_id,
                                   message_id=args.message_id, disable_notification=True)
            if result is not True:
                raise ValueError("Telegram did not confirm the guide pin; inspect the channel")
            print("Selected guide pinned; no messages published.")
            return 0
    now = datetime.now(timezone.utc)
    with closing(Store(args.channel_db)) as store:
        store.bind_channel()
        if channel_id is not None:
            store.bind_owner(owner)
            store.bind_channel(channel_id)
        if args.command == "channel-digest" and store.get_meta("publishing_paused", "0") != "0":
            raise ValueError("Channel publishing is paused; private delivery is unaffected")
        if args.command == "channel-preview" or not store.deliveries(tehran_day(now)):
            warnings = []
            items = collect(warnings.append)
            for warning in warnings:
                print(f"Source warning: {warning}", file=sys.stderr)
            if not items and not store.articles():
                raise ValueError("No channel source data available; check connectivity and try later")
            store.add_articles(items)
            print(f"Collected {len(items)} public items; {len(warnings)} source warnings.")
        if args.command == "channel-preview":
            picks = prepare_digest(store.articles(), {}, store.seen(), now,
                                   lambda warning: print(warning, file=sys.stderr))
            for item, _ in picks:
                print(html.unescape(re.sub(r"<[^>]+>", "", render_card(item, now))))
                print(item.url, "\n")
            print("Channel preview only: nothing sent and no deliveries reserved.")
        else:
            count = deliver_digest(store, telegram, owner, now, channel_id=channel_id)
            print(f"Sent {count} new channel cards; already delivered cards were skipped.")
    return 0
