# TechScout: confirmed intent and first implementation

## Objective

Personal Telegram discoveries that save time or inspire projects. Requirements confirmed in the
Codex interview on 2026-12-07; user then authorized implementation at this path, after a stack
explanation. This authorization covers local implementation without another specification gate.

- Five English cards daily at 09:00 Asia/Tehran on an existing VPS: three matched, two discoveries.
- Each card: title, a compact explanation of what it does (up to three source sentences),
  a concrete use case when documentation supports one, link, pricing/age context, and vote buttons.
  This replaces the original two-sentence limit following user feedback on 2026-12-07.
- Card layout update (2026-12-11): title first, spaced explanation and supported Use it for,
  compact source/date/pricing facts, project link, hashtags and expandable definitions. No visible
  batch numbering, selection labels or duplicate Picked for line; 3+2 selection remains internal.
- User selected retained technical detail with unfamiliar terms explained.
  Add relevant short glossary notes in an expandable Telegram block; do not replace the main
  explanation with a simplified rewrite. Notes are local, bounded, and do not require a paid model.
- Initial interests: websites, AI tools, automation, mobile apps. Discovery can explore other
  computer technology, including hardware, security, and developer tools.
- Discovery prefers topics separate from the matched picks and its preceding discovery when
  unrated/positively rated alternatives exist; falls back gracefully in a narrow candidate pool.
  Financial-promotion listings need engineering evidence, not just generic website/data tags.
- Description cleanup omits recognizable slogans/superlatives and key-entry settings posing as
  practical examples. Local API endpoint text is retained; missing-code lead-ins are omitted.
- Prioritize fresh updates; older gems have their age/date labeled. Do not repeat delivered URLs.
- Like/dislike votes gradually change topic/keyword rankings. Repeated taps do not multiply a
  vote; changing a vote replaces it. Explicit 😐 Neutral removes that post's earlier vote, adding
  no positive or negative weight and preserving its delivery/no-repeat record. Unrated posts
  have the same zero influence. No database migration or separate neutral record is needed.
  Discovery remains part of every digest.
- Mostly free/open-source discoveries; useful paid tools allowed when labeled. Unknown prices
  remain unknown: a repository license does not establish a hosted service's price.
- No paid infrastructure, AI API, long articles, dashboard, multi-user service, or direct X scraper.

## Shared channel extension — 2026-12-10

Owner created @techScoutt and made the bot an administrator; read-only Bot API checks confirm
posting permission. Owner chose a separate shared feed: everyone sees the same five English
cards (three core-interest picks, two discoveries), independent of private votes and history.

- Add channel-check, channel-preview and channel-digest commands. Preview sends nothing; posting
  requires validated channel identity and current bot posting rights. Keep private commands intact.
- Use a separate SQLite file with the same schema and a bound numeric channel ID. Reject private
  database reuse or a different destination; preserve existing owner data without schema migration.
- Public cards retain source explanations, term notes and links. Community feedback uses Telegram
  reactions; private Like/Neutral/Dislike buttons remain owner-only. No subscriber profiles or
  community-learning implementation in this slice. No subscriber identifiers are collected.
- Reuse durable delivery/uncertain-send/no-repeat protections. Public sends must confirm the target
  channel as well as message ID. Existing manual resolve works when pointed at the channel database.
- Add optional 09:00 Tehran channel service/timer templates. Do not access the paused VPS.
- Acceptance: isolated tests for permissions, routing, separate profiles/history, errors/restarts,
  private callback isolation and preview; actual channel permission check. First live publication
  should use a concrete reviewed preview. New subscribers can browse channel posts already published;
  old private conversations are not automatically imported into the public archive.

Other proposed improvements remain optional ideas, not requirements for this extension.
See [channel setup](channel.md) and the [shared-feed decision](decisions/0002-shared-channel.md).

On 2026-12-11 the owner resumed publication and confirmed a separate public batch in the same
run as private digest. TECHSCOUT_CHANNEL_WITH_DIGEST=1 enables this paired path with independent
state/learning and /pause enforcement. I06 adds public /latest and bounded /search over confirmed
channel posts, with no private-data lookup. See [scope and acceptance](archive-search.md).
VPS access, timer installation, old-post imports and guide/index pinning remain separate actions.

## Technology and boundaries (private bot and shared publisher)

Python 3.11+ standard library: urllib for HTTPS, XML/HTML parsers for feeds, sqlite3 for durable
state, unittest for checks. No Python dependencies. Long polling receives Telegram commands and
votes; a systemd user timer starts the digest separately. No domain or inbound webhook required.
First sources: public GitHub repository search and Show HN RSS with official HN API fallback,
with source failures isolated. Conservative English-script filtering avoids non-English snippets;
it is not reliable language identification or translation for all Latin-script languages.
X/Reddit direct collection is deferred until authorized free API access is established.

The news is untrusted data, never instructions or executable code. Outbound collection is limited
to built-in HTTPS source hosts; story links are validated but never fetched by this application.
Only selected cards receive additional public GitHub README / Hacker News author-post lookups.
Documentation is treated as untrusted text, never executed. Excerpts do not invent capabilities;
unsupported use cases are omitted and limited source detail is disclosed. Enrichment failure falls
back to the original excerpt; title-only candidates are replaced in at most three passes, or fail
clearly if five adequately described picks cannot be found. Existing payloads remain readable
without migration, and existing votes/identity features are unaffected by added display details.
Owner identity, chat identity, callback format, and the original delivered message must match
before recording a vote. Telegram token is never logged. SQL is parameterized.

## Commands and structure

Run from the root, without installation:

```text
python -m unittest discover -s tests -v
python -m techscout demo
python -m techscout preview
python -m techscout identify
python -m techscout listen
python -m techscout digest
```

`techscout/`: application; `tests/`: isolated tests/fixtures; `deploy/`: systemd templates;
`docs/`: setup, plan, task log, sources; `docs/artifacts/`: generated verification output;
`data/`: ignored local SQLite state. Use clear names, small functions, explicit exceptions.
Example: `if value not in (-1, 0, 1): raise ValueError("Vote must be -1, 0 or 1")`.

## Acceptance and tests

Test learning changes future ranking; 3+2 selection; duplicate URLs/days; persistent/reversible
votes; unauthorized/malformed callbacks; token-safe failures; bad feeds; source outages; failed
or ambiguous delivery and restart behavior. Offline smoke crosses collector parsing, selection,
real SQLite storage, message formatting, fake Telegram delivery, and feedback. Live preview must
collect real public sources but send nothing. No live Telegram/VPS acceptance without setup.

An ambiguous send must stop instead of automatically duplicating messages. Five items require
five eligible unseen candidates; report a shortage rather than padding with old deliveries.
Assume a Linux VPS with Python 3.11+ and systemd; verify before deployment. Local bot setup was
completed privately by the owner; VPS access/account prerequisites remain unverified.
User-manager environment is memory-only: secrets must be reinjected after VPS reboot.

The local implementation milestone has passed automated checks and owner-reported digest/vote
acceptance. First-release operation is done only after native term-note review, CI checks, a
recoverable state backup, and actual VPS delivery at 09:00 with the PC off, including restart/reboot
recovery and no duplicate deliveries. Record observed evidence and remaining limits in the task log.
See [pending.md](pending.md) for priority, next actions and dependencies; Reddit/X remain deferred.

## Architecture and supported environments

Public sources produce candidates; ranking uses saved topic/keyword weights to choose 3+2 cards.
Selected documentation enriches their descriptions; local glossary notes explain recognized terms.
SQLite records the daily plan and delivery state before Telegram sends. The separate polling listener
validates owner callbacks, updates votes and persists its cursor. Details: [runtime decision](decisions/0001-single-owner-runtime.md).

Windows/Python 3.14.0: 88 tests, offline smoke and compilation verified 2026-12-10. Earlier hosted CI also
passed on Linux/Windows with Python 3.11 and 3.14 (commit db8e141). Python 3.11+ is the intended
minimum; other interpreter versions and the actual Linux/systemd host await compatibility checks.
There are no runtime dependencies to install or lock; run directly from the source checkout.

## Configuration and personal data

| Environment variable | Purpose | Default / handling |
| --- | --- | --- |
| `TELEGRAM_BOT_TOKEN` | Authenticate live Telegram commands | Required for live bot operations; no default. Windows user env locally; memory-only user-manager env in current VPS guide. Never record the value. |
| `TECHSCOUT_OWNER_ID` | Bind live operations to the owner | Positive Telegram numeric user ID, not a phone number; no default. |
| `TECHSCOUT_DB` | SQLite state location | `data/techscout.sqlite3`; `--db` can override. VPS units use the state path documented in the runbook. |
| `TECHSCOUT_CHANNEL` | Public destination | Required for channel commands; @username or negative numeric channel ID. Not a secret. |
| `TECHSCOUT_CHANNEL_DB` | Independent public state | `data/channel.sqlite3`; `--channel-db` can override. Must differ from the private database. |

SQLite stores owner/chat identity, votes, topic/keyword preferences, selected source metadata,
poll cursor and delivery history so feedback persists and URLs are not resent. It contains no bot
token. State remains on the local machine/intended VPS; access should be restricted to the service
owner and privileged administrators (actual host permissions await verification). Do not upload it
or its backups to GitHub or the vault. Collection
contacts public sources; live delivery sends selected cards to Telegram. See [sources](sources.md).
Stop processes before state backup or deletion. Deleting state loses learned preferences and can
allow repeats; retirement/token revocation steps are in [VPS operations](vps.md#updates-backup-and-stopping).
The owner handles main merges and hosting decisions; agents maintain code/docs when requested.
