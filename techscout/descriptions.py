"""Compact functional explanations extracted from public project documentation."""

import json
import re
from dataclasses import replace
from urllib.parse import urlsplit

from .model import english_text
from .network import RemoteError, request
from .ranking import select_digest
from .sources import plain_text


def excerpt(text, limit=650, sentences=3):
    text = plain_text(text)

    def url_label(match):
        value = match[0]
        try:
            host = urlsplit(value).hostname
        except ValueError:
            return ""
        return value if host in {"localhost", "127.0.0.1", "::1"} else (host or "")

    text = re.sub(r"https?://[^\s)]+", url_label, text)
    text = re.sub(r"\(\s*(?:(?:like|see|e\.g\.)\s*)?\)", "", text)
    text = " ".join(text.split())
    factual = []
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text):
        marketing = re.search(r"\b(?:grows with you|the only (?:agent|tool|platform)|"
                              r"world.s (?:best|first|most))\b", sentence, re.I)
        if marketing:
            parts = re.split(r"\s+[—–-]\s+", sentence, maxsplit=1)
            if len(parts) != 2:
                continue
            sentence = parts[1]
            if sentence.startswith("it "):
                sentence = "It " + sentence[3:]
        if re.search(r"\b(?:at it|like this|as follows|below)\s*[:.]?$", sentence, re.I):
            continue
        factual.append(sentence.rstrip(": "))
    text = " ".join(factual[:sentences])
    if len(text) > limit:
        text = text[:limit - 1].rsplit(" ", 1)[0].rstrip(".!? ") + "…"
    return text


def clean_markdown(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", text)
    text = re.sub(r"[`*_]", "", text)
    return plain_text(text)


def is_setup_note(text):
    return bool(re.search(r"\b(?:bring|enter|paste|supply|configure|set)\b.{0,60}"
                          r"\b(?:keys?|credentials|tokens?)\b", text, re.I))


def extract_readme(markdown):
    entries, paragraph = [], []
    section, fence, project_name = "", None, ""

    def flush():
        text = clean_markdown(" ".join(paragraph))
        paragraph.clear()
        if len(text.split()) >= 8 and english_text(text):
            entries.append((section, text))

    for line in markdown[:50000].splitlines():
        line = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if marker:
            flush()
            fence = None if fence == marker[1][0] else marker[1][0]
            continue
        if fence:
            continue
        heading = re.match(r"^#{1,6}\s+(.+)", line)
        if heading:
            flush()
            section = heading[1].lower()
            if line.startswith("# ") and not project_name:
                project_name = clean_markdown(heading[1]).lower()
        elif not line:
            flush()
        elif line.startswith(("|", "[!", "![")) or re.match(r"^\[[^]]+\]:", line):
            continue
        elif re.match(r"^(?:[-*+]\s+|\d+\.\s+)", line):
            flush()
            paragraph.append(re.sub(r"^(?:[-*+]\s+|\d+\.\s+)", "", line))
        else:
            paragraph.append(line)
    flush()
    excluded = r"install|quick.?start|getting started|requirement|prerequis|configur|contribut|" \
               r"licen[cs]e|sponsor|changelog|roadmap|development|table of contents|acknowledg|credits|reference|testing"
    entries = [(heading, text) for heading, text in entries if not re.search(excluded, heading)
               and not re.match(r"^(?:\$ |curl |npm |pip |git clone|please star|"
                                r"(?:the )?(?:usage |user )?(?:guide|documentation)\b|"
                                r"(?:see|read|refer to)\b)", text, re.I)]

    def is_use_case(entry):
        heading, text = entry
        return not is_setup_note(text) and bool(
            re.search(r"use cases?|examples?|usage|when to use|\blabs?\b|recipes|applications", heading)
            or re.match(r"(?:use (?:it|this)|you can|for example|ideal for)\b", text, re.I))

    cases = [text for heading, text in entries if is_use_case((heading, text))]
    definitions = [(heading, text) for heading, text in entries if not is_use_case((heading, text))]
    if not definitions:
        return "", excerpt(cases[0], 320, 2) if cases else ""

    def score(entry):
        heading, text = entry
        return (4 * bool(re.search(r"overview|about|introduction|what", heading))
                + 3 * bool(not heading or clean_markdown(heading).lower() == project_name)
                + 2 * bool(project_name and text.lower().startswith(project_name))
                + 2 * bool(re.search(r"\b(is|lets|helps|allows|enables|provides|designed|runs|"
                                     r"emulates|supports|turns|connects|builds|creates|generates|"
                                     r"converts|detects|automates|tracks|manages|compares)\b", text)))

    primary = max(definitions, key=score)[1]
    features = [text for heading, text in definitions
                if "feature" in heading and text.lower() not in primary.lower()]
    # shortcut: these are source excerpts, not semantic paraphrases; add a model for rewriting jargon.
    details = excerpt(" ".join(text if text.endswith((".", "!", "?")) else text + "."
                               for text in [primary] + features[:1]))
    use_case = excerpt(cases[0], 320, 2) if cases else ""
    return details, use_case


def enrich_picks(picks, warn=print):
    result = []
    for item, kind in picks:
        details, use_case = item.details, item.use_case
        parts = urlsplit(item.url)
        repo = re.match(r"^/([a-z0-9_.-]+)/([a-z0-9_.-]+)(?:/|$)", parts.path)
        if not details and parts.hostname == "github.com" and repo:
            try:
                body = request(f"https://api.github.com/repos/{repo[1]}/{repo[2]}/readme",
                               headers={"Accept": "application/vnd.github.raw+json"}, timeout=15)
                details, use_case = extract_readme(body.decode("utf-8", errors="replace"))
                lead = excerpt(item.summary, 300, 1)
                if (details and item.source == "GitHub" and lead
                        and lead.casefold().rstrip(".") not in details.casefold()):
                    details = excerpt(lead.rstrip(".") + ". " + details)
            except RemoteError as error:
                warn(f"Project README unavailable: {error}")
        if not details and item.discussion_id:
            try:
                body = request(f"https://hacker-news.firebaseio.com/v0/item/{item.discussion_id}.json",
                               timeout=15)
                story = json.loads(body)
                if (not isinstance(story, dict) or story.get("id") != item.discussion_id
                        or story.get("type") != "story" or story.get("deleted") or story.get("dead")):
                    raise ValueError
                text = story.get("text") or ""
                if not isinstance(text, str):
                    raise ValueError
                details, use_case = extract_readme(re.sub(r"</p\s*>", "\n\n", text, flags=re.I))
            except RemoteError as error:
                warn(f"Creator's post unavailable: {error}")
            except (ValueError, UnicodeError):
                warn("Creator's post had an invalid response; using the original excerpt")
        result.append((replace(item, details=details, use_case=use_case), kind))
    return result


def prepare_digest(items, profile, seen, now, warn=print):
    pool = {item.id: item for item in items}
    excluded = set(seen)
    for _ in range(3):
        picks = enrich_picks(select_digest(pool.values(), profile, excluded, now), warn)
        sparse = set()
        for item, _ in picks:
            pool[item.id] = item
            if (not excerpt(item.details or item.summary)
                    or (not item.details and not item.use_case
                        and plain_text(item.summary).casefold().rstrip(".")
                        == plain_text(item.title).casefold().rstrip("."))):
                sparse.add(item.id)
        if not sparse:
            return picks
        excluded.update(sparse)
    raise ValueError("Not enough well-described discoveries; refusing title-only filler")
