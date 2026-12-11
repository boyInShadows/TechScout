"""Owner-reviewed weekly public shortlist; no posting, scheduling or preference access."""

import json
import re
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from .descriptions import excerpt
from .history import open_history, is_channel
from .model import Article, tehran_day
from .sources import plain_text


def weekly_text(database, selected=(), *, now=None):
    selected=list(dict.fromkeys(selected))
    if len(selected)>5 or any(not isinstance(value,str) or not re.fullmatch(r'[0-9a-f]{20}',value)
                              for value in selected):
        raise ValueError('Choose up to five candidate IDs from /weekly.')
    end=date.fromisoformat(tehran_day(now))
    start=end-timedelta(days=6)
    candidates={}
    if Path(database).exists():
        with closing(open_history(database)) as db:
            if not is_channel(db): raise ValueError('Use public channel history for weekly review.')
            rows=db.execute("SELECT a.id,a.payload,d.message_id FROM deliveries d JOIN articles a "
                            "ON a.id=d.article_id WHERE d.day BETWEEN ? AND ? "
                            "AND d.state='sent' AND d.message_id>0 "
                            "ORDER BY d.day DESC,d.slot DESC LIMIT 500",(start.isoformat(),end.isoformat())).fetchall()
            if rows:
                bound=db.execute("SELECT value FROM metadata WHERE key='channel_id'").fetchone()
                try:
                    channel_id=int(bound[0]) if bound else 0
                    internal=-channel_id-1_000_000_000_000
                    if not -(2**63)<=channel_id<0 or internal<=0: raise ValueError
                except (ValueError,TypeError):
                    raise ValueError('Channel binding unavailable.') from None
                for item_id,payload,message_id in rows:
                    try:
                        item=Article.from_dict(json.loads(payload))
                    except (ValueError,KeyError,TypeError,AttributeError):
                        raise ValueError('Invalid public history; inspect local state before review.') from None
                    if item.id!=item_id or type(message_id) is not int:
                        raise ValueError('Invalid confirmed public record.')
                    if item.source in {'GitHub','Show HN'}:
                        candidates[item_id]=(item,f'https://t.me/c/{internal}/{message_id}')
    if selected and any(value not in candidates for value in selected):
        raise ValueError('Selection is unavailable in the last seven Tehran dates; preview again.')
    chosen=selected or list(candidates)[:5]
    lines=[f'Weekly best-of — review draft\n{start.isoformat()} to {end.isoformat()}',
           'Owner selection' if selected else 'Proposed shortlist: newest public posts first; not popularity-ranked.']
    if not chosen: lines.append('No confirmed public posts in this seven-day window.')
    for item_id in chosen:
        item,url=candidates[item_id]
        lines.append(f'{plain_text(item.title)[:140]}\n'
                     f'{excerpt(item.details or item.summary,120,1)}\n{url}\nID: {item_id}')
    lines.append('Preview only — not posted or scheduled. Private ratings are not used. '
                 'Choose up to five IDs with /weekly ID ID to refine the draft.')
    return '\n\n'.join(lines)


def preview_weekly(database, selected=()):
    print(weekly_text(database,selected))
    return 0
