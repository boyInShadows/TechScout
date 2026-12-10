"""Small, explainable topic/keyword preference learning; no paid AI model."""

from datetime import datetime

from .model import Article, english_text, is_tech_item


STARTER_TOPICS = {"websites", "ai", "automation", "mobile"}


def affinity(item: Article, profile: dict[str, float]) -> float:
    prior = sum(1.0 if topic in STARTER_TOPICS else 0.0 for topic in item.topics)
    prior /= max(1, len(item.topics))
    topic_feedback = [profile[f"topic:{topic}"] for topic in item.topics
                      if f"topic:{topic}" in profile]
    word_feedback = [profile[f"word:{word}"] for word in item.keywords
                     if f"word:{word}" in profile]
    return prior + sum(topic_feedback) / max(1, len(topic_feedback)) + (
        sum(word_feedback) / max(1, len(word_feedback)))


def similarity(first: Article, second: Article) -> float:
    left, right = set(first.features), set(second.features)
    return len(left & right) / max(1, len(left | right))


def freshness(item: Article, now: datetime) -> float:
    if item.published is None:
        return 0.15
    days = max(0, (now - item.published).total_seconds() / 86400)
    return 1 / (1 + days / 14)


def select_digest(items, profile, seen, now):
    remaining = {item.id: item for item in items if item.id not in seen and item.topics
                 and english_text(item.summary) and english_text(item.title) and is_tech_item(item)}
    if len(remaining) < 5:
        raise ValueError("Need at least five unseen tech items; refusing repeats or filler")
    picks = []
    paid_count = 0
    for kind in ("Matched",) * 3 + ("Discovery",) * 2:
        def score(item):
            preference = affinity(item, profile)
            novelty = max((similarity(item, chosen) for chosen, _ in picks), default=0)
            value = freshness(item, now) + 0.25 * item.quality - novelty
            feedback = preference - affinity(item, {})
            value += (2 * preference if kind == "Matched"
                      else -0.5 * max(0, preference) + min(0, feedback))
            return value, item.id

        eligible = [item for item in remaining.values()
                    if not (paid_count and item.pricing == "Paid (source-reported)")]
        if not eligible:
            raise ValueError("Not enough eligible items for a mostly free digest")
        if kind == "Discovery":
            covered = {topic for chosen, _ in picks for topic in chosen.topics}
            exploratory = [item for item in eligible if affinity(item, profile) >= affinity(item, {})]
            separate = [item for item in exploratory if not set(item.topics) & covered]
            novel = [item for item in exploratory if set(item.topics) - covered]
            eligible = separate or novel or eligible
        item = max(eligible, key=score)
        picks.append((item, kind))
        paid_count += item.pricing == "Paid (source-reported)"
        del remaining[item.id]
    return picks
