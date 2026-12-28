"""One page per episode: what was planned, what the finished film contains, and which version that was read from."""
import re
import tomllib

import films
from store import HERE, Problem, read_json, sha256, write_json

TEXTS = ('premise', 'caption', 'opening_picture', 'at_stake', 'conflict', 'setting', 'escalation')
OPTIONAL = ('rhyme', 'notes', 'confidence', 'changed_in_production')


def vocabulary():
    with (HERE / 'vocabulary.toml').open('rb') as f:
        words = tomllib.load(f)
    return words.pop('version'), words


def path(place, part):
    return place.learning / 'episodes' / f'part{part}.json'


def load(place, part):
    return read_json(path(place, part))


def everything(place):
    """All saved records by part number."""
    found = {}
    for p in (place.learning / 'episodes').glob('part*.json'):
        if m := re.fullmatch(r'part(\d+)', p.stem):
            found[int(m[1])] = read_json(p)
    return dict(sorted(found.items()))


def save(place, record):
    write_json(place, path(place, record['part']), record)


def refresh(place, parts=None):
    """Measure new and changed films. Returns what was new, what changed and what still needs a description."""
    report = dict(new=[], changed=[], undescribed=[], missing=[])
    version, _ = vocabulary()
    known = films.parts(place)
    for part in parts if parts is not None else known:
        if part not in known:
            report['missing'].append(part)
            continue
        src = films.sources(place, part)
        fingerprint = films.movie_sha(src)
        old = load(place, part) or {}
        film = dict(path=place.shown(src['movie']), sha256=fingerprint, state=src['state'],
                    finished=films.finished(src).isoformat())
        same = old.get('film', {}).get('sha256') == fingerprint
        if not (same and old.get('measured', {}).get('version') == films.VERSION
                and old['film']['state'] == film['state'] and old.get('title') == films.title(src)):
            record = dict(part=part, title=films.title(src), film=film, measured=films.measure(place, part, src),
                          described=old.get('described'), intended=old.get('intended'),
                          draft=films.compare_draft(src) or old.get('draft'), posts=old.get('posts') or {}, updated=place.now().isoformat())
            if same:
                record['film']['finished'] = old['film']['finished']
            save(place, record)
            report['changed' if old.get('film') else 'new'].append(part)
            old = record
        if state(old, version) != 'current':
            report['undescribed'].append(part)
    return report


def state(record, version=None):
    """Whether the creative description fits the film as it is now."""
    told = (record or {}).get('described')
    if not told:
        return 'missing'
    if told['film_sha256'] != record['film']['sha256']:
        return 'out of date'
    if told['vocabulary'] != (version or vocabulary()[0]):
        return 'old word list'
    return 'current'


def problems(data, seconds):
    """Everything wrong with a description, in words its author can act on."""
    _, words = vocabulary()
    partial = data.get('confidence') == 'partial'
    found = []
    allowed = {*words, *TEXTS, *OPTIONAL, 'premise_clear_at', 'turns', 'twists', 'recurring'}
    found += [f'Unknown field "{k}".' for k in data if k not in allowed]
    for field, about in words.items():
        value = data.get(field)
        if value is None:
            if not partial and field != 'music':
                found.append(f'"{field}" is missing. {about["ask"]}')
        elif value not in about['values']:
            found.append(f'"{field}" is "{value}". Use one of: {", ".join(about["values"])}.')
    for field in TEXTS:
        text = data.get(field)
        if not partial and not (isinstance(text, str) and text.strip()):
            found.append(f'"{field}" is missing.')
        elif isinstance(text, str) and len(text) > 260:
            found.append(f'"{field}" is {len(text)} characters long. Keep it under 260.')

    def moment(name, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= (seconds or 180) + 0.5:
            found.append(f'"{name}" has {value!r}. Give a time in seconds inside the film.')

    if 'premise_clear_at' in data or not partial:
        moment('premise_clear_at', data.get('premise_clear_at'))
    for value in data.get('turns') or []:
        moment('turns', value)
    twists = data.get('twists')
    if twists is None and not partial:
        found.append('"twists" is missing. Use an empty list if there is none.')
    for twist in twists or []:
        if not isinstance(twist, dict) or not twist.get('what'):
            found.append('Each entry of "twists" needs "at" and "what".')
        else:
            moment('twists', twist.get('at'))
    if not isinstance(data.get('recurring', []), list):
        found.append('"recurring" has to be a list.')
    return found


def describe(place, part, data, by):
    """Save a creative description, tied to the exact movie it was written from."""
    record = load(place, part)
    if not record:
        raise Problem(f'Part {part} has no record yet. Run showrunner learn first.')
    wrong = problems(data, record['measured'].get('seconds'))
    if wrong:
        raise Problem('This description cannot be used yet:\n- ' + '\n- '.join(wrong))
    version, _ = vocabulary()
    record['described'] = dict(film_sha256=record['film']['sha256'], vocabulary=version, by=by,
                               date=place.now().date().isoformat(), **data)
    record['updated'] = place.now().isoformat()
    save(place, record)
    return record


def plan(place, part, intended):
    """Save what an episode is meant to be before anybody makes it."""
    record = load(place, part) or dict(part=part, title='', film={}, measured={}, described=None, draft=None)
    record['intended'] = intended
    record['updated'] = place.now().isoformat()
    save(place, record)


def unplan(place, part):
    """Forget the plan for an episode that was never made."""
    record = load(place, part)
    if record and record.get('film'):
        save(place, dict(record, intended=None))
    elif record:
        path(place, part).unlink()


def remember_posts(place, saved, table, known):
    """Keep the address, ID and posting time of every post on its episode's page. Returns the matches that are different from before."""
    moved = []
    for n, record in saved.items():
        old, new = record.get('posts') or {}, {}
        for site, p in table.get(n, {}).items():
            same = old.get(site, {}).get('id') == p['id']
            new[site] = {k: p[k] for k in ('id', 'url', 'published', 'exact_time', 'state', 'other_edit')}
            new[site]['since'] = old[site]['since'] if same else place.now().date().isoformat()
        for site, before in old.items():
            if site not in new and (site, before['id']) not in known:
                new[site] = before
            elif new.get(site, {}).get('id') != before['id']:
                moved.append(dict(part=n, platform=site, before=before['id'], now=new.get(site, {}).get('id')))
        if new != old:
            record['posts'] = new
            save(place, record)
    return moved


def _plain(text):
    return ' '.join(re.findall(r"[a-z0-9]+", text.casefold().replace('’', "'").replace("'", '')))


def traits(record):
    """Everything a question can ask about a film, as plain values. Empty if the film was changed since it was described."""
    if not record or not record.get('film'):
        return {}
    facts = {k: v for k, v in record['measured'].items() if isinstance(v, (int, float, bool, str)) and k != 'version'}
    facts['part'] = record['part']
    told = record.get('described')
    if not told or told['film_sha256'] != record['film']['sha256']:
        return facts
    _, words = vocabulary()
    facts.update({f: told[f] for f in words if told.get(f) is not None})
    if told.get('premise_clear_at') is not None:
        facts['premise_clear_at'] = told['premise_clear_at']
    if told.get('confidence') != 'partial':
        facts['twists'] = len(told.get('twists') or [])
        facts['turns'] = len(told.get('turns') or [])
        facts['has_rhyme'] = bool(told.get('rhyme'))
        closing = record['measured'].get('closing_line')
        if closing:
            facts['rhyme_is_last'] = bool(told.get('rhyme')) and closing['speaker'] == 'Marv' and any(
                len(piece.split()) > 2 and piece in _plain(told['rhyme'])
                for piece in [_plain(s) for s in re.split(r'[.?!]\s*', closing['text'])])
    for thing in ('gun', 'gunshot', 'pink coupe', 'Linda'):
        facts['has_' + thing.replace(' ', '_').lower()] = thing in (told.get('recurring') or [])
    facts['has_gunshot'] = facts.pop('gunshot', False) or facts['has_gunshot']
    return facts


def file_sha(place, shown):
    p = place.root / shown
    return sha256(p) if p.exists() else None
