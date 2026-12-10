# Owner bookmarks

## Behavior and acceptance

Tap **🔖 Save** on a newly delivered personal card. Repeated taps save it once. `/saved` lists
five bookmarks per page, newest saved first; `/saved 2` opens the next page. Use `/unsave ID`
with an ID shown in the list to remove it. Replying to a previously delivered personal card
with `/save` or `/unsave` also works, including cards sent before the button was added.

Saving/removing does not change ratings, preferences, delivery records or no-repeat behavior.
Only the configured owner in their private bot chat can use bookmarks. Public channel posts,
guest commands and forged callback message IDs cannot save private articles. The listener must
be running; the original Save button remains Save after tapping, and Telegram acknowledges it.
The saved list is the current state; repeated removal is harmless.

## Data and safety

Reuse the private database's metadata for one versioned `owner_bookmarks_v1` value containing
`{"version":1,"ids":[...]}`. It holds at most 500 unique delivered article IDs, with existing
article text reused for display. It contains no subscriber profiles or new personal identifiers.
Writes use an immediate SQLite transaction and parameterized SQL; there is no schema change or
automatic initialization write. Older code ignores this key without deleting the collection.
Malformed/unsupported saved data fails safely rather than being silently replaced.

`/unsave` removes a chosen ID; remove all entries individually to clear the collection. Existing
backups retain their historical state until separately retired. Protect the private database and
backups as in [VPS operations](vps.md); no bookmark data is uploaded or copied into shadowBrain.

Acceptance: isolated real SQLite checks for persistence, duplicate saves, removing/resetting,
old-history compatibility, bounded pagination/HTML output, owner and original-message checks,
channel/guest rejection, and unchanged votes/history. Live test cards require the owner's request;
native tapping/list/removal acceptance is reported separately from automated tests.

## Verified 2026-12-11

133 automated tests, offline smoke and compilation pass. At the owner's request, five fresh
personal cards were sent through the normal daily no-repeat path with Save buttons. The owner
confirmed Save acknowledgement, /saved listing and /unsave removal in Telegram. The old local
listener was replaced with the updated version; it runs while this PC is on, without VPS/timer
activation. Public channel posting remains held. A Show HN 502 warning did not prevent collection
of 102 public items or five confirmed private deliveries. Protected pre-test snapshots of private
and public databases passed integrity/foreign-key and isolated logical-restore checks.
