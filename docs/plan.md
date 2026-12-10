# Implementation milestones

Current checkpoint: 2026-12-10. [pending.md](pending.md) is the authoritative priority queue;
this page summarizes milestones rather than maintaining a second task list.

| Milestone | State | Evidence / remaining acceptance |
| --- | --- | --- |
| Selection and persistence | Implemented | Topic/keyword learning, 3+2 picks, reversible votes and durable duplicate protection; isolated SQLite tests. |
| Public sources and descriptions | Accepted locally | GitHub, Show HN RSS/API fallback, selected documentation enrichment and bounded term notes; owner confirmed useful explanations, native expansion and voting on 2026-12-10. |
| Telegram commands and delivery | Working locally | Owner confirmed welcome, digest and votes; automated provider tests cover authorization, failures and restart behavior. |
| Setup and deployment templates | Written, host unverified | Beginner setup and systemd listener/timer runbook exist; intended Linux VPS not accessed. |
| Repository bootstrap | Done | Owner's first commit `e52f4c4` confirmed on GitHub `main`; subsequent agent work uses `development`. |
| Automated CI | Done | Development commit db8e141 passed four hosted jobs on Linux/Windows with Python 3.11/3.14: tests, offline smoke and compilation. |
| Shared channel publisher | Implemented, first publication held | Owner chose an independent feed; bot posting permission and real preview verified. No public sends; owner requested preview-only. Optional channel timer templates are uninstalled. |
| Unattended operation | Pending | Owner selected the ParsianStore VPS. Host prerequisites, reboot-safe secrets, state migration/restore and real 09:00 delivery remain in the queue. |

Fresh local verification: 88 tests with warnings treated as errors, offline smoke and compilation
passed on Windows/Python 3.14.0. See [task log](task-log.md) for exact evidence and limits.
No deployed release or release tag is established by the first GitHub push.
