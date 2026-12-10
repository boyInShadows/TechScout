# TechScout

Your personal Telegram scout: **five short English discoveries at 9 AM Tehran time**.
Three follow your interests; two explore something different. Tap 👍 or 👎 to improve future picks.

Starts with websites, AI tools, automation, and mobile apps. Discovery also includes hardware,
security, developer tools, and databases. Mostly GitHub projects, plus Show HN discoveries.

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

Application: `techscout/` · Tests: `tests/` · Docs: `docs/` · Deployment templates: `deploy/`.
SQLite state is kept in ignored `data/` by default. Keep it when updating: it contains your votes
and delivery history. Never upload tokens, state, or private logs to GitHub.

[Specification](docs/spec.md) · [Plan](docs/plan.md) · [Task log](docs/task-log.md) ·
[Source access and limitations](docs/sources.md).
