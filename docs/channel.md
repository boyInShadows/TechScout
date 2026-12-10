# Shared Telegram channel

Status 2026-12-10: implemented and permission/preview checks pass. Owner chose **keep the preview
for now**; no public posts sent. Do not publish or enable the channel timer until the owner
explicitly resumes publication. Preview is a cache/report, not an approved or reserved batch.

Owner-selected channel: [@techScoutt](https://t.me/techScoutt). New channel subscribers can browse
its earlier published posts ([Telegram channel FAQ](https://telegram.org/faq_channels)).
The private bot keeps its personal Like/Neutral/Dislike feedback. The channel publishes an
independent shared feed: three core-interest picks and two discoveries, with the same English
source explanations and term notes. Channel reactions do not change private recommendations.

## Configuration and commands

Set `TECHSCOUT_CHANNEL` to the public @username or negative numeric channel ID. It is not a
secret. Windows setup uses the existing token/owner ID in user environment variables; never
copy a token into a channel post or configuration file.

```powershell
$env:TECHSCOUT_CHANNEL = '@techScoutt'
[Environment]::SetEnvironmentVariable('TECHSCOUT_CHANNEL', $env:TECHSCOUT_CHANNEL, 'User')
python -m techscout channel-check
python -m techscout channel-preview
```

When the owner resumes publication, run this separately to publish today's five public cards:

```powershell
python -m techscout channel-digest
```

`channel-check` verifies channel type, bot identity and current permission to post; it does not
open a state database or publish. `channel-preview` caches public candidates and prints the shared
selection, reserving/sending nothing; it needs no bot token and does not check live permissions.
The bot needs channel **Post Messages** permission. Pin/edit/delete automation is not implemented.

`TECHSCOUT_CHANNEL_DB` or `--channel-db` selects public state (default `data/channel.sqlite3`).
`TECHSCOUT_DB` / `--db` remains the private bot database. Both files must be separate. Channel
state is marked public even during preview and bound to the confirmed numeric channel ID when
publishing, so private voting/listening and accidental retargeting are rejected. No schema
migration is required. Do not copy private votes into channel state.

Only public content is posted. There are no private-vote callback buttons on channel posts;
enable/manage native reactions in Telegram's channel settings if desired. Subscriber identifiers
are not collected by this publisher. Existing private messages are not automatically backfilled.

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
