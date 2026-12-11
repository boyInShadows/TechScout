# Weekly best-of review

Send `/weekly` to the bot as its owner, or run `python -m techscout weekly-preview` offline.
The draft contains up to five recently posted public discoveries, their short source descriptions,
candidate IDs and links to the original channel posts. It considers seven inclusive Tehran dates
ending today, examining at most 500 confirmed records. Missing/empty history produces an honest
empty draft; uncertain, skipped and out-of-window posts are excluded.

For this first slice, “best-of” means **owner editorial selection**, not measured popularity.
The default proposes the newest five; use `/weekly ID ID` (or CLI `weekly-preview ID ID`) to
choose up to five in your own order. Private ratings/bookmarks and community reactions are not
read. There are no subscriber profiles, query logs or preference changes.

This is a review draft. It never posts to the channel, reserves deliveries or starts a weekly
timer. Public recap publishing and recurrence need a separately reviewed publishing step and
schedule decision; daily paired posting remains unchanged. Do not copy private personal picks
into a public recap automatically. Native appearance/selection acceptance remains unverified.

The owner chat requires the one running listener. CLI preview needs no token, network or writable
database. Tests use isolated SQLite/fake Telegram and verify selection, seven-date window,
positive message IDs, destination binding, private/guest rejection, unchanged state and message size.
