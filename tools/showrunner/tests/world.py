"""A small made-up workspace for tests: films, posts and numbers, with stand-ins for goose and Corner."""
import csv
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1]
REPO = TOOL.parents[1]
sys.path.insert(0, str(TOOL))

import posts as post_data
import records
from store import TZ, Place

SETTINGS = '''compare_from_part = 1
[mix]
proven = 70
variation = 20
experiment = 10
[batch]
films_at_once = 2
tries = 2
film_hours = 1
pause_minutes = 0.002
patience_hours = 1
quick_seconds = 0
busy_seconds = 0.2
[data]
fresh_hours = 12
wait_minutes = 1
[describe]
provider = "claude-acp"
model = "sonnet"
minutes = 1
at_once = 2
'''

GOOSE = r'''#!/usr/bin/env python3
"""Stands in for every AI chat. It follows the page it is given, the way a real agent should."""
import json, os, re, subprocess, sys, time
from pathlib import Path
root, text = Path(os.environ['FAKE_ROOT']), sys.argv[-1]
rules = json.loads((root / 'fake.json').read_text())
part = int(re.search(r'Part (\d+)', text)[1])
kind = text.split()[0].lower()
began = time.time()
time.sleep(rules.get('slow', {}).get(kind) or rules.get('seconds', 0.05))
slot = root / f'corner/episodes/part{part}'
def used():
    log = root / 'calls.jsonl'
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
def note(ok):
    with (root / 'calls.jsonl').open('a') as f:
        f.write(json.dumps(dict(kind=kind, part=part, text=text, args=sys.argv[1:-1], clean=os.environ.get('CLAUDE_CODE_DISABLE_AUTO_MEMORY'),
                                began=began, ended=time.time(), ok=ok)) + '\n')
fails = rules.get('fail', {}).get(f'{kind} {part}', 0)
if sum(c['kind'] == kind and c['part'] == part for c in used()) < fails:
    if kind == 'make':
        (slot / 'EPISODE.md').write_text('half finished')
    note(False)
    print('usage limit reached')
    sys.exit(0)
page = re.search(r'Its direction is in (\S+)\.$', text)
page = Path(page[1]).read_text() if page else ''
keep = re.search(r'## Keep this through every rewrite\n\n(.+?)\n', page)
wish = re.search(r'## What the owner asked for\n\n(.+?)\n', page)
if kind == 'write':
    extra = ''.join(f'\n{x[1]}' for x in (wish, keep) if x)
    (root / f'corner/scripts/part{part}.md').write_text(f'# Film {part}\n{extra}\n\nGus: Why are you late?\nMarv: I was gooning.\n')
elif kind == 'plan':
    script = Path(re.search(r'using (\S+),', text)[1]).read_text()
    slot.mkdir(parents=True, exist_ok=True)
    (slot / 'PROMPT.md').write_text(script + ('\nFixed: ' + keep[1] if keep else ''))
elif kind in ('make', 'continue'):
    late = rules.get('late', [])
    lines = [('G', 'Why are you late?', 30, 80), ('M', 'I was gooning.', 400 if part in late else 90, 440 if part in late else 120), ('M', 'I came, I saw, I goon by law.', 1500, 1560)]
    (slot / 'performance.json').write_text(json.dumps([dict(speaker=s, text=t, start=a, end=b) for s, t, a, b in lines]))
    (slot / 'shots.json').write_text(json.dumps(dict(frames=1650, shots=[dict(start=0, end=800, set='office'), dict(start=800, end=1650, set='street')])))
    (slot / 'EPISODE.md').write_text(f'# The Corner • Part {part} • Film {part}\n')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x{40 + 8 * len(used()):02x}0000:s=36x64:r=30:d=55', str(slot / 'candidate.mp4')], check=True)
    import hashlib
    (slot / 'candidate.sha256').write_text(hashlib.sha256((slot / 'candidate.mp4').read_bytes()).hexdigest() + '  candidate.mp4\n')
elif kind == 'describe':
    home = Path(re.search(r'is in (\S+film\.md)', text)[1]).parent
    told = dict(rules['told'], premise=f'Film {part} is about being late.')
    if rules.get('sloppy') and 'could not be used' not in text:
        told['family'] = 'something new'
    (home / 'description.json').write_text(json.dumps(told))
note(True)
print('done')
'''

CORNER = r'''#!/usr/bin/env python3
"""Stands in for Corner: the few answers the showrunner asks for, worked out from the made-up workspace."""
import json, os, sys
from pathlib import Path
root = Path(os.environ['FAKE_ROOT'])
words = [w for w in sys.argv[1:] if not w.startswith('--')]
n = next((w for w in words if w.isdigit()), '')
slot, film = root / f'corner/episodes/part{n}', root / f'corner/films/part{n}.mp4'
names = sorted(p.name for p in slot.iterdir()) if slot.is_dir() else []
state = 'released' if film.exists() else 'free' if not names else 'planned' if names == ['PROMPT.md'] else 'production'
movie = film if film.exists() else slot / 'candidate.mp4'
stage = 'released' if film.exists() else 'candidate-ready' if movie.exists() else 'not-started' if state == 'free' else 'in-production'
if words[0] == 'status':
    data = dict(stage=stage, media=dict(path=str(movie), duration=55.0) if movie.exists() else None)
    if movie.exists():
        sha = (slot / 'candidate.sha256').read_text().split()[0] if (slot / 'candidate.sha256').exists() else '0' * 64
        data['master' if film.exists() else 'candidate'] = dict(path=str(movie), sha256=sha)
    print(json.dumps(data) if '--json' in sys.argv else f'Part {n} • {stage}')
elif words[0] == 'doctor':
    print((root / 'doctor.json').read_text() if (root / 'doctor.json').exists() else json.dumps(dict(ok=True, capabilities=[dict(name='voices', ok=True, detail='')])))
elif words[:2] == ['prompt', 'check']:
    print(json.dumps(dict(state=state)))
elif words[:2] == ['prompt', 'produce']:
    print(f'Make The Corner Part {n} from the brief in {slot}/PROMPT.md.')
    if state == 'production':
        print(f'Production already started. An interrupted session recovers with corner status {n} --resume')
    print('RESULT ok')
elif words[:2] == ['prompt', 'iterate']:
    print(json.dumps(dict(prompt=f'Continue The Corner Part {n} with the notes below.\n\n' + Path(words[3][1:]).read_text())))
'''

LOOK = r'''#!/usr/bin/env python3
"""Stands in for the look for broken bodies. The rule `broken` says how many repairs a film needs, and `blind` that nobody can look."""
import json, os, sys, time
from pathlib import Path
root, n = Path(os.environ['FAKE_ROOT']), int(sys.argv[1])
rules = json.loads((root / 'fake.json').read_text())
log = root / 'calls.jsonl'
repairs = sum(c['kind'] == 'continue' and c['part'] == n and c['ok'] for c in map(json.loads, log.read_text().splitlines()))
left = rules.get('broken', {}).get(str(n), 0) > repairs
if '--notes' in sys.argv:
    print('Gus, right sleeve: it ends in a hollow ring.')
elif '--tell' in sys.argv:
    print('Nobody could check this version.' if rules.get('blind') else 'Still broken at 0:03.' if left else 'A fresh viewer found none.')
else:
    with (root / 'looks.jsonl').open('a') as f:
        f.write(json.dumps(dict(part=n, repairs=repairs)) + '\n')
    time.sleep(rules.get('look_seconds', 0))
    print('Nobody could look.' if rules.get('blind') else 'One thing is broken.' if left else 'Nothing is broken.')
    sys.exit(4 if rules.get('blind') else int(left))
'''


def told(**changes):
    """A complete description that passes every check."""
    return dict(dict(premise='Two men argue about something small.', caption='Men argue', opening_picture='Two men in an office.', at_stake='Nothing much.',
                     conflict='One wants it, one does not.', setting='An office.', escalation='a, b, c', family='called out', hook='accusation', hook_by='words',
                     stakes='everyday', time_pressure='none', place='agency', goon_role='mentioned', ending='rhyme', last_laugh='Marv', silent_story='some',
                     music='none', premise_clear_at=6, turns=[5, 20], twists=[], recurring=[], rhyme='I came, I saw, I goon by law.'), **changes)


def busy(root):
    """Programs that still work in a made-up workspace, with the words they were started with."""
    found = {}
    for entry in filter(str.isdigit, os.listdir('/proc')):
        try:
            if int(entry) != os.getpid() and str(root) in (Path('/proc') / entry / 'environ').read_text(errors='replace'):
                found[int(entry)] = (Path('/proc') / entry / 'cmdline').read_text(errors='replace').split('\0')
        except OSError:
            continue
    return found


class World:
    def __init__(self, now=datetime(2027, 3, 10, 9, 0, tzinfo=TZ)):
        self.root = Path(tempfile.mkdtemp(prefix='showrunner-test-')).resolve()
        self.now, self.posts = now, {}
        for name in ('corner/films', 'corner/scripts', 'corner/episodes', 'archive/corner', 'realkevbase_analytics', 'test/hands_off', 'tools/viewer', 'venv/bin', 'bin'):
            (self.root / name).mkdir(parents=True)
        for name in ('WRITING', 'PLAN_NEXT', 'PROMPT_TEMPLATE', 'FILMMAKING', 'CONTRACT', 'DIRECTING'):
            (self.root / f'corner/{name}.md').write_text(f'# {name}\n')
        for name in ('produce.sh', 'WRITE_ALONE.md', 'PLAN_ALONE.md'):
            shutil.copy2(REPO / 'test/hands_off' / name, self.root / 'test/hands_off' / name)
        for path, text in (('bin/goose', GOOSE), ('venv/bin/corner', CORNER), ('tools/viewer/look', LOOK)):
            (self.root / path).write_text(text)
            (self.root / path).chmod(0o755)
        (self.root / 'settings.toml').write_text(SETTINGS)
        self.fake()
        self.env = dict(FAKE_ROOT=str(self.root), SHOWRUNNER_ROOT=str(self.root), SHOWRUNNER_SETTINGS=str(self.root / 'settings.toml'),
                        SHOWRUNNER_TICK='0.05', SHOWRUNNER_NOW=now.isoformat(), PATH=f"{self.root / 'bin'}:{os.environ['PATH']}")
        self.before = {k: os.environ.get(k) for k in [*self.env, 'SHOWRUNNER_LEARNING']}
        os.environ.pop('SHOWRUNNER_LEARNING', None)
        os.environ.update(self.env)

    def close(self):
        """Wait for the last background program, so that nothing is written after the workspace is gone."""
        end = time.time() + 10
        while busy(self.root) and time.time() < end:
            time.sleep(0.02)
        for key, value in self.before.items():
            os.environ.pop(key, None) if value is None else os.environ.__setitem__(key, value)
        shutil.rmtree(self.root, ignore_errors=True)

    def fake(self, **rules):
        """How the stand-in chats behave, for example fail={'make 54': 1}."""
        (self.root / 'fake.json').write_text(json.dumps(dict(told=told(), **rules)))

    def calls(self, kind=None):
        log = self.root / 'calls.jsonl'
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return [r for r in rows if kind in (None, r['kind'])]

    def looks(self, part):
        """How many repairs a film had behind it each time somebody looked at its movie."""
        log = self.root / 'looks.jsonl'
        return [r['repairs'] for r in map(json.loads, log.read_text().splitlines()) if r['part'] == part] if log.exists() else []

    def place(self, now=None):
        return Place(self.root, now=now or self.now)

    def film(self, n, title='', story='', seconds=55.0, finished=None, goon=8.0, described=True, mix='', lines=None, **traits):
        """A released film with its lines, shots, card and, if wanted, a description."""
        finished = finished or self.now - timedelta(days=20)
        home, films = self.root / f'archive/corner/part{n}', self.root / 'corner/films'
        home.mkdir(parents=True, exist_ok=True)
        movie = films / f'part{n}.mp4'
        movie.write_text(f'movie {n}')
        os.utime(movie, (finished.timestamp(),) * 2)
        frames = round(seconds * 30)
        lines = lines or [('G', 'Why are you late?', 0.5, 2), ('M', 'I was gooning.', goon, goon + 1), ('M', 'I came, I saw, I goon by law.', seconds - 4, seconds - 1)]
        (home / 'performance.json').write_text(json.dumps([dict(speaker=s, text=t, start=round(a * 30), end=round(b * 30)) for s, t, a, b in lines]))
        (home / 'shots.json').write_text(json.dumps(dict(frames=frames, shots=[dict(start=0, end=frames // 2, set='office'), dict(start=frames // 2, end=frames, set='street')])))
        (home / 'mix.py').write_text(mix)
        (films / f'part{n}.md').write_text(f'# The Corner • Part {n} • {title or f"Film {n}"}\n\nStory • {story}\n')
        (films / f'part{n}.checks.json').write_text(json.dumps(dict(approval=dict(approved_sha256=f'{n:064x}'), render=dict(frames=frames), verified=dict(at=finished.isoformat()))))
        if described:
            place = self.place()
            records.refresh(place, [n])
            records.describe(place, n, told(**traits), 'test')

    def post(self, n, at, caption, seconds=55.0, sites=post_data.PLATFORMS, **numbers):
        """The posts of one film, with the numbers every later capture will show."""
        self.posts[n] = dict(at=at, caption=caption if isinstance(caption, dict) else dict.fromkeys(sites, caption), seconds=seconds, sites=sites,
                             numbers=dict(dict(views=1000, stayed=55.0, viewed=60.0, completion=20.0, watch=30.0, follows=2, likes=20, shares=2, saves=2), **numbers))

    def capture(self, at, status=None, sites=post_data.PLATFORMS, **override):
        """One run of the collector at this moment."""
        home = self.root / 'realkevbase_analytics/snapshots' / f'{at:%Y-%m-%d}' / f'{at:%H%M%S}'
        states = {}
        for site in sites:
            word = (status or {}).get(site, 'ok')
            states[site] = dict(status=word, reported_through=f'{at - timedelta(days=1):%Y-%m-%d}', profile_observed=at.isoformat(), verified=at.isoformat(), **({} if word == 'ok' else {'reason': 'the page did not load'}))
            folder = home / site
            folder.mkdir(parents=True)
            seen = [(n, p, dict(p['numbers'], **override.get(f'part{n}', {}))) for n, p in sorted(self.posts.items()) if p['at'] <= at and site in p['sites']]
            getattr(self, site)(folder, at, seen)
        (home / 'status.json').write_text(json.dumps(states))
        return home

    @staticmethod
    def table(path, rows, fields):
        with path.open('w', newline='') as f:
            out = csv.DictWriter(f, fields)
            out.writeheader()
            out.writerows(rows)

    def youtube(self, folder, at, seen):
        end = f'{at - timedelta(days=1):%Y-%m-%d}'
        url = 'https://www.youtube.com/shorts/yt{:04d}'
        self.table(folder / 'account.csv', [dict(period='90d', end_date=end, Views=1)], ['period', 'end_date', 'Views'])
        self.table(folder / 'profile.csv', [dict(subscribers=500, observed_chicago=at.isoformat())], ['subscribers', 'observed_chicago'])
        self.table(folder / 'posts_90d.csv', [dict(url=url.format(n), date=f"{p['at']:%Y-%m-%d}", title=p['caption']['youtube'], views=x['views'], duration=f"0:{int(p['seconds']) + 1:02d}" if p['seconds'] < 59 else f"1:{int(p['seconds']) - 59:02d}")
                                              for n, p, x in seen], ['url', 'date', 'title', 'views', 'duration'])
        self.table(folder / 'recent_video_analytics.csv', [{'url': url.format(n), 'Duration': int(p['seconds']) + 1, 'Views': x['views'], 'Average percentage viewed (%)': x['viewed'], 'Stayed to watch (%)': x['stayed'],
                                                            'Subscribers gained': x['follows'], 'Likes': x['likes'], 'Shares': x['shares']} for n, p, x in seen],
                   ['url', 'Duration', 'Views', 'Average percentage viewed (%)', 'Stayed to watch (%)', 'Subscribers gained', 'Likes', 'Shares'])

    def tiktok(self, folder, at, seen):
        end = f'{at - timedelta(days=1):%Y-%m-%d}'
        url = 'https://www.tiktok.com/@realkevbase/video/77{:04d}'
        self.table(folder / 'account_90d.csv', [dict(end=end, video_views=1, followers_current=100)], ['end', 'video_views', 'followers_current'])
        self.table(folder / 'video_metrics_90d.csv', [dict(url=url.format(n), date=f"{p['at']:%Y-%m-%d}", caption=p['caption']['tiktok'], views=x['views'], likes=x['likes'], shares=x['shares'], saves=x['saves'],
                                                           duration_seconds=int(p['seconds']), published_chicago=p['at'].isoformat()) for n, p, x in seen],
                   ['url', 'date', 'caption', 'views', 'likes', 'shares', 'saves', 'duration_seconds', 'published_chicago'])
        self.table(folder / 'video_insights.csv', [dict(url=url.format(n), video_views=x['views'], watched_full_video_pct=x['completion'], average_watch_time_seconds=x['watch'], new_followers=x['follows']) for n, p, x in seen],
                   ['url', 'video_views', 'watched_full_video_pct', 'average_watch_time_seconds', 'new_followers'])

    def instagram(self, folder, at, seen):
        self.table(folder / 'account_90d.csv', [dict(views=1, total_followers=100, end_utc=at.isoformat())], ['views', 'total_followers', 'end_utc'])
        self.table(folder / 'reels_90d.csv', [dict(url=f'https://www.instagram.com/reel/ig{n:04d}/', date=f"{p['at']:%Y-%m-%d}", caption=p['caption']['instagram'], views=x['views'], likes=x['likes'], shares=x['shares'],
                                                   saves=x['saves'], published_chicago=p['at'].isoformat()) for n, p, x in seen],
                   ['url', 'date', 'caption', 'views', 'likes', 'shares', 'saves', 'published_chicago'])
