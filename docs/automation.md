# What runs automatically?

Implemented code is not an active hosted service. GitHub CI checks the code after pushes;
it does not run the Telegram bot or publish posts. Telegram admin rights permit posting but
do not host or schedule our Python program.

| Feature | Automatic behavior | Current requirement/status |
| --- | --- | --- |
| Collect, rank and describe private picks | Runs when digest starts | Manual `digest` now; actual VPS 09:00 timer not enabled. |
| Shared channel feed | Runs when channel-digest starts | First publication is held. Its timer is only an uninstalled template. |
| Hashtags | Added while rendering every new card/preview | No extra action once card generation runs; old Telegram messages are not edited retroactively. |
| Like/Neutral/Dislike | Updates the owner's preferences on a valid tap | Requires `listen` running. Private preference learning stays separate from the channel. |
| Welcome, /topics and /index | Replies to a user's private-chat request | Requires `listen` running. Index reads current confirmed public history, five posts per request. |
| Archive index CLI | Builds a fresh read-only snapshot | Run `archive-preview`; it does not automatically post/edit a pinned index. |
| Older-card backfill | Review only | `backfill-preview` is manual/offline; actual import/posting is not implemented or approved yet. |
| Channel guide and pin | Explicit review/operator action | Draft and explicit pin tools exist; actual publication/pinning remains held. |
| Owner chat controls | Handle /preview, /publish, /pause, /resume and /status | Requires listener. Publication gate defaults to disabled; enabled publishing needs a recent preview and explicit confirmation. Persistent channel pause applies to CLI/timer sends too. |
| Owner bookmarks | Save personal cards and list/remove them | Requires listener; 🔖 Save, /save, /saved and /unsave. Saving adds no like/dislike weight. |
| Remaining sequence I06–I16 | Not implemented yet | Tracked in the canonical pending queue; no silent activation. |

For replies and rating buttons while this PC is on, keep this terminal running:

```powershell
python -m techscout listen
```

In Telegram, try `/topics`, `/index`, or `/index ai`. New subscribers see the same shared history;
individual subscriber recommendations are not available yet. No channel posts means the index
is correctly empty. Public source previews are separate from confirmed public archive entries.

Owners can try `/status` and `/preview` privately. [Owner controls](owner-controls.md) explains
the publication gate, confirmation expiry and pause scope. `/resume` sends nothing and cannot
lift the current publication hold. It does not activate a timer.

When VPS access resumes, verify/install the services, recoverable secrets and state backups,
then accept actual 09:00 delivery with the PC off. Public posting still needs its separate go-ahead.
