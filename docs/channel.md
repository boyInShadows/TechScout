# Shared Telegram channel

Status 2026-12-11: owner resumed publication and confirmed the independent shared feed. With
`TECHSCOUT_CHANNEL_WITH_DIGEST=1`, normal private digest also publishes the channel's separate five
picks. VPS work and timer installation remain paused. CLI preview is a cache/report, not a frozen
approved batch; reviewed chat publishing is a separate confirmation path.

Owner-selected channel: [@techScoutt](https://t.me/techScoutt). New channel subscribers can browse
its earlier published posts ([Telegram channel FAQ](https://telegram.org/faq_channels)).
The private bot keeps its personal Like/Neutral/Dislike feedback. The channel publishes an
independent shared feed: three core-interest picks and two discoveries, with the same English
source explanations and term notes. Cards lead with the title; batch numbering and selection labels
are not displayed. Channel reactions do not change private recommendations.

## Configuration and commands

Visitors can send `/start`, `/help` or `/archive` in a private bot chat to get the shared
archive link. The owner can use `/archive` to see the same public welcome. This requires
`TECHSCOUT_CHANNEL` to be a public @username; numeric-only configuration does not invent a URL.
Guest requests do not create profiles or votes; personal commands and ratings stay owner-only.
The listener must be running to reply.

Preview the proposed pinned guide without credentials, network or state changes:

```powershell
python -m techscout guide-preview
```

The guide describes the planned schedule honestly and distinguishes community reactions from
private preferences. Review its preparation/schedule wording before eventual publication.
After separately approving the guide and creating its reviewed post in the channel, its positive
message ID can be pinned explicitly (this command does not create a post):

```powershell
python -m techscout channel-pin-guide 77
```

Replace 77 with the actual guide message ID. The bot checks Post/Edit Messages permission and
pins only that chosen post, without notifications or unpinning others. No live pin has been
performed; guide publication/pinning is a separate future action.

Set `TECHSCOUT_CHANNEL` to the public @username or negative numeric channel ID. It is not a
secret. Windows setup uses the existing token/owner ID in user environment variables; never
copy a token into a channel post or configuration file.

```powershell
$env:TECHSCOUT_CHANNEL = '@techScoutt'
[Environment]::SetEnvironmentVariable('TECHSCOUT_CHANNEL', $env:TECHSCOUT_CHANNEL, 'User')
python -m techscout channel-check
python -m techscout channel-preview
```

Normal paired delivery uses `digest` when the coupling flag is enabled. To operate only the
public stage, run this separately:

```powershell
python -m techscout channel-digest
```

`channel-check` verifies channel type, bot identity and current permission to post; it does not
open a state database or publish. `channel-preview` caches public candidates and prints the shared
selection, reserving/sending nothing; it needs no bot token and does not check live permissions.
The bot needs channel **Post Messages** permission; explicit pinning also requires **Edit Messages**.
Public delivery now follows normal digest runs when configured; pinning, editing and deletion
are not automatic. See [search and coupled delivery](archive-search.md) for retry/pause behavior.

[Owner chat controls](owner-controls.md) provide private `/preview`, `/publish`, `/pause`,
`/resume` and `/status` while the listener runs. They use the configured separate channel state.
Chat publishing defaults to disabled and requires operator enablement plus explicit confirmation
of a current preview. A persisted pause blocks channel CLI/timer claims too; resume sends nothing.
Manual chat publication remains separately gated. Status does not check the VPS or enable scheduling.

`TECHSCOUT_CHANNEL_DB` or `--channel-db` selects public state (default `data/channel.sqlite3`).
`TECHSCOUT_DB` / `--db` remains the private bot database. Both files must be separate. Channel
state is marked public even during preview and bound to the confirmed numeric channel ID when
publishing, so private voting/listening and accidental retargeting are rejected. No schema
migration is required. Do not copy private votes into channel state.

Only public content is posted. There are no private-vote callback buttons on channel posts;
enable/manage native reactions in Telegram's channel settings if desired. Subscriber identifiers
are not collected by this publisher. Existing private messages are not automatically backfilled.

## Topic hashtags and archive navigation

New cards and previews automatically include stable tags: #Websites, #AI, #Automation, #Mobile,
#Hardware, #Security, #DeveloperTools and #Data. Tags are display metadata, not extra learning
signals; they do not change existing votes, source keywords or rankings. Existing Telegram
message text is not edited when code changes.

While the private listener runs, all visitors can request `/latest`, `/search WORDS`, `/topics`,
`/index` or `/index ai`.
The index replies with at most five confirmed public posts, never private ratings/history.
Wrong configuration/filters get a short public-safe reply. No subscriber profile is created.

An offline/read-only index snapshot is also available:

```powershell
python -m techscout archive-preview
python -m techscout archive-preview --topic ai --limit 10
```

Use a topic key or a quoted hashtag (for example `--topic '#AI'`). The limit is 1–50, default
20 for CLI output. Only `sent` records with confirmed positive message IDs are linked; queued,
uncertain and manually skipped records are omitted. Counts describe the shown page, not all-time
totals. At most 500 confirmed records are examined. Links use the database's bound channel ID,
so changing a configured username does not redirect an old archive. Telegram membership/client
access rules still apply. The snapshot does not verify subsequent manual deletions on Telegram.

The command never creates a missing database, imports records, edits posts or pins an index.
It is a fresh view when requested, not an automatically maintained channel post. It contains only
confirmed public deliveries and never invents entries from private/backfill previews.
See [automation status](automation.md) and [Telegram message-link syntax](https://core.telegram.org/api/links#message-links).

## Review older discoveries for backfill

```powershell
python -m techscout backfill-preview
```

This offline command opens existing histories read-only, needs no Telegram token, and prints up
to ten previously confirmed public discoveries. It excludes unconfirmed/skipped sends, non-public
source types, and every item already reserved or posted in the channel. It does not show private
ratings, chat IDs, message IDs or private delivery dates. Candidate IDs identify source URLs.

Choose IDs from that report to make a smaller review, in your chosen order:

```powershell
python -m techscout backfill-preview CANDIDATE_ID_1 CANDIDATE_ID_2
```

Replace the placeholders with actual 20-character IDs. `--limit` accepts 1–50 (default ten);
explicit selections exceeding the limit are rejected. Default review scans at most 500 confirmed
records; explicit IDs can select older records. Missing/stale selections fail rather than
silently substituting another card. Source dates are original public dates, not private send dates.

The preview creates no history database, copies no records, reserves nothing and never publishes.
The report is not an approval or a frozen publication batch. Backfill sending still needs separate
implementation and owner review of the selection. Actual import/publication is a later
step; this command only prepares the selection. Private `--db` and public `--channel-db` select
the respective history paths and must differ.

## Recovery and schedule

Rerunning `channel-digest` resumes only queued slots and skips confirmed posts. An uncertain send
stops for inspection. Use its actual date/slot and channel database, for example:

```powershell
python -m techscout --db data/channel.sqlite3 resolve 2026-12-10 2 skip
```

Use `retry` only after confirming the post is absent. After resolving, deliberately run the
channel publish command again when publication is authorized.

The [VPS runbook](vps.md) applies to both state files. Optional
`deploy/systemd/techscout-channel.service` and `.timer` target 09:00 Asia/Tehran; import
`TECHSCOUT_CHANNEL` into the user-manager environment along with the existing live settings
before enabling them. Verify/install the extra units deliberately when VPS work resumes.
They are templates, not an enabled schedule. Until then, manual publication requires this PC on.

Back up both databases using the established snapshot/restore procedure. Channel history stores
published IDs and public source payloads plus the operator binding; protect it like private state.
Removing it or restoring stale history can repeat posts. No subscriber profiling is included.

References: [Bot API sendMessage](https://core.telegram.org/bots/api#sendmessage),
[channel admin rights](https://core.telegram.org/bots/api#chatmemberadministrator),
[reaction updates and anonymity](https://core.telegram.org/bots/api#update).
