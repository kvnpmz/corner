"""Read every saved analytics capture into one list of posts with their dated numbers."""
import re
import sys
from datetime import date, datetime, time, timedelta

from store import HERE, TZ, read_json, when

sys.path.append(str(HERE.parent / 'analytics'))
import report
from common import load

PLATFORMS = ('youtube', 'tiktok', 'instagram')
LABELS = {'youtube': 'YouTube', 'tiktok': 'TikTok', 'instagram': 'Instagram'}
RAW = {'youtube': 'posts_90d.csv', 'tiktok': 'video_metrics_90d.csv', 'instagram': 'reels_90d.csv'}
BASELINE = '2026-12-27'
BASELINE_SEEN = {'youtube': '13:21', 'instagram': '16:50', 'tiktok': '17:14'}
"""The first export has no time in its files. These come from its README."""


def number(value):
    """A number from a table cell. Blank stays unknown, and a displayed threshold such as <0.1 counts as 0."""
    text = str(value if value is not None else '').replace(',', '').strip()
    if text.startswith('<'):
        return 0.0
    try:
        return float(text)
    except ValueError:
        return None


def post_id(url):
    return re.sub(r'[?#].*$', '', url).rstrip('/').rsplit('/', 1)[-1]


def captures(place, as_of=None):
    """Every verified capture of one platform, oldest first."""
    found = []
    for site in PLATFORMS:
        folder = place.analytics / site
        if (folder / RAW[site]).exists():
            found.append(dict(platform=site, folder=folder, name=f'{BASELINE} export',
                              observed=when(f'{BASELINE}T{BASELINE_SEEN[site]}')))
    seen = set()
    for path in sorted((place.analytics / 'snapshots').glob('*/*/status.json')):
        state = read_json(path, {})
        for site in PLATFORMS:
            folder = (path.parent / site).resolve()
            info = state.get(site, {})
            if info.get('status') != 'ok' or folder in seen or not (folder / RAW[site]).exists():
                continue
            seen.add(folder)
            stamp = info.get('profile_observed') or info.get('verified')
            observed = when(stamp) if stamp else datetime.combine(date.fromisoformat(path.parents[1].name), time(12), TZ)
            found.append(dict(platform=site, folder=folder, observed=observed,
                              name=f'{path.parents[1].name}/{path.parent.name}'))
    for capture in found:
        capture['through'] = report.account(capture['folder'])[2]
    if as_of:
        found = [c for c in found if c['observed'] <= as_of]
    return sorted(found, key=lambda c: (c['observed'], c['platform']))


def rate(part, whole):
    return round(part * 1000 / whole, 2) if part is not None and whole else None


def numbers(site, row):
    """One post's figures under the same names on every platform. Rates are per 1,000 views."""
    views = number(row['views'])
    if site == 'youtube':
        counted = number(row['period_views'])
        result = dict(views=views, counted_views=counted, stayed=number(row['stayed']), viewed=number(row['viewed']),
                      followers=number(row['follows']), shares=number(row['shares']), likes=number(row['likes']))
    elif site == 'tiktok':
        counted = number(row['studio_views'])
        result = dict(views=views, counted_views=counted, completion=number(row['completion']),
                      watch=number(row['watch']), followers=number(row['follows']), shares=number(row['shares']),
                      saves=number(row['saves']), likes=number(row['likes']))
    else:
        counted = views
        result = dict(views=views, counted_views=views, followers=number(row['follows']),
                      shares=number(row['shares']), saves=number(row['saves']), likes=number(row['likes']))
    result.update(share_rate=rate(result['shares'], counted), save_rate=rate(result.get('saves'), counted),
                  follow_rate=rate(result['followers'], counted))
    return {k: v for k, v in result.items() if v is not None}


def through_moment(site, capture):
    """The moment up to which the percentages are current. YouTube and TikTok report whole days."""
    if site == 'instagram':
        return capture['observed']
    end = datetime.combine(date.fromisoformat(capture['through']) + timedelta(days=1), time(2), TZ)
    return min(end, capture['observed']) if site == 'youtube' else capture['observed']


def collect(place, as_of=None, only=None):
    """All posts by (platform, id), each with one entry per capture that saw it."""
    result = {}
    for capture in only if only is not None else captures(place, as_of):
        site, folder = capture['platform'], capture['folder']
        raw = {r['url']: r for r in load(folder / RAW[site])}
        for url, row in report.posts(folder).items():
            key = (site, post_id(url))
            source = raw[url]
            exact = source.get('published_chicago')
            post = result.setdefault(key, dict(platform=site, id=key[1], url=url, seen=[]))
            post.update(caption=row['title'], full_caption=source.get('title') or source.get('caption') or '',
                        published=exact or row['date'], exact_time=bool(exact))
            if row.get('duration'):
                post['shown_seconds'] = int(row['duration'])
            post['seen'].append(dict(capture=capture['name'], observed=capture['observed'].isoformat(),
                                     through=through_moment(site, capture).isoformat(), **numbers(site, row)))
    return result


def published_at(post):
    """The posting time, or noon of the posting day where only the day is known."""
    if post['exact_time']:
        return when(post['published'])
    return datetime.combine(date.fromisoformat(post['published']), time(12), TZ)
