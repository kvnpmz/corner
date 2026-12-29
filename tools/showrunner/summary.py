"""What the owner sees when a batch ends: the movies, what each one tried, and what went wrong on the way."""
import subprocess
from collections import defaultdict

import batch as plans
import fresh
import learn
import pages
import records
import runner
from posts import LABELS
from store import read_json, when, write

FILE = 'REPORT.md'


def delivered(record, test):
    """Whether the finished film does what it was meant to try. None while nobody has described it."""
    return learn.check(records.traits(record), test['condition']) if records.traits(record) else None


def looked_over(place, n):
    """What the look for broken bodies and clothes has to say about this movie, in lines for the owner."""
    tool = place.root / 'tools' / 'viewer' / 'look'
    if not tool.exists():
        return []
    done = subprocess.run([str(tool), str(n), '--tell'], cwd=place.root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return [f'* {line}' for line in done.stdout.splitlines()]


def film(place, n, mine):
    """One finished film."""
    record = records.load(place, n) or {}
    told, meant = record.get('described') or {}, record.get('intended') or {}
    now = runner.ready(place, n) or mine['finished']
    fits = told.get('film_sha256') == now['sha256']
    out = [f"### Part {n} • {record.get('title') or 'untitled'}", '', f"* Movie: `{now['movie']}`, {now['seconds']:.1f} seconds", f"* SHA-256: `{now['sha256']}`"]
    if fits:
        out.append(f"* Story: {told['premise']}")
    lane = meant.get('lane')
    if lane:
        based = ', '.join(f'Part {m}' for m in meant.get('builds_on', []))
        out.append(f'* Direction: {lane}, {plans.LANE_MEANS[lane]}' + (f' (builds on {based})' if based else ''))
    if meant.get('test'):
        verdict = {True: 'the finished film does it', False: 'the finished film does something else, so it does not count as a test',
                   None: 'not checked yet'}[delivered(record, meant['test']) if fits else None]
        out.append(f"* Tries out: {meant['test']['asked_for']} Result: {verdict}.")
    if fits and meant.get('family') and told.get('family') != meant['family']:
        out.append(f"* It became a different kind of story than planned: {told['family']} instead of {meant['family']}.")
    if now['sha256'] != mine['finished']['sha256']:
        out.append('* It was changed after this batch finished it.')
    return out + looked_over(place, n) + ['']


def together(place, done):
    """Films of this batch that try out both sides of one question. They only teach something if they go up on the same day."""
    sides = defaultdict(lambda: defaultdict(list))
    for n in done:
        test = ((records.load(place, n) or {}).get('intended') or {}).get('test')
        if test:
            sides[test['question']][test['side']].append(n)
    return [sorted(n for group in s.values() for n in group) for s in sides.values() if len(s) == 2]


def for_the_owner(place, name):
    """What the numbers say against a rule of the owner. Writers never hear about it."""
    found = pages.for_the_owner(read_json(plans.home(place, name) / 'findings.json', {'questions': {}}))
    return [f"* {pages.capital(e[e['side'] + '_is'])} did better. {pages.evidence(e)}. {pages.capital(pages.SAY[e['strength']])}. {e['guide_says']}" for _, e in found]


def build(place, name):
    """The whole report as text. It is also saved in the batch's folder."""
    batch, word = runner.standing(place, name)
    parts = {int(n): m for n, m in batch['episodes'].items()}
    done = {n: m for n, m in parts.items() if m.get('finished')}
    read = ', '.join(f"{LABELS[s]} {when(r['observed']):%b %-d %H:%M}" for s, r in batch['numbers']['platforms'].items())
    out = [f'# Batch {name}', '', f"{len(done)} of {len(parts)} review movies are ready. The batch is {word}. "
           f'It was planned from numbers read at these times: {read or "none"}.', '']
    if batch['numbers']['stale'] or batch['numbers']['missing']:
        out += [f"Not everything was current when it was planned. {batch['numbers']['text']}", '']
    for n, m in done.items():
        out += film(place, n, m)
    if len(done) < len(parts):
        out += ['## Not finished', '', *[f'* {row}' for row in runner.rows(place, batch) if int(row.split(':')[0].split()[1]) not in done], '']
    trouble = [f"* Part {n}: {runner.STAGES[t['step']]} took more than one try" for n, m in parts.items()
               for t in m.get('earlier', []) + m.get('tries', []) if not t['ok']]
    after = batch.get('guides_after') or plans.guides(place)
    changed = [g for g, sha in (batch.get('guides') or {}).items() if after.get(g) != sha]
    trouble += [f'* {g} was changed while the batch was running, so later episodes may follow newer rules.' for g in changed]
    if trouble:
        out += ['## On the way', '', *dict.fromkeys(trouble), '']
    if done:
        out += ['## What you can do', '', '* To ask for changes, write what you want in plain words and name the part.',
                '* To release one, send: "I approve Part N for release, SHA-256" and the full code from above.',
                '* Post them on the same day if you can, because films are compared with others from that day.'
                + ''.join(f' {fresh.parts(group)} try out both sides of one question, so they belong together.' for group in together(place, done)),
                '* After posting, run `reel-analytics` on your desktop now and then. The next batch learns from these films by itself.', '']
    against = for_the_owner(place, name)
    if against:
        out += ['## What only you can decide', '', 'These numbers point away from something you asked for. No agent acts on them.', '', *against, '']
    text = '\n'.join(out)
    write(place, plans.home(place, name) / FILE, text)
    return text
