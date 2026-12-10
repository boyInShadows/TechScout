# TechScout working agreement

## Repository and branch workflow

- Canonical repository: https://github.com/boyInShadows/TechScout.git (owner-supplied 2026-12-10).
- The first/bootstrap push must target `main`.
- After that first push, commit and push agent work to `development`.
- The user merges `development` into `main` themselves. Do not merge or push later work directly
  to `main` unless the user explicitly changes this rule.

## Project conventions

- Follow D:/tools/agents-shared/SHARED-RULES.md and the workspace instructions.
- Single-owner Telegram bot; preserve the confirmed intent in docs/spec.md.
- Python 3.11+, standard library only. Keep application modules in techscout/, tests in tests/,
  deployment templates in deploy/, and plans/logs/evidence in docs/.
- Secrets come only from environment variables, never files, code, arguments, or logs.
- Run `python -m unittest discover -s tests -v` and `python -m techscout demo` after a phase.
- Do not connect to a VPS, publish, or send live Telegram messages without the user's direction
  for that setup stage. Local tests use isolated SQLite databases and fake Telegram responses.
