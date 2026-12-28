"""How current the analytics are, what they cover, and how to get newer ones."""
import os
import shutil
import subprocess
import time

import learn
import posts as post_data
import records
from posts import LABELS, PLATFORMS
from results import VIEWS_FROM
from store import Problem, read_json

REQUEST = ('Please run reel-analytics in a terminal on your desktop. It works through your signed-in Firefox and uses the keyboard, '
           'mouse and clipboard, so leave the computer alone until it prints the review.')
NEEDS = ('firefox', 'wtype', 'wlrctl', 'wl-copy')
"""What the collector drives. A container or a server has none of it."""


def listed(names):
    names = list(names)
    return ' and '.join(names) if len(names) < 3 else ', '.join(names[:-1]) + ' and ' + names[-1]


def state(place, captures):
    """The latest verified reading of every platform, and whether it is new enough for a batch."""
    now, limit = place.now(), learn.settings()['data']['fresh_hours']
    rows = {}
    for c in captures:
        hours = (now - c['observed']).total_seconds() / 3600
        rows[c['platform']] = dict(observed=c['observed'].isoformat(), hours=round(hours, 1), day=c['observed'].date().isoformat(),
                                   fresh=hours <= limit or c['observed'].date() == now.date())
    rows = {s: rows[s] for s in PLATFORMS if s in rows}
    missing = [s for s in PLATFORMS if s not in rows]
    stale = [s for s in rows if not rows[s]['fresh']]
    return dict(platforms=rows, missing=missing, stale=stale, fresh=not missing and not stale, text=sentence(rows, missing, now))


def sentence(rows, missing, now):
    """The dates in plain words, newest first."""
    by_day = {}
    for site, row in rows.items():
        by_day.setdefault(row['day'], []).append(LABELS[site])
    parts = []
    for day in sorted(by_day, reverse=True):
        gap = (now.date() - type(now).fromisoformat(day).date()).days
        ago = 'today' if gap <= 0 else 'yesterday' if gap == 1 else f'{gap} days ago, on {day}'
        parts.append(f"{listed(by_day[day])} {'was' if len(by_day[day]) == 1 else 'were'} read {ago}.")
    if missing:
        parts.append(f'There are no numbers from {listed(LABELS[s] for s in missing)}.')
    return ' '.join(parts)


def last_attempt(place):
    """What the newest collection could not get, with its own words."""
    found = sorted((place.analytics / 'snapshots').glob('*/*/status.json'))
    if not found:
        return {}
    seen = read_json(found[-1], {})
    return {s: seen[s].get('reason') or seen[s]['status'] for s in PLATFORMS if seen.get(s) and seen[s].get('status') != 'ok'}


def coverage(place, table, saved):
    """Plain sentences about what the numbers do not cover yet."""
    first = learn.settings()['compare_from_part']
    released = [n for n, r in saved.items() if n >= first and (r.get('film') or {}).get('state') == 'released']
    unposted = [n for n in released if not table.get(n)]
    young = [n for n in released if table.get(n) and max(p['seen'][-1]['age'] for p in table[n].values()) < VIEWS_FROM]
    lines = []
    if unposted:
        lines.append(f"Released but not seen on any platform yet: {parts(unposted)}.")
    if young:
        lines.append(f'Too new to compare, less than {VIEWS_FROM} hours old when they were read: {parts(young)}.')
    for site in PLATFORMS:
        gone = [n for n in released if table.get(n) and n not in young and site not in table[n]]
        if gone:
            lines.append(f'No {LABELS[site]} post found: {parts(gone)}.')
    unsure = [(n, site) for n in released for site, p in table.get(n, {}).items() if p['state'] == 'uncertain']
    if unsure:
        lines.append('Only guessed, so not used until somebody checks them with showrunner posts: '
                     + ', '.join(f'Part {n} on {LABELS[s]}' for n, s in unsure) + '.')
    return lines


def moved(found):
    """Say it when a post that belonged to an episode is no longer the one that counts."""
    return [f"Part {m['part']} on {LABELS[m['platform']]} belonged to post {m['before']} so far, and now " + (f"to {m['now']}" if m['now'] else 'to none')
            + f". If that is wrong: showrunner confirm {m['part']} {m['platform']} {m['before']}" for m in found.get('moved', [])]


def parts(numbers):
    return ('Part ' if len(numbers) == 1 else 'Parts ') + listed(str(n) for n in numbers)


def can_collect():
    """Whether this computer is the desktop with the signed-in browser."""
    return bool(os.environ.get('WAYLAND_DISPLAY')) and all(shutil.which(tool) for tool in NEEDS)


def collect(place):
    """Run the owner's collector. Only on the desktop, and only when somebody asked for it."""
    if not can_collect():
        raise Problem('This computer has no signed-in Firefox. Only the owner can collect new numbers, on the desktop. '
                      f'Tell them: "{REQUEST}"')
    return subprocess.run([place.root / 'tools' / 'analytics' / 'reel-analytics']).returncode


def wait(place, minutes, every=20):
    """Wait until all platforms are fresh or the time is up. Returns the last state."""
    end = time.monotonic() + minutes * 60
    while True:
        now = state(place, post_data.captures(place))
        left = end - time.monotonic()
        if now['fresh'] or left <= 0:
            return now
        time.sleep(min(every, max(0.05, left)))


def undescribed(place, saved):
    """Films whose creative description is missing or belongs to an older version of the movie."""
    version, _ = records.vocabulary()
    return [n for n, r in saved.items() if r.get('film') and records.state(r, version) != 'current']
