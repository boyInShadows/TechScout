# Changelog

## Unreleased

- Added owner-reviewed weekly best-of drafts from confirmed public posts, with ordered selection,
  original links and a seven-day window; no private preferences, publication or scheduling.
- Shortened filter replies into distinct saved/reset acknowledgements and compact current settings;
  available values moved to /filter help.
- Preserve secret-safe HTTP status codes and stop polling on 409 conflicts with a useful action,
  instead of retrying a duplicate listener forever. Keep one listener per bot.

- Added owner-only topic/source/platform-mention filters for new private batches and previews.
  Settings persist with explicit review/reset; ratings, bookmarks and queued plans are preserved.
  Restrictive filters fail clearly instead of inserting unrelated filler; channel selection stays independent.

- Added public /search and /latest links over bounded confirmed channel history, with literal
  case-insensitive queries and no private profile/bookmark access. Explicit listener channel paths work.
- Owner resumed channel publication: configured digest now runs separate private/public five-card
  stages with independent retries and pause/no-repeat protection. VPS/timers remain inactive.
- Redesigned cards to lead with the title, explanation and practical use case; removed visible batch
  numbering, selection labels and duplicate topic text. Updated the five existing public posts in place.

- Added owner-only private bookmarks: Save buttons, reply-to-card save/remove and paginated
  /saved lists. Versioned metadata survives reopen without changing schema, votes or delivery history.

- Added owner-only private-chat channel preview/publish/pause/resume/status controls. Chat publishing
  defaults to disabled; recent exact-card review and expiring single-use confirmation are required.
- Persisted channel pause now blocks CLI/timer delivery claims too. Private feedback remains active;
  no public posts, listener deployment or scheduling enabled by this change.

- Added stable automatic topic hashtags to new cards, public /topics and /index replies, and an
  offline archive index from confirmed channel posts. Private ratings and public history stay separate.
- Documented runtime versus implemented features; no schedule, public posting or index pin activated.
- Added offline, read-only backfill preview with bounded lists and explicit selection IDs.
  Excludes private ratings/chat data, unconfirmed sends and channel-reserved items; never posts.
- Added public private-chat welcome/archive links while keeping personal votes owner-only.
- Added no-send guide preview and explicit pinning of an existing reviewed guide message, with
  channel permission checks. Publication/pinning remains held; no public post created.
- Added an independent shared-channel publisher with permission checks, no-send preview, public
  state/destination guards and existing durable no-repeat delivery. Private preferences remain
  separate; channel cards use core/discovery labels and native community reactions.
- Added optional channel timer/service templates and a proposal list; VPS work stays on hold.
- Added 😐 Neutral beside Like/Dislike: clears an earlier vote with zero topic/keyword influence
  while preserving other ratings and no-repeat history. Existing databases need no migration.
- Verified a protected SQLite backup and isolated restore before VPS migration; documented recovery
  checks and rollback limits. Server transfer remains pending SSH access.
- Added credential-free GitHub CI for regression tests, offline smoke and compilation on Linux
  and Windows/Python 3.11 and 3.14; actions are pinned and repository permissions are read-only.
- Owner accepted the updated Telegram cards: useful descriptions, expandable definitions and
  saved like/dislike feedback all work in the native client (2026-12-10).

- Aligned project documentation with accepted shadowBrain policy: one priority queue in
  `docs/pending.md`, linked agent instructions, milestone status, runtime decision and explicit
  local-versus-VPS acceptance. Existing changelog filename is preserved.

- Kept technical descriptions and added expandable definitions for recognized unfamiliar terms.

- Fixed chopped descriptions from Markdown bullet points wrapped over multiple lines.

- Improved discovery topic variety and filtered financial-promotion false positives, while keeping
  banking developer tools eligible. Removed slogan/setup noise and restored readable preview paragraphs.

- Improved descriptions: purpose plus documentation context, source-supported use cases, and
  replacement of title-only posts. Existing votes/history remain compatible; no paid AI added.

- Initial personal tech digest: five short cards, three tailored and two discovery picks.
- GitHub/Show HN collectors, durable owner-only feedback, and duplicate-safe daily delivery.
- Offline smoke/tests, beginner setup, and 09:00 Tehran systemd templates; no deployed release.

## Repository checkpoint — 2026-12-10

- Owner's initial push `e52f4c4` is confirmed on GitHub `main`. Subsequent agent work uses
  `development`; the owner merges into `main`. This is a repository checkpoint, not a release.
