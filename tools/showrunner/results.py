"""How each episode did on each platform, at which age, and which films can fairly be compared."""
from datetime import timedelta

import links
import posts as post_data
from posts import PLATFORMS
from store import when

CHECKPOINTS = {'24 h': (24, 14, 36, 3), '72 h': (72, 54, 96, 6), '7 days': (168, 132, 216, 12)}
"""Name: target age in hours, earliest and latest age that may stand in for it, and how close counts as exact."""
WEEK = 168
SAME_DAY_GAP = timedelta(hours=10)
SAME_DAY_SPAN = timedelta(hours=20)
WHOLE_DAYS = {'youtube': ('counted_views', 'stayed', 'viewed', 'followers', 'shares', 'likes', 'share_rate', 'follow_rate')}
"""YouTube's percentages lag behind its live view count, so they get their own age."""

SHOWN_AT_ALL = 50
"""TikTok shows some posts to almost nobody. Below this many views they say nothing about the film."""

MEASURES = {
    'stay': dict(name='people who stay instead of swiping', on={'youtube': ('stayed', 'stayed to watch', '%', 100)}),
    'finish': dict(name='how much of the film people watch',
                   on={'youtube': ('viewed', 'average percentage viewed', '%', 100),
                       'tiktok': ('completion', 'watched the full video', '%', 100)}),
    'reach': dict(name='views and plays', on={'youtube': ('views', 'views', '', 0), 'tiktok': ('views', 'views', '', SHOWN_AT_ALL),
                                              'instagram': ('views', 'plays', '', 0)}),
    'share': dict(name='shares', on={'youtube': ('share_rate', 'shares per 1,000 views', '', 300),
                                     'tiktok': ('share_rate', 'shares per 1,000 views', '', 200),
                                     'instagram': ('share_rate', 'shares per 1,000 plays', '', 300)}),
    'save': dict(name='saves', on={'tiktok': ('save_rate', 'saves per 1,000 views', '', 200),
                                   'instagram': ('save_rate', 'saves per 1,000 plays', '', 300)}),
    'follow': dict(name='new followers', on={'youtube': ('follow_rate', 'subscribers gained per 1,000 views', '', 300),
                                             'tiktok': ('follow_rate', 'followers gained per 1,000 views', '', 200),
                                             'instagram': ('follow_rate', 'follows per 1,000 plays', '', 300)}),
    'watch': dict(name='seconds watched', on={'tiktok': ('watch', 'average watch time', ' s', 100)}),
}
"""Measure: for each platform the figure, its name, its unit and the views it takes before a rate means anything."""
RATES_FROM = 12
VIEWS_FROM = 18


def _hours(later, earlier):
    return round((later - earlier).total_seconds() / 3600, 1)


def _checkpoint(seen, key, name):
    target, low, high, close = CHECKPOINTS[name]
    usable = [s for s in seen if low <= s[key] <= high]
    if not usable:
        return None
    best = min(usable, key=lambda s: abs(s[key] - target))
    return dict(best, approximate=abs(best[key] - target) > close)


def assemble(place, posts, matches):
    """Results per episode and platform. A gap stays a gap and says why."""
    table = {}
    for part, slots in matches.items():
        row = {}
        siblings = [posts[site, slot['id']] for site, slot in slots.items() if (site, slot['id']) in posts]
        for site, slot in slots.items():
            post = posts.get((site, slot['id']))
            if post is None:
                continue
            published, exact = links.posted_time(post, siblings)
            seen = [dict(s, age=_hours(when(s['observed']), published), rates_age=_hours(when(s['through']), published))
                    for s in post['seen']]
            row[site] = dict(id=slot['id'], url=post['url'], caption=post['caption'], state=slot['state'], why=slot['why'],
                             other_edit=slot.get('other_edit', False), published=published.isoformat(), exact_time=exact,
                             shown_seconds=post.get('shown_seconds'), seen=seen,
                             at={name: _checkpoint(seen, 'age', name) for name in CHECKPOINTS})
        table[part] = row
    return table


def value(row, site, figure, enough):
    """One figure for learning: the reading closest to a week old. None while it is too early, too small or unsure."""
    post = row.get(site)
    if not post or post['state'] == 'uncertain':
        return None
    if post['other_edit'] and figure in ('stayed', 'viewed', 'completion', 'watch'):
        return None
    lagging = figure in WHOLE_DAYS.get(site, ()) or figure.endswith('_rate')
    key, start = ('rates_age', RATES_FROM) if lagging or figure in ('completion', 'watch') else ('age', VIEWS_FROM)
    usable = [s for s in post['seen'] if figure in s and s[key] >= start and s.get('counted_views', 0) >= enough]
    if not usable:
        return None
    best = min(usable, key=lambda s: abs(s[key] - WEEK))
    return dict(value=best[figure], age=best[key], published=when(post['published']), views=best.get('counted_views'))


def together(entries):
    """Number the posting days. Films posted without a long gap between them belong to one day."""
    days, start, last, number = {}, None, None, 0
    for part, entry in sorted(entries.items(), key=lambda kv: (kv[1]['published'], kv[0])):
        at = entry['published']
        if last is None or at - last > SAME_DAY_GAP or at - start > SAME_DAY_SPAN:
            number, start = number + 1, at
        days[part], last = number, at
    return days


def fair(a, b):
    """Whether two readings were taken at a similar age."""
    return abs(a['age'] - b['age']) <= max(6, 0.25 * min(a['age'], b['age']))


def load(place, as_of=None):
    """Posts, matches and results in one go."""
    found = post_data.captures(place, as_of)
    posts = post_data.collect(place, only=found)
    matches = links.match(place, posts)
    return dict(captures=found, posts=posts, matches=matches, table=assemble(place, posts, matches))


def gaps(row):
    """Plain words for what is missing about one episode."""
    notes = []
    for site in PLATFORMS:
        post = row.get(site)
        if not post:
            notes.append(f'no {post_data.LABELS[site]} post found')
        elif post['state'] == 'uncertain':
            notes.append(f'{post_data.LABELS[site]} post is only a guess')
        elif post['other_edit']:
            notes.append(f'{post_data.LABELS[site]} shows a different edit')
        elif site == 'tiktok' and post['seen'][-1]['age'] >= VIEWS_FROM and post['seen'][-1]['views'] < SHOWN_AT_ALL:
            notes.append('TikTok hardly showed it')
    return notes
