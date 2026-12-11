# Task log

## 2026-12-07 — local implementation

- Confirmed interview intent; user authorized local build after the stack explanation.
- Created an independent local Git repository under the requested telegramBots folder.
- Stack: dependency-free Python, SQLite, Telegram Bot API long polling, systemd timer on VPS.
- Scope: application, source readers, ranking/feedback, isolated tests, deployment templates,
  beginner instructions. No existing files or other agent work replaced.
- Implemented public GitHub search, RSS plus official Show HN fallback, short HTML-safe cards,
  topic/keyword preference learning, durable/reversible votes, and 3 matched + 2 discovery picks.
- SQLite reserves a daily plan and claims each send; successful sends do not repeat, definite
  rejection can resume, and ambiguous delivery stops for explicit resolution. Owner/chat/original
  message checks protect voting. Polling cursor persists across restarts.
- Added beginner Windows/BotFather setup, environment-only token handling, and Linux systemd
  listener/digest/timer templates for 09:00 Asia/Tehran. Templates are not installed.
- Real preview: first request batch was blocked by the local sandbox; a network-enabled read-only
  run worked. Initial public descriptions exposed mixed-language content; added script filtering
  and regressions. Final live preview collected 98 items and selected five English cards.
  RSS returned HTTP 502; the official HN API fallback supplied Show HN items. Nothing sent.
- Review caught discovery initially rewarding negative affinity; regression now verifies disliked
  content is penalized in discovery as well. In-memory mutation bypassing message binding made
  the owner/message authorization test fail as expected; original implementation retained.
- Final verification and remaining limitations: see docs/artifacts/verification.md.
- Next: user creates the Telegram identity through BotFather, stores the token privately, runs
  identify, and supplies VPS platform/access details for the later setup stage. No Telegram
  credentials, live messages, server access, commits, remote repository, or deployment yet.

### Beginner setup clarification

- User reports creating the bot and attempting Windows token setup. Read-only format check
  found the Windows user token variable missing; no value printed and no API request made.
- Split setup step 2 into separate commands with an explicit pause at the hidden token prompt.
  Pasting the token or joined command lines at the ordinary shell prompt does not complete setup.
- Documentation only; no application behavior changed or tests rerun.

### Richer descriptions after the first real digest

- User confirms receiving cards and rating them; reports descriptions are too short to explain
  what the technology actually does. Original formatter kept only one sentence/220 characters
  followed by a generic interest sentence. Updated the specification to prioritize useful explanations.
- Added public README / HN creator-post excerpts for selected candidates, a What it does section
  (up to three sentences/650 characters), and a Useful for section when supported by the source.
  Purpose statements stay first; setup, sponsor, navigation, and reference-file noise are filtered.
- Title-only candidates without usable context are replaced, retaining the 3 matched + 2 discovery
  split. Three passes bound the extra source work. No paid API/dependency or arbitrary webpage
  fetching added. Network allowlist/timeouts/size limits and HTML escaping remain in use.
- Added optional JSON article fields; old payloads load without a SQL migration. Display detail
  does not alter identity/features used for learning. No edits to the live bot database, no live
  sends or automatic edits of existing Telegram messages. The existing listener can keep receiving votes.
- TDD regressions include full sentences, purpose over reference-file descriptions, real use cases,
  unavailable documentation, sparse-card replacement, HTML safety, old-payload compatibility, and
  persisted enriched delivery without vote changes or repeat README calls on a completed rerun.
- Verified: 47 tests pass with warnings treated as errors; offline smoke and compilation pass.
  Public-source previews used a separate ignored database; raw evidence is under docs/artifacts/.
- Next: review the updated local preview, then let the next digest use the improved descriptions;
  VPS deployment and reboot-safe secret setup remain pending.

### Preview quality corrections

- User pasted a real preview containing a bank-bonus listing, overlapping AI discoveries, a
  key-configuration paragraph labeled Useful for, marketing claims, and a removed local API address.
- Added a cached-candidate relevance guard for financial promotions without engineering evidence;
  genuine banking APIs/SDKs remain eligible. Discovery now prefers separate/new topics when
  suitable non-negative alternatives exist, falling back without forcing disliked topics.
- Shared excerpt cleanup retains local endpoint addresses, shortens external URLs to domains,
  removes empty parenthetical fragments and incomplete code lead-ins, and filters recognizable
  slogans/superlatives while retaining an explicit capability after a dash where available.
- Key-configuration prose is rejected as a use case during extraction and rendering, including
  older cached display details. Slogan-only candidates are replaced instead of rendered as titles.
- Terminal preview preserves card paragraphs. No dependency, schema, vote/history edit, real
  Telegram send/edit, or VPS access. Source extraction remains heuristic, not semantic rewriting.
- Verified: 58 tests pass with warnings treated as errors, offline smoke, compilation, and cached
  public-candidate replay with a synthetic AI preference and a financial-listing regression.
  Evidence: docs/artifacts/quality-tests.txt, quality-demo.txt, quality-replay.json.
- Next: user reruns preview to review relevance/readability; full plain-English paraphrasing and
  VPS deployment remain separate decisions under the free-first constraint.

### Wrapped README bullet regression

- User's next real preview has broader discovery topics but GuacPanel text starts mid-sentence
  and ends with "so pages." Reproduced against the public project README, fetched without bot
  credentials. The parser flushed bullet paragraphs before reading their indented continuation.
- Removed that premature flush. Two red-then-green regressions cover preserving the beginning
  and continuation of wrapped bullet sentences. No general rewrite, dependency, data migration,
  live bot database edit, Telegram send/edit, or process restart.
- Verified: 60 tests with warnings treated as errors, offline smoke and compilation pass. Real
  downloaded README replay now retains complete clauses. Evidence: docs/artifacts/
  wrapped-sentences-tests.txt, wrapped-sentences-demo.txt, guacpanel-fixed-preview.txt.
- Code graph coverage tool was unavailable (transport closed); current source and direct caller
  search were used for this bounded parser fix.
- User subsequently chose retained technical detail with unfamiliar terms explained; see below.

### Technical detail with term explanations

- Explicit user choice: retain technical detail and explain unfamiliar terms. Implemented a
  curated local glossary instead of changing the main description into an everyday-language rewrite.
- Recognized terms are deduplicated, ordered by first mention, and shown in an expandable
  Terms explained block using Telegram's documented HTML format. Definitions cover the examples
  from the user's previews (AI, diagram, GPU, container and web-development terminology).
- Notes fit a bounded UTF-16 text budget; HTML remains escaped. No model/API cost, dependency,
  extra source requests, database/schema change, familiarity tracking, or change to votes.
- Primary documentation checked for less familiar definitions and Telegram formatting; references
  recorded in docs/sources.md. Native expansion has not yet been tested in the live Telegram client.
- Verified: 68 tests pass with warnings treated as errors, offline smoke and compilation pass.
  Tests cover aliases, word boundaries, deduplication/order, unchanged technical text, term coverage,
  absent empty blocks, and complete-message length including Unicode. Example: docs/artifacts/terms-preview.txt.
- Next: user previews the new notes; future new digests use them. Existing messages remain as
  originally sent. Glossary coverage is finite; VPS deployment/reboot-safe secret setup still pending.

### Repository and memory handoff — 2026-12-10

- User supplied https://github.com/boyInShadows/TechScout.git as the canonical repository.
- Owner workflow: the first/bootstrap push targets main; all subsequent agent commits/pushes
  target development. The owner performs development-to-main merges themselves.
- Saved the rule in project AGENTS.md and the existing shadowBrain project/daily/task notes.
  Existing summaries capture implementation, user-confirmed local digest/voting, description fixes,
  technical-term preference, and historical 68-test/smoke/compile verification.
- Observed local state: main is unborn, application files remain untracked, no commits and no
  configured remote. No remote verification/configuration, commit, push, or merge performed in
  this memory-update task. Application tests were not rerun for documentation-only changes.
- Next repository action, when requested: check remote contents, preserve any existing history,
  perform fresh verification/secret checks, make the first push to main, then use development.
  VPS setup, reboot-safe secret injection and native Telegram term-expansion acceptance remain open.

### Policy alignment and repository status — 2026-12-10

- Read the updated shadowBrain policy router and relevant foundation, security/data, verification
  and operations rules. Used documentation/ADR and Git guidance; preserved existing document names.
- Owner's initial commit `e52f4c4c67799134f606cb6532a29715c3fc474a` is present on local main,
  origin/main and live GitHub main. A read-only remote-head query confirmed no development head;
  created local development for subsequent agent work. No new commit, push or merge in this task.
- Added docs/pending.md as the sole priority queue with statuses, acceptance and next actions.
  Linked it from AGENTS/README; made plan.md a milestone overview, retained docs/CHANGELOG.md,
  and recorded the existing runtime choice in docs/decisions/0001-single-owner-runtime.md.
  CLAUDE.md imports the same project agreement. Updated configuration/privacy notes, actual
  versus intended environments, release acceptance, completed onboarding and state-migration caveat.
- Fresh verification on Windows/Python 3.14.0: 68 tests with warnings treated as errors, offline
  smoke and warning-strict compilation pass. Evidence: docs/artifacts/status-2026-12-10-tests.txt
  and status-2026-12-10-demo.txt. Smoke uses fictional cards, real isolated SQLite and fake Telegram;
  it verifies 3+2 delivery, duplicate suppression and replacement votes without network/credentials.
- Application code, live bot state and systemd templates unchanged. Live source preview, native
  term expansion, CI execution, Linux compatibility, VPS access, backup/restore and deployment
  were not performed. Those outstanding checks are recorded in the canonical queue.
- Documentation verification: 34 local links and the CLAUDE.md import resolve; final diff
  whitespace check passes. Updated the shadowBrain handoff and today's linked capture.
- Next: review a new card's term notes, then add minimal CI and prepare the intended VPS with
  recoverable preferences and a resolved reboot-secret strategy before unattended daily delivery.

### Native card acceptance and CI — 2026-12-10

- User authorized working through the unfinished queue. Checked existing owner binding without
  printing identifiers/secrets; five saved votes existed. No local listener was running.
- Started one temporary listener and ran the normal digest: collected 122 public items with
  zero source warnings, then sent five new cards with the normal durable no-repeat mechanism.
  Owner explicitly confirmed useful main explanations, readable expandable definitions and
  Saved feedback for a like/dislike tap. Task 1 is complete by native-client owner acceptance.
- Added .github/workflows/ci.yml for development/main pushes and main pull requests: four jobs
  cover Linux/Windows and Python 3.11/3.14. Existing regression tests, offline smoke and compilation
  use warnings-as-errors, no bot credentials and no live sends. Official MIT actions use verified
  v7 commit pins, contents-read permission and no persisted checkout credentials.
- Local checks pass: 68 tests, offline smoke and compilation; evidence in docs/artifacts/
  ci-2026-12-10-tests.txt and ci-2026-12-10-demo.txt. Hosted execution remains to verify after push.
  Main is currently unprotected; owner must review checks before merging. No automatic merge or
  branch-protection change is implied. VPS details requested before host operations.
- Pushed db8e141 to development. [CI run 1](https://github.com/boyInShadows/TechScout/actions/runs/48578499316)
  completed successfully: all four Linux/Windows with Python 3.11/3.14 jobs passed. The GitHub
  connector supports reads here; publication used the existing authenticated Git transport.
  Main remains at the owner's bootstrap commit. Stopped the temporary local listener after
  acceptance; no background test listener remains.
- Owner selected the existing ParsianStore VPS. Retrieved its saved SSH alias and relevant
  vault access notes; remote checks use strict host-key verification and noninteractive auth.
  No new password/key entry, credential copying or server policy change is part of these checks.
- Two bounded attempts to the saved ParsianStore alias timed out during SSH banner exchange,
  before authentication or remote command execution. Owner asked to check `ssh parsianstore`
  locally. No server services, SSH configuration, firewall, users or credentials changed.
- Prepared a recovery checkpoint while awaiting connectivity: SQLite backup API read the existing
  database in read-only mode into a new snapshot, then restored that snapshot to a second isolated
  database. Full logical contents matched source/snapshot/restore; integrity and foreign-key
  checks passed. Preserved 320 articles, five votes, two metadata rows and ten deliveries without
  logging personal rows. Verified backup directory/files allow only the current Windows user;
  location data/backups/20261210-185208 is Git-ignored. No original data overwritten or removed.
- Recorded compatible rollback and migration instructions. Local backup is complete; transfer,
  VPS restore, reboot-secret strategy and actual 09:00 delivery remain unverified. A new snapshot
  is needed if local votes/deliveries change after this checkpoint.

### Neutral feedback — 2026-12-10

- Owner confirmed ParsianStore SSH also fails locally and will check later. VPS work remains
  waiting for their return; no further SSH retries or server changes in this feature task.
- Added 😐 Neutral between Like/Dislike with callback value 0. Store.vote validates -1/0/1;
  neutral deletes that post's rating, removing its topic/keyword contribution without diluting
  other ratings. Delivery history remains intact. No schema migration, dependency or paid API.
- Test-first verification: new keyboard/reset/reopen checks failed against the original code.
  After implementation, all 74 tests pass with warnings as errors; offline smoke now exercises
  like/dislike replacement, repeated neutral and no redelivery; compilation passes.
  Coverage reports flagged metadata freshness, so the relevant source and literal call sites
  were read directly after graph lookup. Evidence: docs/artifacts/neutral-*-bot.txt,
  neutral-red-store.txt, neutral-tests.txt and neutral-demo.txt.
- Telegram's documented editMessageReplyMarkup updated buttons on all ten confirmed, owner-bound
  delivered messages. Confirmed each response's message ID/markup; complete logical DB comparison
  before/after matched. No card text changed or resent. Existing API errors remain token-safe.
- Started a single temporary updated listener; owner explicitly confirmed “Yes, Neutral saves.”
  Neutral choices are genuine preference changes. The earlier recovery snapshot predates these
  interactions; take a fresh snapshot before eventual migration. Updated help/setup/spec/runbook.
- Remaining: owner restores VPS access, then prerequisites and reboot-secret choice, fresh state
  migration/host restore and real 09:00 delivery/recovery acceptance. Reddit/X remains deferred.

### Shared channel publisher and improvement proposals — 2026-12-10

- Owner created @techScoutt and chose a separate shared feed over publishing personal picks.
  Read-only Bot API calls confirmed a channel and this bot's administrator/posting permission.
- Added channel-check, channel-preview and channel-digest. Public state uses a separate file,
  explicit public role and numeric channel binding; reuse/retargeting/private callbacks and
  voting against channel state fail safely. Shared picks use core-interest defaults, not private
  weights. Same rendered explanations/term notes; no private rating buttons or subscriber profiles.
- Reused the durable delivery loop, preserving private behavior. Public success validates both
  message ID and destination; failures remain queued/uncertain and require deliberate recovery.
  Generic resolve reports the appropriate resume command when pointed at channel state.
- Test-first channel checks initially failed against unsupported routing; an extra failing check
  caught preview state being usable for private voting, fixed by marking public role on preview.
  Verified 88 tests with warnings treated as errors, offline smoke (including independent channel
  delivery, private-profile isolation and no repeats), and compilation. Evidence:
  docs/artifacts/channel-red.txt, channel-role-red.txt, channel-tests.txt and channel-demo.txt.
- Configured non-secret TECHSCOUT_CHANNEL in Windows user env. Real implemented channel-check
  passes. Real preview collected 122 candidates with zero source warnings; no sends or delivery
  reservations. Owner explicitly selected keep-preview-for-now: no channel post or channel timer
  activation authorized until they resume. Preview evidence: docs/artifacts/channel-live-preview.txt.
- Added optional channel user-service/timer templates for 09:00 Tehran, not installed or host-tested.
  VPS work remains on hold; no SSH retries, server changes or subscriber data collection.
- Documented the accepted design, configuration/recovery and 16 optional improvement ideas.
  Optional ideas are not required tasks. Native public posting and actual timer acceptance remain
  pending owner publication approval and VPS availability; private bot remains owner-only.

### I01 public welcome and guide — 2026-12-10

- Owner approved the improvement sequence one step at a time; public publication and VPS holds
  are preserved. Added guest /start and /help plus /archive for all private-chat visitors, linking
  only a validated public @channel. Personal commands/votes remain owner-only. No subscriber
  profiles, conversations or IDs are stored by this handler; polling retains its existing cursor.
- Added guide-preview, requiring no token/database/network, and channel-pin-guide with an explicit
  positive existing message ID. Pinning verifies bot identity, channel and Post/Edit permission,
  requests no notification, and does not send posts or remove other pins. Not invoked live.
- Test-first regressions failed before implementation. 95 tests, offline smoke and compilation
  pass; evidence: docs/artifacts/welcome-red.txt, welcome-tests.txt, welcome-demo.txt and
  channel-guide-preview.txt. Graph transport/index coverage unavailable; affected source read directly.
- Guide draft describes planned rather than active scheduling. Public /start behavior tested with
  fake guest updates; native owner /archive test uses one temporary listener. Publication remains
  preview-only; backfill is the next sequence item and must also stay unpublished while held.

### I02 selected-history backfill preview — 2026-12-10

- Added backfill-preview with optional stable source-URL IDs and bounded --limit (1–50).
  Source/destination SQLite connections use mode=ro; missing files are not created. Only
  confirmed private deliveries with public GitHub/Show HN article payloads are eligible.
- All channel reservations, including uncertain sends, are excluded. Explicit IDs preserve
  order, deduplicate and fail clearly if unavailable; default scan is bounded to 500 confirmed
  records. No ratings, chats, private send timestamps or message IDs are printed; stored public
  source dates remain visible. No network, credentials, imports, reservations or sends.
- Test-first checks initially failed because the command did not exist. Now 103 tests pass with
  warnings as errors, plus offline smoke/compilation. Tests exercise full CLI plus real isolated
  SQLite, read-only byte preservation, explicit selection and privacy/role/path/error guards.
  Evidence: docs/artifacts/backfill-red.txt, backfill-green.txt and backfill-tests.txt.
- Real CLI preview produced ten candidates in docs/artifacts/backfill-live-preview.txt, with
  both actual database file hashes unchanged. No live Telegram/VPS operation. Graph metadata
  freshness was uncertain; affected source/DDL read directly after graph lookup/coverage check.
- I02 preview is complete; actual import/posting remains a future implementation after owner
  approval under task 6. Next ordered improvement is I03 topic hashtags/index. Both existing
  publication and VPS holds remain in force.

### I03 topic hashtags and archive index — 2026-12-10

- Added one stable tag mapping covering all eight existing topic keys, with deduplication and
  no new learning features/weights. New private/channel cards and backfill previews use tags;
  existing Telegram messages are not edited retroactively. Tags fit the existing term-note budget.
- Added read-only archive-preview with topic filtering and bounded limits, plus public /topics
  and /index [topic] private-chat replies. Only sent rows with confirmed positive message IDs link
  to the channel bound in public history. Private databases are rejected. Shared read-only SQL
  helpers moved into history.py to keep module dependencies acyclic; no schema migration.
- Guest index responses show at most five posts and stay within the UTF-16 budget even for long
  Unicode titles. CLI snapshots default to 20, allow 1–50, and scan at most 500 confirmed records.
  Counts describe the shown page; no profiles, private ratings or chat data are returned/stored.
- Test-first checks failed before implementation. 111 tests pass with warnings as errors, offline
  smoke and compilation. Evidence: docs/artifacts/topics-red.txt, topics-chat-red.txt,
  topics-tests.txt and topics-demo.txt. Graph metadata freshness was uncertain; affected source read.
- Actual archive/tagged-backfill reports generated offline; both database file hashes unchanged.
  Public index is correctly empty because channel publication is still held; fixtures test actual
  message-link construction. No Telegram sends, public edits/pins, schedule activation or VPS calls.
- Answered the automation question in docs/automation.md: rendering/learning/replies are automatic
  when their digest/listener runs, but CI is not hosting, the 09:00 schedule is inactive, and index
  publication/backfill/guide pinning still need deliberate approval/actions. I04 owner chat controls
  is next. Existing publication and VPS holds are preserved.

### I04 owner chat controls — 2026-12-11

- Added owner-only /preview, /publish, /pause, /resume and /status to the configured private
  listener. Both sender and private chat must match; guests/groups cannot access public control
  state. Explicit listener --channel/--channel-db options are passed through to these controls.
- Private preview freezes exact card text, current public plan/destination and a 15-minute
  single-use confirmation. It makes no delivery reservations. Chat publication defaults to
  disabled unless TECHSCOUT_CHAT_PUBLISH_ENABLED=1 is deliberately supplied after the owner
  resumes public publication. /publish first shows /publish confirm CODE; no generic command posts.
- Confirmation rechecks current channel permissions, destination, Tehran day, expiry and unchanged
  daily plan. Approval consumption and reservation are atomic. Existing no-repeat/uncertain-send
  protections remain; definite failures require a new review, uncertain sends need manual resolution.
- Persistent channel pause applies before planning and atomically on each delivery claim, including
  channel CLI/timer sends; it survives reopen. Resume clears approval and sends/schedules nothing.
  The listener is sequential, so an in-flight batch finishes before its queued /pause is processed.
  Private votes/history are preserved; public pause does not stop private delivery.
- Test-first import failed before implementation (docs/artifacts/controls-red.txt). All 126 tests
  pass with warnings as errors, offline smoke and compilation on Windows/Python 3.14. Evidence:
  docs/artifacts/controls-tests.txt, controls-demo.txt and owner-controls-demo.txt. Fifteen new
  checks use isolated real SQLite and fake Telegram: authorization, default gate, replay/expiry,
  exact reviewed output, changed permissions/destination/plan, cross-process pause, error recovery,
  preserved private state and actual CLI-listener routing. Graph freshness gaps required source
  reads; no complete graph audit claimed. No dependencies or database schema migration added.
- Live Telegram commands are not yet owner-accepted; no real messages, public publication/pins,
  environment changes, listener startup, timer activation or VPS calls performed. Both holds remain.
  Updated setup/channel/automation documentation and the canonical queue; next is I05 owner bookmarks.

### I05 owner bookmarks and five private test cards — 2026-12-11

- Added 🔖 Save on personal cards plus /save, paginated /saved [PAGE], and /unsave ID.
  Replying /save or /unsave to an older confirmed personal card works without editing old posts.
  Saving is idempotent and adds no rating/learning weight; removal leaves votes/history intact.
- Used atomic versioned owner_bookmarks_v1 metadata (at most 500 unique delivered IDs) in private
  state, without schema changes or initialization writes. Unsupported/malformed metadata fails
  without replacement. Channel stores, guest/group requests and wrong original message IDs are
  rejected. Saved output is HTML-safe, bounded to five cards per page and within Telegram's budget.
- Test-first checks failed before implementation. All 133 tests, warnings-as-errors, offline smoke
  and compilation pass on Windows/Python 3.14. Seven bookmark checks cover persistence, repeated
  save/removal, authorization, old-card replies, capacity/corruption, pagination and unchanged votes/
  delivery history. Evidence: docs/artifacts/bookmarks-red.txt, bookmarks-tests.txt and bookmarks-demo.txt.
  Graph coverage flagged stale/new sources, so affected files were read directly; no full audit claimed.
- Owner explicitly requested five private test posts before PC shutdown. Stopped the verified older
  local module listener, created protected SQLite snapshots under data/backups/20261211-001610-bookmarks,
  verified integrity/foreign keys and a full isolated logical restore, then started the updated
  listener hidden with ignored local logs. Credentials stayed in the environment; numeric owner/
  chat IDs were omitted from reports, notes and process arguments.
- Normal digest collected 102 public items with one Show HN HTTP 502 warning and sent exactly five
  new personal cards for today's Tehran date. Read-only history check confirms five sent rows with
  positive message IDs; history was not reset. Owner then explicitly confirmed Save acknowledgement,
  /saved listing and /unsave removal all work natively. Listener error log was empty at verification;
  listener remains running while the PC is on. This is native bookmark acceptance, not VPS acceptance.
- Public/channel state was not published, imported, pinned or scheduled. Publication/VPS holds remain;
  the backup predates the new cards/bookmarks and must be refreshed before migration. Updated queue,
  setup and automation docs; next authorized slice is I06 bounded search/latest archive links.

### I06 search/latest, paired publication and card layout — 2026-12-11

- Added public /latest and /search WORDS plus offline archive-preview --latest/--search. Searches
  use literal casefolded words across public title/explanation/use-case/topics, at most eight words/
  80 characters, and inspect at most 500 confirmed records. Five-result replies stay within the
  existing Unicode/Telegram budget; invalid queries, private histories and unconfirmed posts are
  rejected/excluded. Latest reverses batch slots as well as days. Explicit listener --channel-db
  now reaches public archive handlers; no profiles, private ratings/bookmarks or query persistence.
- Owner explicitly resumed publication and reconfirmed separate public picks in the same digest
  run. Added default-off TECHSCOUT_CHANNEL_WITH_DIGEST=1 configuration, early target/separate-
  persistent-path checks and independent sequential stages. Reruns can complete missing public
  delivery after private success; channel pause/failure never repeats completed private cards.
  Standalone channel commands remain; previews/chat replies never trigger automatic public sends.
- Test-first search and paired-delivery checks failed before implementation. Owner then confirmed
  live /latest and /search links and requested cleaner post structure. Added title-first renderer,
  What it does / supported Use it for, compact source/date/pricing, source link, hashtags and
  expandable definitions. Removed visible numbering, selection labels and Picked for text. Internal
  3+2 selection stays unchanged. Simplified renderer inputs and updated all callers; preserved
  topic validation after removing the old label exposed its implicit corruption check.
- All 146 tests, warnings-as-errors, offline smoke and compilation pass on Windows/Python 3.14.
  Evidence: docs/artifacts/search-red.txt, coupled-red.txt, card-layout-red.txt,
  search-coupled-tests.txt and search-coupled-demo.txt. Coverage flagged stale/new sources; direct
  source reads followed graph lookups/traces. No claim of an exhaustive graph audit.
- Refreshed public preview (64 items, GitHub rate-limit/Show HN warnings), verified current posting
  permission, and protected private/public SQLite snapshots under data/backups/20261211-004057-channel-start.
  Integrity/foreign-key and isolated logical restore checks passed. Saved only the nonsecret coupling
  flag in Windows user environment, restarted the verified local listener, and ran normal digest.
  Actual run collected 104 public items with one Show HN 502 warning, sent zero repeated private
  cards and five new channel cards. Rerun sent zero in both feeds; read-only checks confirm exactly
  five positive message IDs in each daily plan. Owner accepted public visibility and working links.
- On the owner's layout follow-up, edited exactly those five confirmed current channel messages
  with editMessageText. Telegram confirmed unchanged destination/message IDs and title-first text;
  local public-history file hash was unchanged. No replacement/new messages, private retro-edits,
  arbitrary imports or pins. Live appearance after the edit has not yet been owner-accepted.
  Readable evidence: docs/artifacts/channel-card-layout.txt, archive-live-latest.txt and archive-live-search.txt.
- Final updated listener is running locally with empty error log at verification. Actual 09:00
  VPS/PC-off operation stays paused/unverified; no SSH or timer installation/enabling. Future hosting
  uses one private digest timer for both stages with matching public-state path. Latest backup
  predates public deliveries and must be refreshed before migration. Next ordered slice: I07 filters;
  I10 source-detail/compatibility work remains open despite the completed layout change.

### I07 private recommendation filters — 2026-12-11

- Added owner-only /filters review and /filter topics/sources/platforms/reset. Categories combine
  with AND, values within each category with OR. Fixed allowlists and case-insensitive parsing
  reject invalid settings before mutation. Platform matching uses explicit source-text mentions,
  not verified compatibility; unknowns are excluded when a platform filter is active.
- Versioned private_filters_v1 metadata persists atomically without schema change or default writes.
  Reset clears only explicit filters and can recover malformed filter metadata. Private preview
  and new private delivery plans enforce filters, including discoveries; queued plans retain their
  original picks. Restrictive filters fail before reservations instead of using unrelated filler.
  Public selection ignores private filters; paired command still stops if its private stage fails.
- Eight new tests cover combined filters, discovery enforcement, guest/group/forged-chat rejection,
  invalid values, persistence/corruption/reset, unchanged votes/bookmarks/history, restrictive
  failure, queued-plan stability, private CLI preview and public isolation. All 154 tests pass with
  warnings as errors, offline smoke and compilation. Evidence: docs/artifacts/filters-red.txt,
  filters-focused.txt, filters-tests.txt and filters-demo.txt. Graph freshness gaps required direct
  source reads. No new dependencies, source requests, compatibility claims or subscriber data.
- No digest, public posts, timer changes or VPS calls performed for this slice. Native filter
  command acceptance remains pending. Replaced only the known local listener with the updated
  process; no settings changed on startup, and the error log was empty at verification.
  Documentation/queue updated; next ordered slice is I08
  reviewed weekly best-of, whose definition must be settled before any recurring publishing job.

### Filter reply clarification, duplicate polling and I08 weekly review — 2026-12-11

- Owner reported full all/all/all filter replies and repeated HTTP 409 in their terminal listener.
  Read-only state inspection confirmed unrestricted filters, consistent with reset/default state;
  this does not demonstrate failed save commands. Replaced repeated full help with distinct short
  saved/reset acknowledgements, compact /filters state, and /filter help for choices. Send commands
  separately; reset intentionally clears previous explicit filters, never ratings/bookmarks.
- Process inspection confirmed the agent-started hidden listener and the owner's terminal copy
  were both running. Stopped only the known agent-owned process; left the terminal copy alone.
  No new hidden listener was started. Preserve numeric HTTP/body status without secret/error-body
  exposure; getUpdates 409 now stops with a clear duplicate/webhook action and no retry/cursor advance.
  Transient network retries remain. Owner must restart their one existing terminal listener to
  load updated code. Added the single-listener rule to AGENTS and setup troubleshooting.
- Added owner /weekly [IDs] and offline weekly-preview [IDs]: at most five confirmed public posts
  from seven inclusive Tehran dates, bounded to 500 records. Default newest-first shortlist, owner
  editorial selection rather than community popularity or private preferences. Ordered selection,
  original bound-channel links and compact source descriptions support review. Missing/empty
  history is honest; corrupt/unbound/private/uncertain/skipped records cannot form a recap.
- I08 review preview is complete; actual public recap publishing and recurrence remain a separate
  future action, with no scheduled job or automatic send. Public daily paired delivery is unchanged.
  No live messages, digest, source collection, saved settings change, pins or VPS work performed.
- All 164 tests, warnings-as-errors, offline smoke and compilation pass. Added HTTP/body conflict,
  no-retry/cursor, filter-message and weekly read-only/privacy/selection/window/Unicode/corruption
  checks. Test-first evidence: docs/artifacts/conflict-red.txt and weekly-red.txt; final evidence:
  weekly-conflict-tests.txt and weekly-conflict-demo.txt. Graph coverage freshness was incomplete;
  affected source read directly. Native updated filter/weekly acceptance remains pending.
- Next ordered slice: I09 meaningful-release tracking; VPS hold remains. User-terminal ownership
  must be respected: request its restart, never add a competing hidden polling process.
