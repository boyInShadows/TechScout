"""Public onboarding copy; no subscriber profiles or private preference access."""

import re


def archive_welcome(channel):
    if not isinstance(channel, str) or not re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{4,31}", channel):
        return None
    url = f"https://t.me/{channel[1:]}"
    text = ("Welcome to TechScout! Browse our shared channel for short discoveries in AI, "
            "automation, websites, mobile apps and other computer technology. Everyone sees "
            "the same channel feed, and new subscribers can browse its published history. "
            "Try /latest, /search WORDS, /topics or /index ai to browse the public archive. "
            "Individual subscriber recommendations are not available yet.\n\n" + url)
    return {"text": text, "reply_markup": {"inline_keyboard": [[
        {"text": "Browse TechScout", "url": url}]]}}


def channel_guide():
    return (
        "Welcome to TechScout\n\n"
        "Short discoveries in AI, automation, websites, mobile apps and broader computer technology.\n\n"
        "The plan: five English picks, with three core-interest finds and two discoveries. "
        "Target time: 9 AM Tehran; schedule activation will be announced.\n\n"
        "Each card explains what a project does, links to its source and adds a practical example "
        "when the source supports one. Expand Terms explained for unfamiliar vocabulary.\n\n"
        "Older gems have their age labeled. Unknown prices stay unverified; an open-source "
        "license does not guarantee a free hosted service.\n\n"
        "Browse earlier published posts when you join. Use the channel's enabled reactions for "
        "community feedback. Personal Like/Neutral/Dislike ratings belong to the owner's private "
        "feed; channel reactions do not change those preferences.\n\n"
        "Use /latest or /search WORDS in the bot for links to confirmed public posts. "
        "Publishing requires a running program; daily hosting is still being prepared."
    )
