# What runs automatically?

Implemented code is not an active hosted service. GitHub CI checks the code after pushes;
it does not run the Telegram bot or publish posts. Telegram admin rights permit posting but
do not host or schedule our Python program.

| Feature | Automatic behavior | Current requirement/status |
| --- | --- | --- |
| Collect, rank and describe private picks | Runs when digest starts | Manual `digest` now; actual VPS 09:00 timer not enabled. |
| Shared channel feed | Runs after private digest when TECHSCOUT_CHANNEL_WITH_DIGEST=1; standalone channel-digest also works | Owner resumed publication; independent five-pick feed, no private preferences. Reruns finish missing public cards without repeating private ones. VPS timers remain uninstalled. |
| Hashtags | Added while rendering every new card/preview | No extra action once card generation runs; old Telegram messages are not edited retroactively. |
| Like/Neutral/Dislike | Updates the owner's preferences on a valid tap | Requires `listen` running. Private preference learning stays separate from the channel. |
| Welcome, /topics and /index | Replies to a user's private-chat request | Requires `listen` running. Index reads current confirmed public history, five posts per request. |
| /latest and /search WORDS | Links to recent confirmed public posts | Requires listener; up to five results from the most recent 500 confirmed records, no private-history search. |
| Archive index CLI | Builds a fresh read-only snapshot | Run `archive-preview`; it does not automatically post/edit a pinned index. |
| Older-card backfill | Review only | `backfill-preview` is manual/offline; actual import/posting is not implemented or approved yet. |
| Channel guide and pin | Explicit review/operator action | Draft and explicit pin tools exist; actual publication/pinning remains held. |
| Owner chat controls | Handle /preview, /publish, /pause, /resume and /status | Requires listener. Publication gate defaults to disabled; enabled publishing needs a recent preview and explicit confirmation. Persistent channel pause applies to CLI/timer sends too. |
| Owner bookmarks | Save personal cards and list/remove them | Requires listener; 🔖 Save, /save, /saved and /unsave. Saving adds no like/dislike weight. |
| Private filters | Apply to newly planned private batches and previews | Owner /filters and /filter; queued batches unchanged, no shared-channel filtering. Platform mentions are heuristic. |
| Weekly best-of | Owner /weekly or offline weekly-preview produces a review draft | No recap publication or weekly timer. Public confirmed history only; owner selection, not popularity. |
| Remaining sequence I09–I16 | Not implemented yet (I10 layout portion complete) | Tracked in the canonical pending queue; no silent activation. |

For replies and rating buttons while this PC is on, keep this terminal running:

```powershell
python -m techscout listen
```

In Telegram, try `/topics`, `/index`, or `/index ai`. New subscribers see the same shared history;
individual subscriber recommendations are not available yet. No channel posts means the index
is correctly empty. Public source previews are separate from confirmed public archive entries.

Owners can try `/status` and `/preview` privately. [Owner controls](owner-controls.md) explains
the manual chat-publication gate, confirmation expiry and pause scope. `/resume` sends nothing
and does not activate a timer; ordinary paired daily delivery uses its own configuration flag.

When VPS access resumes, verify/install the services, recoverable secrets and state backups,
then accept actual 09:00 delivery with the PC off. Public posting is authorized; hosting stays paused.
