# TechScout

Your personal Telegram scout: **five short English discoveries at 9 AM Tehran time**.
Three follow your interests; two explore something different. Rate each with 👍 Like,
😐 Neutral or 👎 Dislike.

Starts with websites, AI tools, automation, and mobile apps. Discovery also includes hardware,
security, developer tools, and databases. Mostly GitHub projects, plus Show HN discoveries.

**Current status:** the local bot, first digest and voting work (owner confirmed). Automatic
09:00 delivery while the PC is off still needs VPS setup and acceptance. See the
[pending tasks](docs/pending.md) and [changelog](docs/CHANGELOG.md).

The [shared-channel publisher](docs/channel.md) can send an independent five-card feed to
[@techScoutt](https://t.me/techScoutt), giving new subscribers a browseable archive. Private votes
remain personal. The owner enabled paired delivery: with `TECHSCOUT_CHANNEL_WITH_DIGEST=1`,
normal `digest` sends the private batch and the channel's separate five picks in one run.
`channel-check`, `channel-preview` and `channel-digest` also remain available with separate state.
[Optional improvement ideas](docs/ideas.md).

Public visitors get an archive link from `/start`, `/help` or `/archive` while the listener runs.
Personal recommendations and votes remain owner-only. `python -m techscout guide-preview`
prints the proposed pinned guide; actual guide publication/pinning remains a separate future action.

`python -m techscout backfill-preview` reviews older confirmed discoveries for possible channel
backfill, with optional candidate IDs and `--limit`. It reads both histories without changing
them, uses no network/token, and does not publish. See [backfill review](docs/channel.md#review-older-discoveries-for-backfill).

New cards automatically get topic hashtags. Use `/topics` or `/index ai` in the bot while its
listener runs, or `python -m techscout archive-preview` for a read-only channel index.
[What is automatic and what is still held?](docs/automation.md)

Use `/latest` or `/search local AI` for links to confirmed public channel posts. Searches inspect
the most recent 500 confirmed records and return up to five matches; no private data is searched.
[Archive search and paired delivery](docs/archive-search.md).

[Owner chat controls](docs/owner-controls.md): `/preview`, `/publish`, `/pause`, `/resume` and
`/status` operate the shared channel from your private bot chat while the listener runs. Manual
chat publishing requires a recent preview, confirmation and operator enablement; that gate stays
disabled independently of paired digest delivery.
Pause persists across restarts and also blocks channel CLI/timer delivery. Nothing is scheduled.

[Owner bookmarks](docs/bookmarks.md): tap **🔖 Save** on a private card, then use `/saved` to
list saved finds or `/unsave ID` to remove one. Reply `/save` or `/unsave` to older personal
cards too. Bookmarks persist separately from ratings and never change your recommendations.

[Private filters](docs/filters.md): `/filters` shows settings; `/filter topics ai,automation`,
`/filter sources github` and `/filter platforms windows,web` narrow future private picks.
`/filter reset` clears filters only. Platform mentions are not verified compatibility.

[Weekly best-of draft](docs/weekly.md): owner `/weekly` reviews recent confirmed channel finds;
`/weekly ID ID` refines the selection. Offline `weekly-preview` works without credentials.
This step previews a recap; it does not post or activate a weekly schedule.

## Try it without a bot

Python 3.11 or newer is required. There is nothing to install.

```powershell
cd D:\coding\projects\telegramBots\techScout
python -m techscout demo
```

This checks the complete flow with **fictional examples**. It sends nothing and needs no password.
To see real public discoveries without sending them:

```powershell
python -m techscout preview
```

## Connect your Telegram bot

Start with [the beginner setup](docs/setup.md). It walks through creating the bot with BotFather,
keeping its token private, and identifying your Telegram account. Then use [the VPS guide](docs/vps.md)
to run it while your PC is off. The VPS must be checked before installing the provided templates.

## What “learning” means

The bot remembers the topics and words in posts you like or dislike, then adjusts future rankings.
It starts with your chosen interests. Repeated taps count once, changing your vote replaces it,
and ignoring a post does not count as a dislike. It is a small preference system, not a trained
AI model. Its two discovery slots remain available for unfamiliar topics.

**😐 Neutral** means “okay, but no preference”: it clears any earlier like/dislike for that post
without rewarding or penalizing its topics. Other ratings remain, and the post stays in the
no-repeat history. You can later change Neutral to Like or Dislike.

Cards explain **what the project does** in up to three source sentences and show **a practical use
case** when its documentation provides one. Selected GitHub projects get public README excerpts;
Show HN cards can use the creator's post. Setup commands, badges, and sponsor text are filtered.
Title-only items without a usable explanation are replaced. No paid AI service is needed, but
source wording can retain technical vocabulary. The conservative language filter is not
translation and may miss other languages written in Latin letters. Unknown dates/prices are
labeled; a GitHub license does not mean a hosted service is free.

Discovery prefers different topics where suitable candidates exist. Obvious bank-bonus listings
are filtered despite generic website/data tags; banking APIs/SDKs can still qualify as technology.
Descriptions omit recognizable slogans and API-key setup notes presented as practical examples.
Terminal previews retain the same paragraph breaks as the cards.

Technical detail stays in the main explanation. Recognized terms such as LLM, CLI, CUDA, RAG,
SVG, BPMN and OCI get short definitions in an expandable **Terms explained** section underneath.
The curated glossary runs locally, uses no paid API, and does not change voting or infer which
terms you already know. Unlisted terms are omitted; long notes are bounded to fit Telegram.

After updating the code, `python -m techscout preview` shows the new descriptions without sending.
Existing Telegram cards are not edited or resent automatically, and their saved votes remain.

## Development

```powershell
python -m unittest discover -s tests -v
python -m techscout demo
python -m compileall -q techscout tests
```

[GitHub CI](.github/workflows/ci.yml) runs these checks with warnings treated as errors on Linux
and Windows using Python 3.11 and 3.14, for pushes to development/main and pull requests to main.
It uses fictional smoke data and isolated SQLite databases, without bot credentials or live sends.
The owner reviews CI results before merging development into main; CI never deploys the bot.

Application: `techscout/` · Tests: `tests/` · Docs: `docs/` · Deployment templates: `deploy/`.
SQLite state is kept in ignored `data/` by default. Keep it when updating: it contains your votes
and delivery history. Never upload tokens, state, or private logs to GitHub.

[Specification](docs/spec.md) · [Milestones](docs/plan.md) · [Task log](docs/task-log.md) ·
[Runtime decision](docs/decisions/0001-single-owner-runtime.md) ·
[Source access and limitations](docs/sources.md).
