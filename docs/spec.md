# TechScout: confirmed intent and first implementation

## Objective

Personal Telegram discoveries that save time or inspire projects. Requirements confirmed in the
Codex interview on 2026-12-07; user then authorized implementation at this path, after a stack
explanation. This authorization covers local implementation without another specification gate.

- Five English cards daily at 09:00 Asia/Tehran on an existing VPS: three matched, two discoveries.
- Each card: title, a compact explanation of what it does (up to three source sentences),
  a concrete use case when documentation supports one, link, pricing/age context, and vote buttons.
  This replaces the original two-sentence limit following user feedback on 2026-12-07.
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
- Votes gradually change topic/keyword rankings. Repeated taps do not multiply a vote; changing
  a vote replaces it. Unrated posts are neutral. Discovery remains part of every digest.
- Mostly free/open-source discoveries; useful paid tools allowed when labeled. Unknown prices
  remain unknown: a repository license does not establish a hosted service's price.
- No paid infrastructure, AI API, long articles, dashboard, multi-user service, or direct X scraper.

## Technology and boundaries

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
Example: `if value not in (-1, 1): raise ValueError("Vote must be -1 or 1")`.

## Acceptance and tests

Test learning changes future ranking; 3+2 selection; duplicate URLs/days; persistent/reversible
votes; unauthorized/malformed callbacks; token-safe failures; bad feeds; source outages; failed
or ambiguous delivery and restart behavior. Offline smoke crosses collector parsing, selection,
real SQLite storage, message formatting, fake Telegram delivery, and feedback. Live preview must
collect real public sources but send nothing. No live Telegram/VPS acceptance without setup.

An ambiguous send must stop instead of automatically duplicating messages. Five items require
five eligible unseen candidates; report a shortage rather than padding with old deliveries.
Assume a Linux VPS with Python 3.11+ and systemd; verify before deployment. No credentials supplied.
User-manager environment is memory-only: secrets must be reinjected after VPS reboot.
