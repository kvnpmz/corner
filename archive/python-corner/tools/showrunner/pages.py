"""Write what was learned as two pages: LEARNINGS.md for the record, DAILY_BRIEF.md for the next batch."""
import re
from collections import Counter, defaultdict
from statistics import median

import learn
import records
from posts import LABELS, PLATFORMS
from store import read_json, when, write

LEARNINGS = 'LEARNINGS.md'
BRIEF = 'DAILY_BRIEF.md'
BRIEF_WORDS = 900
RECENT = 10
LONGER = 20
CONFIDENT = ('strong', 'fair', 'hint')
SAY = {'strong': 'strong', 'fair': 'fair', 'hint': 'only a hint', 'mixed': 'mixed', 'no difference': 'no difference seen',
       'open': 'open', 'too little data': 'too little data'}
FIELDS = {'family': 'story type', 'hook': 'opening', 'hook_by': 'opening carried by', 'place': 'place', 'stakes': 'stakes',
          'time_pressure': 'time pressure', 'goon_role': 'role of gooning', 'ending': 'ending', 'last_laugh': 'last laugh',
          'silent_story': 'told in pictures', 'music': 'music'}
MEASURED = {'premise_clear_at': 'seconds until the premise is clear', 'words': 'spoken words', 'shot_seconds': 'seconds per shot',
            'turns': 'turns in the story', 'cuts_first_5s': 'cuts in the first 5 seconds', 'longest_pause': 'seconds of silence at most',
            'quiet_ending': 'silent seconds at the end', 'marv_share': "Marv's share of the words"}
WORKS = 0.45
"""A film held up on a platform if it beat about half of its neighbours there."""
SHINES = 0.7
TRAILS = 0.4


def num(value, unit=''):
    if value is None:
        return '—'
    if unit == '%':
        return f'{value:.1f}%'
    if abs(value) >= 100:
        return f'{value:,.0f}{unit}'
    return f'{value:.1f}'.removesuffix('.0') + unit


def films(numbers, limit=8):
    shown = [f'{n}' for n in sorted(numbers, reverse=True)[:limit]]
    more = len(numbers) - len(shown)
    return ', '.join(shown) + (f' and {more} more' if more > 0 else '') if shown else 'none'


def of(won, pairs):
    return f'{num(won)} of {pairs}'


def capital(text):
    return text[:1].upper() + text[1:]


def listed(items):
    items = list(items)
    return ' and '.join(items) if len(items) < 3 else ', '.join(items[:-1]) + ' and ' + items[-1]


def days(count):
    return 'one posting day' if count == 1 else f'{count} posting days'


def named(saved, n):
    return f"{saved[n]['title'] or 'Untitled'} ({n})"


def told(saved, n):
    return (saved.get(n) or {}).get('described') or {}


def result_line(entry, part):
    """One platform's numbers for one question."""
    label = f"{LABELS[part['platform']]}, {part['label']}"
    if part.get('yes_median') is None:
        return f'- {label}: no comparable films yet.'
    line = (f"- {label}: {num(part['yes_median'], part['unit'])} for {entry['yes_is']} ({len(part['yes'])}), "
            f"{num(part['no_median'], part['unit'])} for {entry['no_is']} ({len(part['no'])}).")
    if not part.get('pairs'):
        return line + ' None of them went up on the same day.'
    line += f" The first group won {of(part['won'], part['pairs'])} same-day comparisons over {days(part['days'])}"
    if part.get('share_without_best') is not None and part['grade'] in ('clear', 'likely', 'open'):
        line += f", {part['share_without_best']:.0%} without the best film (Part {part['best']})"
    line += '.'
    if abs(part.get('length_gap', 0)) > 4:
        line += f" Careful: the first group is {num(abs(part['length_gap']))} s {'longer' if part['length_gap'] > 0 else 'shorter'}."
    return line


def against_guide(entry):
    """The evidence points away from something the owner asked for."""
    return bool(entry['side'] and entry.get('guide') and entry['side'] != entry['guide'] and entry['strength'] in CONFIDENT)


def finding(key, entry, full):
    """One entry of LEARNINGS.md. Findings get their own heading, the rest stays short."""
    side = entry['side']
    verdict = f"**{capital(SAY[entry['strength']])}.**"
    if entry['strength'] == 'mixed':
        verdict += ' The platforms disagree.'
    elif side:
        verdict += {'yes': ' Yes, it looks that way.', 'no': ' No, it looks the other way round.'}[side]
    lines = [f"### {entry['ask']}", '', f'{verdict} `{key}`', ''] if full else [f"**{entry['ask']}** `{key}`", '']
    lines += [result_line(entry, p) for p in entry['platforms']]
    main = max(entry['platforms'], key=lambda p: p.get('pairs') or 0)
    against = f" Speaks against it: {films(main['against'])}." if main.get('against') and entry['strength'] in CONFIDENT else ''
    lines.append(f"- Films: {films(main['yes'])} against {films(main['no'])}.{against}")
    if entry.get('caution'):
        lines.append(f"- Careful: {entry['caution']}")
    if side and entry['strength'] in CONFIDENT:
        if entry.get('fixed'):
            lines.append(f"- {entry['guide_says']} That stays as it is, whatever the numbers say.")
        elif against_guide(entry):
            lines.append(f"- For the owner: {entry['guide_says']} These numbers point the other way. Writers are not told, because only you change that.")
        else:
            lines.append(f"- For writing: {entry['if_' + side]}")
    tested = [t for t in entry['tests'] if t['delivered'] is not None]
    if tested:
        lines.append('- Made to test it: ' + ', '.join(
            f"Part {t['part']}" + ('' if t['delivered'] else ' (the finished film does something else, so it does not count)') for t in tested) + '.')
    lines.append(f'- {story_so_far(entry)}')
    return lines + ['']


def story_so_far(entry):
    """How the verdict moved over time, so a finding can weaken in plain sight."""
    steps = []
    for h in entry['history']:
        text = SAY[h['strength']] + (f", in favor of {entry[h['side'] + '_is']}" if h['side'] else '')
        if not steps or steps[-1][1] != text:
            steps.append((h['date'], text))
    if len(steps) == 1:
        return f"Last checked {entry['last_checked']}. Same verdict since {steps[0][0]}."
    return f"Last checked {entry['last_checked']}. Verdicts so far: " + '; '.join(f'{d} {t}' for d, t in steps[-5:]) + '.'


def trait_text(lead):
    field, op, value = re.match(r'(\S+) (=|<=) (.+)', lead['trait']).groups()
    if op == '<=':
        return f'{value} or fewer {MEASURED[field]}'
    return f'{FIELDS.get(field, field)} "{value}"'


def lead_line(lead):
    word = 'better' if lead['better'] else 'worse'
    return (f"- {capital(trait_text(lead))}: {word} on {LABELS[lead['platform']]}, {lead['label']} "
            f"({num(lead['yes_median'], lead['unit'])} against {num(lead['no_median'], lead['unit'])}, "
            f"won {of(lead['won'], lead['pairs'])} over {days(lead['days'])}, {lead['films']} films).")


def families(found, saved, least=3):
    """Story types with enough films, from the one whose films usually beat their neighbours."""
    groups = defaultdict(list)
    for n, s in found['standing'].items():
        kind = told(saved, n).get('family')
        if kind and s['on'] >= 2:
            groups[kind].append((s['weakest'], s['average'], n))
    rows = [(f, median(w for w, _, _ in g), median(a for _, a, _ in g), [n for *_, n in g]) for f, g in groups.items() if len(g) >= least]
    return sorted(rows, key=lambda r: (-r[2], r[0]))


def capture_line(found):
    latest = {c['platform']: c for c in found['captures']}
    return ', '.join(f"{LABELS[s]} read {when(latest[s]['observed']):%b %-d %H:%M}" for s in PLATFORMS if s in latest) or 'no analytics yet'


def learnings(place, found, saved):
    """The full record of findings, open questions and contradictions."""
    live = {k: e for k, e in found['questions'].items() if not e.get('retired')}
    order = {s: i for i, s in enumerate(learn.STRENGTHS)}
    judged = sum(len(e['platforms']) for e in live.values())
    span = f"Parts {min(found['films'])} to {max(found['films'])}" if found['films'] else 'none yet'
    out = ['# What we have learned', '',
           f"Worked out by the program on {when(found['checked']):%B %-d, %Y} from {len(found['films'])} posted films ({span}). "
           f'{capital(capture_line(found))}.', '',
           'These are patterns, not proof. A film can do well for reasons nobody wrote down. '
           'Nothing here changes a creative rule. [WRITING.md](/workspace/archive/python-corner/corner/WRITING.md) and the owner decide.', '',
           'The program compares films that went up on the same day, at about the same age, and counts how often each side wins. '
           f'Half would mean no difference. It checked {judged} comparisons, so some of the hints are probably luck.', '',
           '| Word | Meaning |', '|---|---|', *[f'| {capital(SAY[s])} | {capital(t)} |' for s, t in learn.STRENGTHS.items()], '']
    if found['rewards']:
        out += ['## What brings views', '', 'In same-day comparisons, the film that did better at this also got more views:', '']
        out += [f"- {LABELS[r['platform']]}, {r['label']}: {of(r['won'], r['pairs'])} times." for r in found['rewards']] + ['']
    for head, kinds, full in (('Findings', CONFIDENT, True), ('Contradictory', ('mixed',), True), ('Still open', ('open',), False),
                              ('No difference seen', ('no difference',), False), ('Not enough films yet', ('too little data',), False)):
        entries = sorted(((k, e) for k, e in live.items() if e['strength'] in kinds), key=lambda kv: (order[kv[1]['strength']], kv[0]))
        if entries:
            out += [f'## {head}', '']
            for k, e in entries:
                out += finding(k, e, full)
    out += ['## Patterns nobody asked about', '',
            f"The program also looked at {found['looked_at']} combinations of trait and number. With that many, some look good by accident. "
            'Use them as ideas for a test, never as advice.', '']
    out += [lead_line(x) for x in found['leads'][:6]] or ['- None yet.']
    out += ['', '## How the films did', '',
            'Each number says how many of the films posted around the same time this one beat, on average over the measures of that platform.', '',
            '| Part | Title | YouTube | TikTok | Instagram |', '|---|---|---:|---:|---:|']
    rows = list(found['standing'].items())
    shown = rows if len(rows) <= 24 else rows[:12] + rows[-12:]
    for n, s in shown:
        cells = ' | '.join(f"{s['platforms'][p]:.0%}" if p in s['platforms'] else '—' for p in PLATFORMS)
        out.append(f"| {n} | {saved[n]['title']} | {cells} |")
    if len(rows) > len(shown):
        out += ['', f'{len(rows) - len(shown)} films in between are left out here. `tools/showrunner/showrunner film N` shows any film.']
    kinds = families(found, saved, least=2)
    if kinds:
        out += ['', '## Story types', '', '| Story type | Films | Typical | On its weakest platform |', '|---|---|---:|---:|']
        out += [f'| {capital(f)} | {films(n)} | {a:.0%} | {w:.0%} |' for f, w, a, n in kinds]
    retired = [e for e in found['questions'].values() if e.get('retired')]
    if retired:
        out += ['', '## No longer asked', ''] + [f"- {e['ask']} Last verdict: {SAY[e['strength']]}, {e['last_checked']}." for e in retired]
    return '\n'.join(out) + '\n'


def recent_films(saved, count):
    """The last films by number, including planned ones and those nobody has posted yet."""
    usable = [n for n, r in saved.items() if r.get('described') or (r.get('intended') or {}).get('direction')]
    return sorted(usable)[-count:]


def used_lately(saved, count=RECENT):
    """What the last films were made of, from the finished film where there is one and from the plan otherwise."""
    tally = defaultdict(Counter)
    for n in recent_films(saved, count):
        source = told(saved, n) or saved[n].get('intended') or {}
        for field in FIELDS:
            if source.get(field):
                tally[field][source[field]] += 1
    return tally


def worn_out(saved):
    """Story types, openings and places that came up too often in the last films."""
    tally = used_lately(saved)
    limits = {'family': 3, 'hook': 4, 'place': 4}
    return [(f, v, c) for f, limit in limits.items() for v, c in tally[f].most_common() if c >= limit and v != 'other']


def hardly_tried(saved):
    """One value of each word list that the last 20 films left almost untouched."""
    tally = used_lately(saved, LONGER)
    _, words = records.vocabulary()
    found = []
    for field in ('family', 'hook', 'place', 'time_pressure', 'silent_story'):
        rare = [(tally[field][v], v, about) for v, about in words[field]['values'].items() if v not in ('other', 'none') and tally[field][v] <= 1]
        if rare:
            count, v, about = min(rare, key=lambda r: r[0])
            found.append((field, v, count, about))
    return found


def used_up(saved):
    """Films that at least two of the last episodes were already built on. They make room for others."""
    tally = Counter(m for n in recent_films(saved, LONGER) for m in (saved[n].get('intended') or {}).get('builds_on', []))
    return {m for m, count in tally.items() if count >= 2}


def recent_story(saved, n):
    text = told(saved, n).get('caption') or told(saved, n).get('premise') or (saved[n].get('intended') or {}).get('direction', '')
    cut = text.rstrip('.').split()
    return f'{n} ' + ' '.join(cut[:12]) + ('…' if len(cut) > 12 else '')


def guidance(found):
    """Advice the evidence supports so far, strongest first. Nothing here goes against a rule of the owner."""
    order = {s: i for i, s in enumerate(CONFIDENT)}
    rows = [(k, e) for k, e in found['questions'].items() if e['strength'] in CONFIDENT and e['side']
            and not (e.get('fixed') or e.get('retired') or against_guide(e))]
    return sorted(rows, key=lambda kv: (order[kv[1]['strength']], min(p.get('luck') or 1 for p in kv[1]['platforms']), kv[0]))


def for_the_owner(found):
    """Findings that go against something the owner asked for. Only the owner can act on them."""
    return [(k, e) for k, e in found['questions'].items() if not e.get('retired') and not e.get('fixed') and against_guide(e)]


def evidence(entry):
    """The clearest platform's numbers."""
    side = entry['side']
    part = min((p for p in entry['platforms'] if p['grade'] in ('clear', 'likely')), key=lambda p: p.get('luck') or 1)
    win, lose = ('yes', 'no') if side == 'yes' else ('no', 'yes')
    won = part['won'] if side == 'yes' else part['pairs'] - part['won']
    return (f"{LABELS[part['platform']]}, {part['label']}: {num(part[win + '_median'], part['unit'])} against "
            f"{num(part[lose + '_median'], part['unit'])}, won {of(won, part['pairs'])} same-day comparisons over {days(part['days'])}")


def to_test(found, limit=3):
    """The questions where a few more films teach the most: hints first, then open ones, then those without films."""
    worth = {'hint': 0, 'mixed': 1, 'open': 2, 'too little data': 3, 'fair': 4}
    rows = []
    for k, e in found['questions'].items():
        if e.get('fixed') or e.get('retired') or e['strength'] not in worth:
            continue
        main = max(e['platforms'], key=lambda p: p.get('pairs') or 0)
        side = 'yes' if len(main['yes']) <= len(main['no']) else 'no'
        if e.get('guide') and side != e['guide']:
            side = e['guide']
        rows.append((worth[e['strength']], main.get('luck') or 1, k, e, side, main))
    return [r[2:] for r in sorted(rows, key=lambda r: r[:3])[:limit]]


def brief(place, found, saved, freshness):
    """One page a fresh agent can take in at once."""
    mix = learn.settings()['mix']
    advice, standing = guidance(found), found['standing']
    good = [n for n, s in standing.items() if s['on'] == 3 and s['weakest'] >= WORKS]
    resting = [n for n in good if n in used_up(saved)]
    everywhere = ([n for n in good if n not in resting] or good)[:3]
    partly = sorted((n for n, s in standing.items() if n not in {*everywhere, *used_up(saved)} and s['on'] >= 2 and max(s['platforms'].values()) >= SHINES),
                    key=lambda n: -standing[n]['average'])[:3]
    weakest = [n for _, n in sorted((s['average'], n) for n, s in standing.items() if s['on'] >= 2)][:3]
    kinds = families(found, saved)
    out = ['# Brief for the next batch', '',
           f"{when(found['checked']):%A, %B %-d, %Y}. {freshness} {len(found['films'])} films are compared. These are tendencies from few films. "
           '[WRITING.md](/workspace/archive/python-corner/corner/WRITING.md) decides what The Corner is.', '', '## What seems to work', '']
    out += [f"- {e['if_' + e['side']]} *{capital(SAY[e['strength']])}. {evidence(e)}.*" for k, e in advice[:4]]
    if not advice:
        out.append('- Nothing is certain enough yet to call it advice.')
    if found['rewards']:
        r = found['rewards'][0]
        out.append(f"- What to aim for: {r['label']} on {LABELS[r['platform']]}. The film that did better at it also got more views in {of(r['won'], r['pairs'])} comparisons.")
    kind = [f'{f} ({a:.0%})' for f, _, a, _ in kinds if a >= 0.5][:3]
    if kind:
        out.append(f'- Story types that usually beat their neighbours: {listed(kind)}.')
    out += ['', '## What seems to hold films back', '']
    if advice:
        out.append('- The other side of the same evidence: ' + '; '.join(e['no_is' if e['side'] == 'yes' else 'yes_is'] for _, e in advice[:4]) + '.')
    bad = [f'{f} ({a:.0%})' for f, _, a, _ in reversed(kinds) if a < TRAILS][:2]
    if bad:
        out.append(f'- Story types that usually trail: {listed(bad)}.')
    if weakest:
        out.append(f'- Weakest for their days: {listed(named(saved, n) for n in weakest)}.')
    out += ['', f"## Repeat, about {mix['proven']}% of episodes", '', 'These worked on all three platforms. Repeat the quality, never the premise.', '']
    for n in everywhere:
        t = told(saved, n)
        out.append(f"- {named(saved, n)}. {t.get('premise', '')} Story type: {t.get('family', '—')}. Opening: {t.get('hook', '—')}.")
    if not everywhere:
        out.append('- No film has worked on all three platforms yet. Use the strongest ones under Vary.')
    if resting and not set(resting) & set(everywhere):
        out.append(f'- Left out this time, because recent episodes already built on them twice: {listed(named(saved, n) for n in resting[:3])}.')
    out += ['', f"## Vary, about {mix['variation']}%", '', 'These worked on some platforms. Keep what is good about them, tell a new story, and change one thing on purpose.', '']
    for n in partly:
        s, t = standing[n]['platforms'], told(saved, n)
        high = listed(LABELS[p] for p in PLATFORMS if s.get(p, 0) >= SHINES)
        low = listed(LABELS[p] for p in PLATFORMS if p in s and s[p] < WORKS)
        out.append(f"- {named(saved, n)}, strong on {high}{', weak on ' + low if low else ''}. {t.get('premise', '')} Story type: {t.get('family', '—')}.")
    if not partly:
        out.append('- Nothing stands out. Take a story type from Repeat into a new world.')
    out += ['', f"## Experiment, about {mix['experiment']}%", '', f'The last {len(recent_films(saved, LONGER))} films hardly touched these.', '']
    for field, v, count, about in hardly_tried(saved)[:4]:
        out.append(f"- {capital(FIELDS[field])} \"{v}\". {about} {'Not used once.' if not count else 'Used once.'}")
    out += ['', '## Give it a rest', '']
    last, strong = len(recent_films(saved, RECENT)), {f for f, _, a, _ in kinds if a >= 0.5}
    for field, v, count in worn_out(saved)[:3]:
        out.append(f"- {capital(FIELDS[field])} \"{v}\": {count} of the last {last} films."
                   + (' It works, so use it once more at most.' if field == 'family' and v in strong else ''))
    stories = [recent_story(saved, n) for n in reversed(recent_films(saved, RECENT))]
    if stories:
        out.append('- Stories already told lately: ' + '. '.join(stories) + '.')
    out += ['', '## Worth testing next', '']
    for k, e, side, main in to_test(found):
        out.append(f"- `{k}` {e['ask']} {capital(SAY[e['strength']])} so far, with {len(main['yes'])} films against {len(main['no'])}. "
                   f"To test it, side \"{side}\": {e['try_' + side]}" + ('' if e.get('guide') else f" Side \"{'no' if side == 'yes' else 'yes'}\": {e['try_no' if side == 'yes' else 'try_yes']}"))
    return trim('\n'.join(out) + '\n')


def trim(text, limit=BRIEF_WORDS):
    """A last safety net. Whatever the archive grows to, the longest lines lose their tail before any section goes."""
    lines = text.split('\n')
    while sum(len(x.split()) for x in lines) > limit:
        longest = max(range(len(lines)), key=lambda i: len(lines[i].split()))
        cut = lines[longest].split()
        if len(cut) <= 14:
            break
        lines[longest] = ' '.join(cut[:max(14, len(cut) - 12)]).rstrip(',;:.') + ' …'
    return '\n'.join(lines)


def publish(place, found, saved, freshness):
    write(place, LEARNINGS, learnings(place, found, saved))
    text = brief(place, found, saved, freshness)
    write(place, BRIEF, text)
    return text


def latest(place):
    return read_json(place.learning / learn.FILE)
