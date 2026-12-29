"""Plan a batch of new episodes: free numbers, a frozen brief, one direction per episode, and a page for its writer."""
import json
import re
import subprocess
import tomllib

import fresh
import learn
import links
import pages
import records
import results
from store import Problem, own, read_json, text_sha, write, write_json

LANES = ('proven', 'variation', 'experiment')
OWNER = 'owner'
LANE_MEANS = {
    'proven': 'a kind of story that has worked, with a new premise in a new world',
    'variation': 'something that worked in part, with one thing changed on purpose',
    'experiment': 'something The Corner has hardly done',
    'owner': 'a script or brief was already there, so it was made as it is'}
PLAN = 'plan.toml'
STATE = 'batch.json'
FIELDS = ('lane', 'builds_on', 'family', 'place', 'direction', 'wish', 'test', 'side', 'why')
WINDOW = 20
WORDS = (12, 90)
NUMBERS = re.compile(r'\d\s*%|\bper cent\b|\bpercent\b|\b(views|retention|subscribers|algorithm|analytics|completion rate|stayed to watch|swipe)\b', re.I)
GUIDES = ('corner/MASTER.md', 'corner/WRITING.md', 'corner/PLAN_NEXT.md', 'corner/PROMPT_TEMPLATE.md', 'corner/FILMMAKING.md',
          'corner/CONTRACT.md', 'corner/DIRECTING.md', 'test/hands_off/WRITE_ALONE.md', 'test/hands_off/PLAN_ALONE.md')


def parse(text):
    """Episode numbers from "54-58", "54 to 58" or "54, 55 and 57"."""
    joined = re.sub(r'\s*(?:-|–|\bto\b|\bthrough\b)\s*', '-', text.strip().casefold())
    numbers = set()
    for piece in re.split(r'\s*(?:,|\+|\band\b|\s)\s*', joined):
        if not piece:
            continue
        m = re.fullmatch(r'(\d+)(?:-(\d+))?', piece)
        if not m or (m[2] and int(m[2]) < int(m[1])):
            raise Problem(f'Cannot read "{text}" as episode numbers. Write them like 54-58.')
        numbers |= set(range(int(m[1]), int(m[2] or m[1]) + 1))
    if not numbers:
        raise Problem('Which episodes? Write them like 54-58.')
    return sorted(numbers)


def name_of(parts):
    """The short name of a batch, such as 54-58 or 54-55+57."""
    runs = []
    for n in parts:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return '+'.join(f'{a}' if a == b else f'{a}-{b}' for a, b in runs)


def home(place, name):
    return place.learning / 'batches' / name


def load(place, name):
    return read_json(home(place, name) / STATE)


def save(place, batch):
    write_json(place, home(place, batch['name']) / STATE, batch)


def everything(place):
    found = [read_json(p) for p in sorted((place.learning / 'batches').glob(f'*/{STATE}'))]
    return sorted((b for b in found if b['state'] != 'dropped'), key=lambda b: b['prepared'])


def corner(place, *args):
    """Ask Corner something and get its answer as data."""
    tool = place.root / 'venv' / 'bin' / 'corner'
    done = subprocess.run([str(tool), *map(str, args), '--json'], cwd=place.root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    for line in reversed(done.stdout.strip().splitlines()):
        try:
            return dict(json.loads(line), exit=done.returncode)
        except (json.JSONDecodeError, TypeError):
            continue
    raise Problem(f'corner {" ".join(map(str, args))} gave no answer: {(done.stderr or done.stdout).strip()[-300:]}')


def script(place, part):
    return place.corner / 'scripts' / f'part{part}.md'


def brief(place, part):
    return place.corner / 'episodes' / f'part{part}' / 'PROMPT.md'


def written(path):
    return path.is_file() and path.stat().st_size > 0


def lanes(saved, count, mix):
    """Which lanes the next episodes take, so that the last 20 planned ones end up close to the wanted mix."""
    past = [r['intended']['lane'] for _, r in sorted(saved.items()) if (r.get('intended') or {}).get('lane') in LANES]
    past = past[max(0, len(past) - max(0, WINDOW - count)):]
    have = {lane: past.count(lane) for lane in LANES}
    chosen = []
    for total in range(len(past) + 1, len(past) + count + 1):
        lane = max(reversed(LANES), key=lambda x: mix[x] * total - 100 * have[x])
        have[lane] += 1
        chosen.append(lane)
    return sorted(chosen, key=LANES.index)


def given_lanes(text, count):
    """Lanes the owner asked for, written as proven/variation/experiment, such as 2/2/1."""
    m = re.fullmatch(r'(\d+)/(\d+)/(\d+)', text.strip())
    if not m or sum(map(int, m.groups())) != count:
        raise Problem(f'Write the lanes as proven/variation/experiment with a sum of {count}, such as {count}/0/0.')
    return [lane for lane, n in zip(LANES, map(int, m.groups())) for _ in range(n)]


def begun(place, n):
    """What is there for a number already: 'free', 'script' or 'brief', and Corner's word for it. None if it can't be planned any more."""
    word = corner(place, 'prompt', 'check', n).get('state')
    if word not in ('free', 'planned'):
        return None, word
    return 'brief' if word == 'planned' else 'script' if written(script(place, n)) else 'free', word


def claim(place, parts, name):
    """Refuse numbers that are taken, being made, or part of another open batch."""
    for other in everything(place):
        shared = sorted(set(parts) & {int(n) for n in other['episodes']})
        if other['name'] != name and other['state'] != 'finished' and shared:
            raise Problem(f"{fresh.parts(shared).capitalize()} already belong to batch {other['name']}, which is not finished. "
                          f"To go on with it: showrunner status {other['name']}. To give it up: showrunner drop {other['name']}")
    found, wrong = {}, []
    for n in parts:
        found[n], word = begun(place, n)
        if not found[n]:
            wrong.append(f'Part {n} is not free. Corner says: {word}.')
    if wrong:
        raise Problem('\n'.join(wrong) + '\nNothing was started. Choose other numbers.')
    return found


def template(parts, start, wanted):
    """The plan to fill in, one block per episode."""
    lane, out = iter(wanted), []
    for n in parts:
        mine = OWNER if start[n] != 'free' else next(lane)
        out += [f'[part{n}]', f'lane = "{mine}"']
        out += [] if mine == OWNER else ['builds_on = []', 'family = ""', 'place = ""', 'direction = ""', 'wish = ""', 'test = ""', 'side = ""']
        out += ['why = ""', '']
    return '\n'.join(out)


def prepare(place, parts, wanted=None):
    """Learn from everything there is, write the brief and lay out an empty plan. Safe to repeat until production starts."""
    name = name_of(parts)
    old = load(place, name)
    if old and old['state'] != 'planning':
        return old, None
    start = claim(place, parts, name)
    report = records.refresh(place)
    data = results.load(place)
    found, saved = learn.update(place, data)
    now = fresh.state(place, data['captures'])
    others = {n: r for n, r in saved.items() if n not in parts}
    text = pages.publish(place, found, others, now['text'])
    count = sum(s == 'free' for s in start.values())
    chosen = given_lanes(wanted, count) if wanted else lanes(others, count, learn.settings()['mix'])
    empty = template(parts, start, chosen)
    path = home(place, name) / PLAN
    if not path.exists() or (old and text_sha(path.read_text(encoding='utf-8')) == old['empty_plan']):
        write(place, path, empty)
    write(place, home(place, name) / pages.BRIEF, text)
    write_json(place, home(place, name) / 'findings.json', found)
    batch = dict(name=name, state='planning', prepared=place.now().isoformat(), brief=text_sha(text), numbers=now, lanes=chosen,
                 empty_plan=text_sha(empty), episodes={str(n): dict(start=start[n]) for n in parts})
    save(place, batch)
    return batch, dict(text=text, numbers=now, refreshed=report, gaps=fresh.coverage(place, data['table'], saved) + fresh.moved(found),
                       undescribed=fresh.undescribed(place, saved))


def read_plan(place, name):
    path = home(place, name) / PLAN
    if path.exists():
        path.chmod(0o600)
        own(place, path)
    try:
        return tomllib.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        raise Problem(f'There is no plan at {path}. Run showrunner prepare {name} first.') from None
    except tomllib.TOMLDecodeError as exc:
        raise Problem(f'{path} cannot be read: {exc}. Put every text in one pair of double quotation marks.') from exc


def _close(a, b):
    x, y = links.stems(a), links.stems(b)
    return len(x & y) / min(len(x), len(y)) if len(x) > 3 and len(y) > 3 else 0.0


def problems(place, batch, plan, found, saved):
    """Everything that keeps a plan from being used, in words its author can act on."""
    _, words = records.vocabulary()
    asked, wrong = learn.questions(place), []
    parts = [int(n) for n in batch['episodes']]
    extra = set(plan) - {f'part{n}' for n in parts}
    if extra:
        wrong.append(f'{", ".join(sorted(extra))} is not part of this batch.')
    taken = {}
    for n in parts:
        entry, mine = plan.get(f'part{n}'), batch['episodes'][str(n)]
        if entry is None:
            wrong.append(f'Part {n}: its block [part{n}] is missing.')
            continue
        unknown = set(entry) - set(FIELDS)
        if unknown:
            wrong.append(f'Part {n}: unknown field {", ".join(sorted(unknown))}.')
        lane = entry.get('lane')
        if (lane == OWNER) != (mine['start'] != 'free'):
            wrong.append(f'Part {n}: ' + ('there is a script or brief already, so its lane is "owner".' if mine['start'] != 'free'
                                          else 'there is no script or brief yet, so choose one of ' + ', '.join(LANES) + '.'))
            continue
        if lane == OWNER:
            continue
        taken[n] = entry
        text = entry.get('direction', '')
        size = len(text.split())
        if not WORDS[0] <= size <= WORDS[1]:
            wrong.append(f'Part {n}: the direction has {size} words. Say in {WORDS[0]} to {WORDS[1]} words where to look for the idea.')
        for field in ('direction', 'wish'):
            hit = NUMBERS.search(entry.get(field, ''))
            if hit:
                wrong.append(f'Part {n}: the {field} says "{hit[0]}". Say what the story should be, not how films performed. '
                             'Scripts are kept in Git and the numbers stay private.')
        for field in ('family', 'place'):
            if entry.get(field) not in words[field]['values']:
                wrong.append(f'Part {n}: {field} "{entry.get(field, "")}" is not one of: {", ".join(words[field]["values"])}.')
        based = entry.get('builds_on') or []
        if lane != 'experiment' and not based:
            wrong.append(f'Part {n}: name the film or films it builds on, such as builds_on = [37].')
        wrong += [f'Part {n}: it builds on Part {m}, which has no record.' for m in based if m not in saved or m in parts]
        test, side = entry.get('test', ''), entry.get('side', '')
        if test and (test not in asked or side not in ('yes', 'no')):
            wrong.append(f'Part {n}: test "{test}", side "{side}" is unknown. Copy the name of a question and a side, yes or no, from the brief.')
        elif test and asked[test].get('fixed'):
            wrong.append(f'Part {n}: "{test}" is about a fixed rule. It is never put to a test.')
        elif test and asked[test].get('guide', side) != side:
            wrong.append(f'Part {n}: side "{side}" of "{test}" goes against a rule of the owner. {asked[test]["guide_says"]}')
        elif side and not test:
            wrong.append(f'Part {n}: a side without a test.')
        for m in pages.recent_films(saved, len(saved)):
            premise = (saved[m].get('described') or {}).get('premise', '')
            if m not in parts and _close(text, premise) > 0.6:
                wrong.append(f'Part {n}: the direction retells Part {m}, "{saved[m]["title"]}". Take the kind of story, not the story.')
    given = sorted((e.get('lane') for e in taken.values()), key=str)
    if taken and given != sorted(batch['lanes']):
        wrong.append('The lanes of this batch are ' + ', '.join(batch['lanes']) + '. You may swap them between episodes.')
    wrong += diversity(taken, saved, parts)
    return wrong


def diversity(taken, saved, parts):
    """Keep one batch from telling the same story twice."""
    wrong, most = [], max(1, -(-len(taken) * 2 // 5))
    for field, label in (('family', 'story type'), ('place', 'place')):
        for v in sorted({e.get(field) for e in taken.values() if e.get(field)}):
            who = [n for n, e in taken.items() if e.get(field) == v]
            if len(who) > most:
                wrong.append(f'{fresh.parts(who)} share the {label} "{v}". At most {most} of {len(taken)} may.')
    for m in sorted({m for e in taken.values() for m in e.get('builds_on') or []}):
        who = [n for n, e in taken.items() if m in (e.get('builds_on') or [])]
        if len(who) > most:
            wrong.append(f'{fresh.parts(who)} all build on Part {m}. At most {most} of {len(taken)} may.')
    worn = [v for f, v, _ in pages.worn_out({n: r for n, r in saved.items() if n not in parts}) if f == 'family']
    for v in worn:
        who = [n for n, e in taken.items() if e.get('family') == v]
        if len(who) > 1:
            wrong.append(f'{fresh.parts(who)} all use the story type "{v}", which came up too often lately. Use it once at most.')
    listed = sorted(taken)
    for i, a in enumerate(listed):
        for b in listed[i + 1:]:
            if _close(taken[a].get('direction', ''), taken[b].get('direction', '')) > 0.6:
                wrong.append(f'Parts {a} and {b} have almost the same direction.')
    return wrong


def assignment(place, batch, plan, n, found, saved):
    """The page the writer and the planner of one episode get. It has no numbers and no history."""
    _, words = records.vocabulary()
    entry, parts = plan[f'part{n}'], [int(x) for x in batch['episodes']]
    based = [f"{saved[m]['title']} ({place.corner / 'films' / f'part{m}.md'})" for m in entry.get('builds_on') or []]
    about = {'proven': 'This kind of story has worked before' + (f', for example in {fresh.listed(based)}' if based else '')
                       + '. Bring a new premise. It must not feel like a sequel or a copy.',
             'variation': f'It starts from something that worked in part: {fresh.listed(based)}. Keep what was good about it and tell a new story. The direction says what is different this time.',
             'experiment': 'The Corner has hardly done this before, so be bold within its rules.'}[entry['lane']]
    out = [f'# The direction for Part {n}', '',
           f'For the agents who write and plan this episode. {place.corner / "WRITING.md"} decides what The Corner is, and it wins if anything here disagrees with it.', '',
           '## Where to look for the idea', '', entry['direction'].strip(), '',
           f"* Kind of story: {entry['family']}. {words['family']['values'][entry['family']]}",
           f"* Mostly set: {entry['place']}. {words['place']['values'][entry['place']]}", '', about, '']
    if entry.get('wish'):
        out += ['## What the owner asked for', '', entry['wish'].strip(), '']
    if entry.get('test'):
        question = learn.questions(place)[entry['test']]
        out += ['## Keep this through every rewrite', '', question[f"try_{entry['side']}"], '',
                'This is being tried out on purpose, so the finished film has to do it. Everything else is open.', '']
    liked = [e['if_' + e['side']] for _, e in pages.guidance(found) if e['strength'] in ('strong', 'fair')][:3]
    if liked:
        out += ['## What has gone down well', '', *[f'* {text}' for text in liked], '', 'These are tendencies. A funnier idea beats them.', '']
    told = [n2 for n2 in pages.recent_films(saved, 15) if n2 not in parts]
    out += ['## Already told', '', 'Tell a different story from these:', '']
    out += [f"* {(saved[m].get('described') or {}).get('premise') or (saved[m].get('intended') or {}).get('direction', '')}" for m in reversed(told)]
    others = [f"* Part {m}: {plan[f'part{m}']['direction'].strip()}" for m in parts if m != n and plan[f'part{m}'].get('direction')]
    if others:
        out += ['', 'Other episodes are being written at the same time. Leave these to them:', '', *others]
    return '\n'.join(out) + '\n'


def check(place, name):
    """Accept a filled-in plan: write every episode's page and record what it is meant to be, before anybody makes it."""
    batch = load(place, name)
    if not batch:
        raise Problem(f'There is no batch {name}. Run showrunner prepare {name} first.')
    if batch['state'] not in ('planning', 'planned'):
        raise Problem(f'Batch {name} has started, so its plan is fixed.')
    plan, found, saved = read_plan(place, name), read_json(home(place, name) / 'findings.json'), records.everything(place)
    wrong = problems(place, batch, plan, found, saved)
    if wrong:
        raise Problem('The plan is not ready:\n- ' + '\n- '.join(wrong))
    asked = learn.questions(place)
    for n in (int(x) for x in batch['episodes']):
        entry, mine = plan[f'part{n}'], batch['episodes'][str(n)]
        mine.update(lane=entry['lane'])
        intended = dict(batch=name, lane=entry['lane'], planned=place.now().isoformat(), brief=batch['brief'], why=entry.get('why', ''))
        if entry['lane'] != OWNER:
            text = assignment(place, batch, plan, n, found, saved)
            path = write(place, home(place, name) / f'part{n}.md', text)
            mine.update(page=str(path), page_sha=text_sha(text))
            intended.update({k: entry[k] for k in ('builds_on', 'family', 'place', 'direction', 'wish') if entry.get(k)})
            if entry.get('test'):
                q = asked[entry['test']]
                intended['test'] = dict(question=entry['test'], side=entry['side'], ask=q['ask'], condition=q[entry['side']], asked_for=q[f"try_{entry['side']}"])
        records.plan(place, n, intended)
    batch.update(state='planned', planned=place.now().isoformat())
    save(place, batch)
    return batch


def guides(place):
    """Fingerprints of the shared instructions, to notice when somebody changes them during a batch."""
    return {g: text_sha((place.root / g).read_text(encoding='utf-8')) for g in GUIDES if (place.root / g).exists()}
