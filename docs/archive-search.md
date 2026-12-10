# Search, latest links and coupled publication

## I06 scope and acceptance

`/latest` shows up to five most recent confirmed public channel posts. `/search WORDS` searches
titles, source descriptions, supported use cases and topic keys in the most recent 500 confirmed
records. Search is case-insensitive, matches all words literally, and accepts 1–80 characters and
at most eight words. Empty/invalid queries get a usage reply. Refine the query for other matches;
this slice does not add unlimited search, subscriber profiles or private-history search.

These commands are available to owner and guests in private bot chats while the listener runs.
Only sent public rows with confirmed positive message IDs link to the bound numeric channel.
Queued/uncertain/skipped records are omitted; links are not checked for subsequent deletion.
No ratings, bookmarks, chat identifiers, queries or subscriber profiles are read into results or
saved. The existing read-only index guards and Telegram message-size budget remain in force.

## Owner's publication decision — 2026-12-11

The owner resumed public channel publication and confirmed the earlier separate-feed choice:
when the private daily digest runs, also run the independent shared five-card channel digest.
The channel uses no private preference weights or private vote/bookmark buttons. Public and
private history remain separate. This does not authorize VPS access, guide/index pinning,
arbitrary old-post imports or a timer installation.

`TECHSCOUT_CHANNEL_WITH_DIGEST=1` enables the extra channel stage of normal `digest`. Default
is 0 for existing/unconfigured installations; values other than 0/1 fail before sending. Enabled
runs require a valid channel and separate persistent state paths before private delivery starts. Each stage
uses its own durable daily plan, claims and no-repeat history. A rerun may send zero private cards
and finish missing channel cards. Channel failure does not roll back or repeat successful private
cards. Persistent /pause blocks the channel stage; private delivery still runs. Previews and
ordinary chat replies never trigger public posting. /publish retains its separate reviewed-chat
gate; this automatic digest path does not require a new chat confirmation every day.

Activation is local, with Windows user environment variables and a restarted listener as needed.
The saved Windows user setting applies to newly opened terminals. An existing PowerShell can use
`$env:TECHSCOUT_CHANNEL_WITH_DIGEST = '1'` for its current session before running `python -m techscout digest`.
Actual 09:00 scheduling/PC-off operation still requires the paused VPS work. Before first public
publication, refresh a source preview, verify current channel permission, then inspect confirmed
channel delivery state and duplicate-safe rerun. Automated checks use isolated SQLite/fake
Telegram; actual publication and native link acceptance must be recorded separately.

## Verified live and layout follow-up — 2026-12-11

146 tests, warnings-as-errors, offline smoke and compilation pass. First paired run sent zero new
private cards (today's five already existed) and five new public cards; source collection returned
104 items with one Show HN 502 warning. A rerun sent zero in both feeds. Read-only history checks
confirmed five positive message IDs in each independent daily plan. The owner confirmed seeing
the public posts and opening links from /latest and /search AI. Local listener is running with
the saved coupling flag; no VPS or timer activation. Latest protected snapshots/restore checks
are under data/backups/20261211-004057-channel-start and predate the public sends.

Owner then requested a cleaner card structure: title first, What it does, supported Use it for,
compact source/date/pricing facts, project link, hashtags and expandable term notes. Removed
visible batch numbering, Core/Matched/Discovery labels and duplicate Picked for text. Selection
still records three matched/core-interest picks and two discoveries internally. This layout is
shared by future private/public cards and previews. Only the five current public messages were
edited in place; Telegram confirmed the same channel/message IDs and local public history's
file hash stayed unchanged. Earlier private cards were not retroactively edited. Method contract:
[editMessageText](https://core.telegram.org/bots/api#editmessagetext). Source explanation/compatibility
improvements remain I10 follow-up, separate from this completed layout change.
