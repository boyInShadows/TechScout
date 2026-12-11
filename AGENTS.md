# TechScout working agreement

## Repository and branch workflow

- Canonical repository: https://github.com/boyInShadows/TechScout.git (owner-supplied 2026-12-10).
- Bootstrap is complete: the owner pushed `e52f4c4` to `main` (verified 2026-12-10).
- Commit and push subsequent agent work to `development`.
- The user merges `development` into `main` themselves. Do not merge or push later work directly
  to `main` unless the user explicitly changes this rule.

## Project conventions

- Follow [shared rules](D:/tools/agents-shared/SHARED-RULES.md), workspace instructions, and the
  [shadowBrain policy router](D:/coding/SecondBrain/shadowBrain/docs/project-rules.md).
  Load only relevant rule modules and skill-guide rows; capture important outcomes without secrets.
- Single-owner Telegram bot with an owner-operated public channel; preserve the confirmed intent
  in [the specification](docs/spec.md). Keep channel/private state, history and feedback separate;
  public publishing and recovery are described in [docs/channel.md](docs/channel.md).
- Owner resumed channel publication on 2026-12-11: normal private digest also runs the separate
  five-pick shared feed when TECHSCOUT_CHANNEL_WITH_DIGEST=1. Preserve independent state/learning,
  durable no-repeat delivery and /pause. VPS work still waits for restored access; do not install
  or enable timers, import old cards, pin guides/indexes or perform unrelated public edits.
- Use [docs/pending.md](docs/pending.md) as the sole current task queue. The
  [plan](docs/plan.md) summarizes milestones; record notable changes in the established
  [docs/CHANGELOG.md](docs/CHANGELOG.md) and verification in [the task log](docs/task-log.md).
- Python 3.11+, standard library only. Keep application modules in techscout/, tests in tests/,
  deployment templates in deploy/, and plans/logs/evidence in docs/.
- Secrets come only from environment variables, never files, code, arguments, or logs.
- Keep one listener per bot. Do not start a hidden listener alongside the owner's terminal copy;
  after updates, ask the owner to restart that existing terminal rather than creating a duplicate.
- No dependency installation or build step: run from the project root using Python 3.11+.
- After a phase and before a push, run `python -W error -m unittest discover -s tests -v`,
  `python -m techscout demo`, and `python -W error -m compileall -q techscout tests`.
- Windows/Python 3.14 is locally verified; Linux/Python 3.11+ is an intended VPS target,
  pending checks on the actual host. Preserve SQLite votes and delivery history during updates.
- Use [setup](docs/setup.md), [VPS operations](docs/vps.md), and
  [runtime decision](docs/decisions/0001-single-owner-runtime.md) for configuration and boundaries.
- Do not connect to a VPS, publish, or send live Telegram messages without the user's direction
  for that setup stage. Local tests use isolated SQLite databases and fake Telegram responses.
