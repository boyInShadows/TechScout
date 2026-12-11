# Pending work

Checkpoint: 2026-12-11. This is the single current queue; statuses are **pending**, **in progress**,
**blocked**, or **done**. Work below is ordered by priority. Optional scope does not block release.

## Current position

- Local bot, first digest and voting: owner-confirmed working. Descriptions keep technical detail
  and add expandable local term notes. Daily target remains five English cards, 3 matched + 2 discovery.
- Repository: owner pushed `e52f4c4` to GitHub `main`; verified remotely 2026-12-10. Subsequent work
  uses `development`; see the task log for commit/push verification. Owner merges into main.
- Fresh weekly/conflict checks: 164 tests, offline smoke and compilation pass on Windows/Python 3.14.0.
  [Test evidence](artifacts/weekly-conflict-tests.txt), [tagged older cards](artifacts/tagged-backfill-preview.txt)
  and the earlier [empty channel index](artifacts/archive-index-preview.txt) are local ignored
  artifacts. Real database hashes stayed unchanged during I03 previews (2026-12-10); I04 uses
  isolated fixture databases and fake Telegram only. Native owner-control review remains pending.
- I05 bookmarks accepted natively by the owner (2026-12-11): five fresh private cards sent,
  Save confirmation, /saved listing and /unsave removal all work. Updated local listener is running;
  PC shutdown stops it. Protected pre-test snapshots/isolated restores passed; refresh before migration.
- Native Telegram card acceptance passed by owner confirmation 2026-12-10. Development commit `db8e141`
  is pushed; [CI run 1](https://github.com/boyInShadows/TechScout/actions/runs/48578499316)
  passed all four Linux/Windows, Python 3.11/3.14 jobs. Main remains owner-controlled.
- Owner selected the existing ParsianStore VPS; host/reboot/restore acceptance remains unfinished.
- 😐 Neutral is implemented with zero preference weight; all ten existing posts had their buttons
  refreshed without resending or changing local state. Owner confirmed Neutral saves in Telegram.
- Owner resumed @techScoutt publication and retained separate picks in the same digest run.
  TECHSCOUT_CHANNEL_WITH_DIGEST=1 is saved in Windows user environment; listener refreshed.
  First five public cards confirmed, private cards not repeated; rerun sent zero in both feeds.
  Owner accepted the public posts and /latest + /search links. A follow-up removed visible numbering/
  selection labels and refreshed those same five public messages without changing their links.

## Required tasks

| Priority / task | Status | Observable acceptance | Next concrete action |
| --- | --- | --- | --- |
| 1. Review final cards in Telegram | done | Five new cards delivered using the normal no-repeat path; owner confirmed useful explanations, expanding term notes and Saved feedback on 2026-12-10. | Preserve this accepted behavior during later checks. |
| 2. Add CI quality gates | done | Development push triggered CI run 1: tests, smoke and compilation passed on all four Linux/Windows, Python 3.11/3.14 combinations. | Owner reviews passing checks before main merges; main protection is not configured. |
| 3. Check VPS and reboot-safe secrets | blocked | Intended account has compatible Linux/Python/systemd, timezone data and outgoing source/Telegram access; token supplied without secret files and available after reboot, or the remaining manual recovery limitation explicitly resolved with the owner. | Owner selected ParsianStore and confirmed SSH also fails locally; they will check later. VPS work is waiting for the owner to resume after access is restored. No remote commands ran; do not keep retrying in the meantime. |
| 4. Preserve and recover saved preferences | in progress | Consistent protected SQLite snapshot preserves owner binding, votes and delivery history; isolated restore verified before transfer; compatible rollback steps recorded. | Local snapshot and separate restore verified on 2026-12-10 with SQLite backup API, integrity/foreign-key checks and complete logical comparison. Backup has owner-only Windows access and is Git-ignored. Transfer and host-side restore verification wait for task 3; take a fresh snapshot if local state changes. |
| 5. Deploy and accept daily operation | pending | One listener runs on the VPS; five cards arrive at 09:00 Asia/Tehran with the PC off; votes, no-repeat behavior, restart/reboot recovery and useful redacted logs checked on the actual host. | Complete tasks 3–4, follow the VPS runbook, then record live delivery and recovery evidence. |
| 6. First shared-channel publication and schedule | in progress | Five public posts confirmed; owner accepted archive/search/latest links and paired rerun sends zero duplicates. Actual 09:00 hosting still needs VPS acceptance. | Publication resumed 2026-12-11. Use the private digest timer for both stages when hosting resumes; do not enable a competing standalone channel timer. No VPS/timer activation yet. |

## Deferred scope

| Task | Status | Acceptance / next action |
| --- | --- | --- |
| Direct Reddit/X collection | pending | Deferred beyond first release. Investigate permitted free access only when resumed; do not assume scraping, paid APIs or a new account is authorized. |

## Completed checkpoints

| Task | Status | Evidence |
| --- | --- | --- |
| Core digest, feedback and description improvements | done | Owner-confirmed local flow; automated regression coverage and historical previews in [task-log.md](task-log.md). |
| Initial main push | done | `e52f4c4` verified by live remote-head query on 2026-12-10; owner handles future main merges. |
| Apply accepted documentation policy | done | Linked instructions, canonical queue/changelog, milestone status, definition of done and runtime decision; no application behavior changed. |
| Neutral feedback | done | Clears an earlier like/dislike without affecting other ratings or allowing repeats; old database reopen and native confirmation pass. Updated existing posts and future keyboards. |
| Independent channel publisher implementation | done | Permission check/preview/digest commands, separate public state and channel binding, private-feedback isolation, 88 regression tests and offline smoke; live permission/preview verified. Actual publication remains pending above. |

## Approved improvement sequence

Owner requested these one by one. [ideas.md](ideas.md) describes the scope; this is the only
status queue. Public daily publication resumed; VPS work stays paused. Guide/index pinning and
backfill imports remain separate future actions.

| ID / improvement | Status | Acceptance / next action |
| --- | --- | --- |
| I01 Public welcome and guide | in progress | Guest start/help/archive opens the channel without profiles or private access; offline guide and permission-checked explicit pin command pass. Confirm native welcome; guide publication/pinning awaits task 6. |
| I02 Selected backfill preview | done | Read-only offline preview and ordered selection IDs work; 10 real candidates reviewed with unchanged database hashes. No import or publication; those await owner approval/task 6 and later sending implementation. |
| I03 Topic hashtags/index | done | Eight stable tags render on new cards/previews. /topics, /index and offline archive-preview read confirmed public history; five real posts are now indexed. No posted/pinned index is auto-maintained. |
| I04 Owner chat controls | done | Owner-only /preview, /publish, /pause, /resume and /status; exact reviewed cards, expiring single-use confirmation and persistent pause pass isolated checks. Manual chat-publication gate stays separate from paired digest. Native control review pending; no hosting enabled. See [controls](owner-controls.md). |
| I05 Bookmarks | done | Owner-only Save button, /save, /saved PAGE and /unsave work with versioned private metadata; persistence, authorization, paging and unchanged votes/history verified. Owner accepted live save/list/removal on five fresh private posts. [Usage](bookmarks.md). |
| I06 Search/latest | done | /latest and literal case-insensitive /search return up to five links from the latest 500 confirmed public records. Owner accepted live posts and working links. Private data excluded; [scope](archive-search.md). |
| I07 Filters | done | Owner-only /filters and /filter topics/sources/platforms/reset persist private settings. New private batches/previews enforce them; queued plans, learned preferences, bookmarks and shared selection preserved. Platform mentions heuristic, native acceptance pending. See [filters](filters.md). |
| I08 Weekly best-of | done | Review draft uses confirmed public posts from seven Tehran dates; owner /weekly or offline weekly-preview can select up to five IDs. Newest-first proposal, owner editorial choice rather than popularity/private votes. Actual recap publication/recurrence remain separate future actions. [Usage](weekly.md). |
| I09 Major releases | pending | Next ordered slice: meaningful updates can revisit a project without ordinary repeats; define release identity/evidence. |
| I10 Clearer cards | in progress | Owner requested title-first layout without numbering/selection labels; renderer and five live public posts updated, duplicate topic line removed, use-case/facts/glossary retained. Source-backed purpose/example and cost/platform extraction improvements still pending; reproduce weak examples before changing extraction. |
| I11 More sources | pending | Permitted free sources with outage handling; next select source feeds. Reddit/X access remains unresolved. |
| I12 Community stats | pending | Aggregate popularity stays separate from personal taste; next define available anonymous metrics. |
| I13 Subscriber profiles | pending | Separate preferences, onboarding/settings/unsubscribe and privacy; next clarify minimum multi-user scope before data changes. |
| I14 Quiet batches | pending | One intended notification per batch with safe restart behavior; next specify first-post/resume behavior. |
| I15 Health reports | pending | Useful last-run/failure information without secrets; next add owner status using existing state. |
| I16 Corrections/moderation | pending | Explicit edit/pin actions on known posts; next define owner controls. Discussion moderation only if a discussion is added. |

Completion requires the [specification's acceptance conditions](spec.md#acceptance-and-tests),
not just code or a GitHub push. See [VPS runbook](vps.md) for the current operational limitations.
