"""Stable display tags, independent of preference weights and source keywords."""

TOPICS = {
    "websites": "#Websites", "ai": "#AI", "automation": "#Automation",
    "mobile": "#Mobile", "hardware": "#Hardware", "security": "#Security",
    "developer-tools": "#DeveloperTools", "data": "#Data",
}


def topic_tags(topics):
    if any(not isinstance(topic, str) for topic in topics):
        raise ValueError("Topic keys must be strings")
    return tuple(tag for key, tag in TOPICS.items() if key in topics)


def topic_filter(value):
    if value is None:
        return None
    name = value.casefold().lstrip("#")
    for key, tag in TOPICS.items():
        if name in (key, tag[1:].casefold()):
            return key
    raise ValueError("Choose a known topic: " + ", ".join(TOPICS.values()))
