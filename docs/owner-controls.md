# Owner chat controls

## Scope and acceptance

I04 adds private-chat controls for the existing owner and separate shared channel. It does not
start hosting, enable a timer, post a guide/index or import old cards. The owner separately resumed
normal paired publication on 2026-12-11; that path is described in [archive-search.md](archive-search.md).

- `/preview`: collect the shared feed and privately show the exact proposed cards. No public
  delivery reservations. A newer preview replaces the older one; approval expires after 15 minutes
  or a Tehran date change. Existing queued daily cards are reviewed rather than replaced.
- `/publish`: show a confirmation command for the latest preview. Only `/publish confirm CODE`
  can publish that reviewed batch, with current posting permissions and destination checked again.
  Chat publication is disabled by default; `TECHSCOUT_CHAT_PUBLISH_ENABLED=1` is an additional
  operator gate for manual chat publishing. Paired daily delivery has its own separate flag.
- `/pause`: persistently block shared-channel delivery, including CLI/timer delivery, and invalidate
  the preview. It does not stop personal cards, votes or the listener, or undo a request in flight.
- `/resume`: clear that channel pause and invalidate old approval. It sends nothing, does not
  enable scheduling and does not override the chat-publication gate.
- `/status`: report local channel pause/gate, today's delivery states and pending preview. It
  does not contact the VPS or claim its timer is running.

The listener must run. Commands are accepted only from the configured owner's own private chat;
guests, groups and forged sender/chat combinations cannot invoke controls. No command accepts a
destination/path or arbitrary post text. Private preferences remain separate from public state.

## Safety and verification plan

Untrusted inputs are Telegram messages and collected source text. Protected actions are channel
publication and persisted pause/approval state. Reuse owner identity checks, validate exact command
shapes, bind the numeric destination, reject private database reuse, escape source text, and keep
tokens/paths/private ratings out of replies. Drafts contain only public cards and a short-lived
confirmation code in the Git-ignored public database; no subscriber data. Protect that database
and backups as described in the existing channel/VPS runbooks. Each preview replaces the draft;
pause/resume or a confirmed publishing attempt deletes it. Expired drafts cannot authorize sends
and are replaced by the next preview; they are not background-purged.

## Use with separately configured publication paths

Restart the listener from the project directory after updating:

```powershell
python -m techscout listen
```

Send `/status` or `/preview` in your private chat with the bot. Preview sends cards to you only,
so expect several private messages. `/publish` reports the disabled gate; it cannot lift it.
Manual chat confirmation requires `TECHSCOUT_CHAT_PUBLISH_ENABLED=1` in the listener's environment.
This optional flag defaults to disabled and affects chat confirmation only. Paired digest delivery
uses `TECHSCOUT_CHANNEL_WITH_DIGEST=1`; an explicitly invoked `channel-digest` also remains available.
All paths respect the channel's persisted pause. No command starts a timer.

`--channel` and `--channel-db` passed before `listen` override the environment defaults for owner
controls, matching the existing CLI configuration. `/status` reports local history only; it is
not a provider health probe or proof that a VPS process is alive. No token, numeric owner ID,
private preferences, filesystem path or draft confirmation code appears in status.

Consume approval and reserve the reviewed daily plan atomically before delivery. Send the exact
reviewed card text, preserve durable delivery claims, and never retry an uncertain send blindly.
After failures, inspect status/channel and obtain a fresh preview; manual uncertain-send resolution
remains in [setup](setup.md). Pause is checked before planning and atomically at each channel claim.
The single listener processes commands sequentially; `/pause` queued behind a publishing command
is handled after that command finishes. A separate process sees persisted pause between claims.

Acceptance uses isolated real SQLite files and fake Telegram responses: authorization, default
hold, confirmation/expiry/replay, exact reviewed content, changed permissions/destination/plan,
pause across reopen/CLI, uncertain delivery, private state preservation and listener error recovery.
Live Telegram review remains a later owner step. Bot API contracts: [sendMessage](https://core.telegram.org/bots/api#sendmessage)
and [getUpdates](https://core.telegram.org/bots/api#getupdates).
