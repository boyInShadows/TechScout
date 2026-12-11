# Private recommendation filters

Use `/filters` for current settings, and `/filter help` for available values. Each change has a
short acknowledgement; reset explicitly says all categories are unrestricted. Examples:

```text
/filter topics ai,automation
/filter sources github
/filter platforms windows,web
/filter topics all
/filter reset
```

Within a category any selected value matches; across categories all active categories must match.
Topics use the existing eight topic keys. Sources are github and show-hn. Platform values are
windows, linux, macos, android, ios and web. Platform filtering checks explicit names in public
title/summary/details/use-case text (web matches browser or web app wording). A mention is not a
compatibility guarantee: comparisons/negated claims may match, and unknown platforms are excluded
while that filter is active. No new provider, compatibility claim or paid AI is introduced.

Only the configured owner in their private chat can change/review these settings. Filters apply
to newly planned private batches and CLI private previews, including discovery slots. Already
reserved batches finish their original plan. Shared channel selection, votes, bookmarks and
no-repeat history are unchanged. Reset clears only these explicit filters, not learned preferences.
If fewer than five eligible unseen items remain, delivery fails before reserving any new cards;
broaden/reset filters and retry. Source collection remains unchanged and may have partial outages.
The paired digest command runs private delivery first; if that stage fails, it stops before the
channel stage. Standalone `channel-digest` remains available with its independent shared selection.

Settings use versioned `private_filters_v1` metadata in the private SQLite database. Missing key
means all categories unrestricted; no initialization write or schema migration. Lists are validated
against fixed enums, written atomically, and malformed saved data is rejected without overwriting
it. `/filter reset` explicitly recovers a malformed value. No extra identifiers or subscriber data
are collected; backups retain prior settings until retired separately. Older code ignores this key.

Acceptance: isolated SQLite tests for owner/guest/group boundaries, persistence, invalid values,
reset without data loss, combined filters, restrictive failure before claims, queued-plan stability,
private preview enforcement and independent public selection. Native chat acceptance remains separate.
