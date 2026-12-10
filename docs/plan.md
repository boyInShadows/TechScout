# Implementation plan

1. Selection and persistence: article normalization, seeded interests, vote learning, 3+2 picks,
   daily plans and duplicate protection. Verify ranking and SQLite tests.
2. Sources: GitHub search and RSS parsing, bounded HTTPS, partial outages, honest age/pricing.
   Verify fixtures and real read-only preview.
3. Telegram: owner-only commands/votes, polling cursor, durable delivery states, safe errors.
   Verify fake-provider integration and failure/restart tests.
4. Beginner setup and systemd timer/listener templates. Verify full suite, offline demo, compile,
   real source preview, and source/secret review; record exact limits in docs/task-log.md.

No remote publication, deployment, paid service registration, or token creation in this phase.
