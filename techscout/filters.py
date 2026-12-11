"""Validated explicit filters for private, newly planned recommendations only."""

import json
import re

from .topics import TOPICS


VALUES = {'topics': tuple(TOPICS), 'sources': ('github', 'show-hn'),
          'platforms': ('windows', 'linux', 'macos', 'android', 'ios', 'web')}
PLATFORMS = {'windows': r'\bwindows\b', 'linux': r'\blinux\b',
             'macos': r'\b(?:macos|mac os|os x)\b', 'android': r'\bandroid\b',
             'ios': r'\b(?:ios|ipados|iphone|ipad)\b',
             'web': r'\b(?:browser|web[ -](?:app|application)s?)\b'}


def load_filters(store):
    store.require_private()
    raw = store.get_meta('private_filters_v1')
    if raw is None:
        return {key: [] for key in VALUES}
    try:
        if len(raw) > 2000:
            raise ValueError
        data = json.loads(raw)
        if type(data['version']) is not int or data['version'] != 1 or set(data) != {'version', *VALUES}:
            raise ValueError
        for key, allowed in VALUES.items():
            values = data[key]
            if (not isinstance(values, list) or len(values) > len(allowed)
                    or any(not isinstance(value, str) or value not in allowed for value in values)
                    or len(values) != len(set(values))):
                raise ValueError
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ValueError('Saved filters are invalid; use /filter reset to clear filters only.') from None
    return {key: data[key] for key in VALUES}


def filter_items(items, settings):
    result = []
    for item in items:
        if settings['topics'] and not set(settings['topics']).intersection(item.topics):
            continue
        source = {'GitHub': 'github', 'Show HN': 'show-hn'}.get(item.source)
        if settings['sources'] and source not in settings['sources']:
            continue
        if settings['platforms']:
            text = ' '.join((item.title, item.summary, item.details, item.use_case)).casefold()
            if not any(re.search(PLATFORMS[name], text) for name in settings['platforms']):
                continue
        result.append(item)
    return result


def private_items(store):
    settings = load_filters(store)
    items = filter_items(store.articles(), settings)
    seen = store.seen()
    if any(settings.values()) and sum(item.id not in seen for item in items) < 5:
        raise ValueError('Filters leave fewer than five unseen items. Broaden /filter settings or use /filter reset.')
    return items


def filter_reply(text, store):
    store.require_private()
    parts = text.split()
    command = parts[0].split('@')[0]
    if command == '/filter' and parts[1:] == ['help']:
        return 'Available:\n' + '\n'.join(f'{key}: {", ".join(values)}' for key, values in VALUES.items()) + \
               '\nUse /filter topics ai,automation; /filter sources github; /filter platforms windows,web. '
    if command == '/filters':
        if len(parts) != 1:
            raise ValueError('Use /filters without arguments.')
        settings = load_filters(store)
    else:
        reset = parts[1:] == ['reset']
        if not reset and (len(parts) < 3 or parts[1] not in VALUES):
            raise ValueError('Use /filter topics|sources|platforms VALUES, or /filter reset.')
        if len(text) > 300:
            raise ValueError('Filter command is too long.')
        values = []
        if not reset:
            values = sorted(set(' '.join(parts[2:]).casefold().replace(',', ' ').split()))
            if not values:
                raise ValueError('Supply values or all.')
            if values == ['all']:
                values = []
            if any(value not in VALUES[parts[1]] for value in values):
                raise ValueError('Unknown value. Use /filters for available values.')
        with store.db:
            store.db.execute('BEGIN IMMEDIATE')
            settings = {key: [] for key in VALUES} if reset else load_filters(store)
            if not reset:
                settings[parts[1]] = values
            store.db.execute("INSERT INTO metadata VALUES ('private_filters_v1',?) "
                             'ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                             (json.dumps({'version': 1, **settings}),))
        if reset:
            return 'Filters reset — all topics, sources and platforms allowed. Votes and bookmarks kept.'
        return f'Saved private {parts[1]}: {", ".join(values) or "all"}. Applies to new batches. Use /filters to review.'
    lines = ['Your private filters:']
    for key in VALUES:
        lines.append(f'{key}: {", ".join(settings[key]) or "all (unrestricted)"}')
    lines.append('Use /filter help for choices or /filter reset to clear filters only. '
                 'Already planned cards stay unchanged. Platform mentions are not verified compatibility.')
    return '\n\n'.join(lines)
