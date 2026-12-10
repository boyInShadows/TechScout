# Source choices and limits

Checked against official documentation on 2026-12-07. Free access can change.

| Source | First-version behavior | Limit |
| --- | --- | --- |
| GitHub REST repository search | Five public topic searches: web-development, llm, automation, mobile, hardware; 20 results each, at least 20 stars, pushed in the last 30 days | Unauthenticated search is rate-limited (currently 10 requests/minute); repeated previews may hit limits. Creation date is shown honestly, even if a repository was updated recently. Stars are a rough filter, not an endorsement. |
| Show HN via hnrss.org, with official HN API fallback | Up to 60 RSS posts; if unavailable/empty, up to 12 Show HN items through the official API; computer-tech filter | hnrss.org is a third-party RSS provider; title-only posts cannot support detailed summaries. Shared date is not a product's release date. |
| Reddit | No direct collector enabled | Access and authorization must be established before choosing a supported integration. No promise of free unrestricted access. |
| X / Twitter | No direct collector enabled | Current official API pricing is pay-per-use; excludes it from this free-first implementation. Links might still be discovered through other sources. |

No arbitrary website crawling, article-body scraping, login-cookie reuse, or following source
instructions. Outbound calls are bounded to 2 MiB and fixed service hosts, with timeouts and
redirects refused. A failed source does not discard the others. If fewer than five eligible
unseen items remain, delivery fails clearly rather than repeating or inventing items.

Pricing detection uses explicit source wording and repository license metadata, not guesses about
commercial plans. “Code license: MIT; hosted pricing unverified” is intentional. At most one
source-reported paid tool is selected per digest, but unknown prices cannot be classified reliably.
Check a tool's current official price before deciding to use or buy it.

Descriptions combine a project's purpose statement with selected documentation excerpts. Only
selected candidates receive public README / HN creator-post lookups. The extractor skips code
blocks, setup sections, sponsor text and navigation, preferring purpose and use-case paragraphs.
Up to three selection/enrichment passes can replace title-only posts with better-described picks;
successful documentation results are reused within that preparation, while API quotas can still
force shorter source-description fallbacks. At most 15 candidate slots are considered per run.
No vendor webpages, README-linked URLs, or arbitrary document links are fetched or executed.
Useful-for text is included only when a source supports it. These are excerpts, not a model's
plain-English paraphrases, and wording/claims retain the source's limitations. Feedback is
topic/keyword learning, not semantic model training. A rating applies to the whole card; no rating
means no preference change. The profile and delivered URLs remain on your host; no AI provider
receives your preferences. Telegram receives the cards and button interactions.

Quality rules reject recognizable slogan-only candidates, omit universal marketing claims where
they can be separated from a concrete capability, and avoid using API-key configuration as a
practical example. Financial account/bonus listings are excluded unless the description shows
engineering content such as an API or SDK. This is a narrow relevance guard, not a general
semantic understanding of every topic. It also applies to previously cached candidates.
Discovery prefers different subject tags from matched picks and its preceding discovery when
unrated/positive alternatives exist; known negative feedback is not overridden just for variety.
Repeated AI tools can still appear when the eligible pool offers no suitable alternative.

The user chose technical detail with unfamiliar terms explained. A local glossary adds definitions
only for recognized terms in the visible card, deduplicated and ordered by first mention. Terms
are general computing explanations, not extra capabilities attributed to a featured project.
An expandable HTML block keeps the notes separate; a UTF-16 text budget bounds the whole message.
The glossary is curated, not exhaustive or personalized, and is not an AI paraphrasing service.
Primary checks for the less familiar entries and message format:

- [Telegram HTML expandable block quotations](https://core.telegram.org/bots/api#html-style).
- [NVIDIA CUDA programming guide](https://docs.nvidia.com/cuda/cuda-programming-guide/index.html).
- [Apple Metal overview](https://developer.apple.com/metal/).
- [Vulkan documentation](https://docs.vulkan.org/spec/latest/index.html).
- [Zig overview](https://ziglang.org/intro/overview/).
- [gVisor architecture overview](https://gvisor.dev/docs/).
- [Linux EROFS documentation](https://docs.kernel.org/filesystems/erofs.html).
- [Open Container Initiative overview](https://opencontainers.org/about/overview/).
- [BPMN standard](https://www.bpmn.org/).
- [Terraform introduction](https://developer.hashicorp.com/terraform/intro).
- [Inertia introduction](https://inertiajs.com/).
- [Microsoft RAG overview](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview).

The conservative text filter rejects predominantly non-Latin descriptions and bilingual text
with substantial non-Latin content. It does not translate or reliably distinguish every language
written in Latin letters. This keeps the first version dependency-free; a future language model
would be needed for reliable translation and simpler paraphrasing of technical descriptions.

## Primary references

- [Telegram Bot API: getUpdates, inline buttons and callback queries](https://core.telegram.org/bots/api).
- [Telegram bot creation tutorial](https://core.telegram.org/bots/tutorial).
- [GitHub REST search and unauthenticated limits](https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28).
- [GitHub public repository READMEs and raw media type](https://docs.github.com/en/rest/repos/contents?apiVersion=2022-11-28#get-a-repository-readme).
- [Hacker News RSS provider documentation](https://hnrss.github.io/).
- [Official Hacker News API](https://github.com/HackerNews/API).
- [Reddit API documentation](https://www.reddit.com/dev/api/).
- [X API pricing](https://docs.x.com/x-api/getting-started/pricing).
- [Python SQLite transactions](https://docs.python.org/3/library/sqlite3.html).
- [systemd calendar expressions](https://www.freedesktop.org/software/systemd/man/latest/systemd.time.html).
- [systemd timer persistence](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html).
- [systemctl environment import](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html).
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).
- [Official checkout action](https://github.com/actions/checkout) and
  [setup-python action](https://github.com/actions/setup-python): MIT-licensed CI actions,
  v7 commit pins verified against official tag refs on 2026-12-10. No runtime package added.
