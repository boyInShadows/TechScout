# Pending work

Checkpoint: 2026-12-10. This is the single current queue; statuses are **pending**, **in progress**,
**blocked**, or **done**. Work below is ordered by priority. Optional scope does not block release.

## Current position

- Local bot, first digest and voting: owner-confirmed working. Descriptions keep technical detail
  and add expandable local term notes. Daily target remains five English cards, 3 matched + 2 discovery.
- Repository: owner pushed `e52f4c4` to GitHub `main`; verified remotely today. Subsequent work
  uses `development`; see the task log for commit/push verification. Owner merges into main.
- Fresh checks: 68 tests, offline smoke and compilation pass on Windows/Python 3.14.0.
  [Test evidence](artifacts/status-2026-12-10-tests.txt) and
  [smoke evidence](artifacts/status-2026-12-10-demo.txt) are local ignored artifacts.
- Native Telegram acceptance passed by owner confirmation today. CI workflow is prepared;
  its hosted run and VPS/reboot/restore acceptance remain to verify.

## Required tasks

| Priority / task | Status | Observable acceptance | Next concrete action |
| --- | --- | --- | --- |
| 1. Review final cards in Telegram | done | Five new cards delivered using the normal no-repeat path; owner confirmed useful explanations, expanding term notes and Saved feedback on 2026-12-10. | Preserve this accepted behavior during later checks. |
| 2. Add CI quality gates | in progress | Existing test suite, offline smoke and compilation run automatically for development/main pushes and main pull requests; required failures resolved before merge. Linux/Windows with Python 3.11/3.14 checked. | Review and push the minimal workflow to development, then verify all hosted jobs. |
| 3. Check VPS and reboot-safe secrets | pending | Intended account has compatible Linux/Python/systemd, timezone data and outgoing source/Telegram access; token supplied without secret files and available after reboot, or the remaining manual recovery limitation explicitly resolved with the owner. | Confirm intended VPS OS/account, inspect prerequisites, and choose a secret-injection approach compatible with the host and shared policy. No VPS access performed yet. |
| 4. Preserve and recover saved preferences | pending | Consistent protected SQLite snapshot preserves owner binding, votes and delivery history; isolated restore verified before transfer; compatible rollback steps recorded. | After host selection, plan a stopped-process snapshot and test restore; transfer state separately from source. Never upload private state to GitHub or shadowBrain. |
| 5. Deploy and accept daily operation | pending | One listener runs on the VPS; five cards arrive at 09:00 Asia/Tehran with the PC off; votes, no-repeat behavior, restart/reboot recovery and useful redacted logs checked on the actual host. | Complete tasks 3–4, follow the VPS runbook, then record live delivery and recovery evidence. |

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

Completion requires the [specification's acceptance conditions](spec.md#acceptance-and-tests),
not just code or a GitHub push. See [VPS runbook](vps.md) for the current operational limitations.
