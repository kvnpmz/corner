"""Compare films fairly, judge every open question by the same rules, and keep what was learned."""
import itertools
import json
import math
import os
import random
import re
import tomllib
from collections import defaultdict
from pathlib import Path
from statistics import median

import records
import results
from posts import LABELS, PLATFORMS
from results import MEASURES
from store import HERE, Problem, read_json, text_sha, write_json

FILE = 'findings.json'
EXTRA = 'questions.json'
STRENGTHS = {
    'strong': 'fair, and at least 3 films made on purpose to test it point the same way',
    'fair': 'the same side wins on several posting days, with and without the best film, and luck is an unlikely reason',
    'hint': 'one side wins more often than chance would suggest, but it could still be luck',
    'mixed': 'the platforms point in different directions',
    'no difference': 'both sides do about equally well',
    'open': 'there are enough films, but no clear answer yet',
    'too little data': 'too few comparable films',
}
KEPT = ('yes_is', 'no_is', 'expect', 'caution', 'if_yes', 'if_no', 'try_yes', 'try_no', 'guide', 'guide_says', 'fixed')
"""What a verdict carries over from its question, so the pages need nothing else."""

CONDITION = re.compile(r'^\s*([a-z_0-9]+)\s*(<=|>=|!=|<|>|=)\s*(.+?)\s*$')
LENGTH_BOUND = ('viewed', 'completion', 'watch')


def settings():
    """The owner's knobs. Tests bring their own file."""
    with Path(os.environ.get('SHOWRUNNER_SETTINGS') or HERE / 'settings.toml').open('rb') as f:
        return tomllib.load(f)


def questions(place):
    """The questions that come with the tool, and those added since."""
    with (HERE / 'questions.toml').open('rb') as f:
        known = tomllib.load(f)
    for key, entry in read_json(place.learning / EXTRA, {}).items():
        known.setdefault(key, dict(entry, added=entry.get('added', '')))
    return known


def check(facts, condition):
    """Whether a film meets a condition such as "goon_first <= 10 and stakes = high". None if that is unknown."""
    outcome = True
    for piece in re.split(r'\s+and\s+', condition):
        m = CONDITION.match(piece)
        if not m:
            raise Problem(f'Cannot read "{piece}". Write it like: goon_first <= 10')
        field, op, wanted = m.groups()
        have = facts.get(field)
        if have is None:
            return None
        if op in ('=', '!='):
            options = [w.strip().casefold() for w in wanted.split(',')]
            text = {True: 'yes', False: 'no'}.get(have, str(have)) if isinstance(have, bool) else str(have)
            good = (text.casefold() in options) == (op == '=')
        else:
            if isinstance(have, str):
                raise Problem(f'"{field}" holds words. Compare it with = or !=.')
            limit = float(wanted)
            good = {'<=': have <= limit, '>=': have >= limit, '<': have < limit, '>': have > limit}[op]
        outcome = outcome and good
    return outcome


def split(facts, question):
    """The films on each side of a question. Without a second condition, the other side is every film known to miss the first."""
    yes = [n for n, f in facts.items() if check(f, question['yes'])]
    no = [n for n, f in facts.items() if n not in yes and (check(f, question['no']) if question['no'] else check(f, question['yes']) is False)]
    return yes, no


def _wins(entries, days, yes, no):
    """Same-day comparisons: how many there are and how many the yes side won. A tie counts half."""
    pairs = won = 0.0
    gaps = []
    for a, b in itertools.product(yes, no):
        if a in entries and b in entries and days[a] == days[b] and results.fair(entries[a], entries[b]):
            pairs += 1
            gap = entries[a]['value'] - entries[b]['value']
            won += 1 if gap > 0 else 0.5 if gap == 0 else 0
            gaps.append(gap)
    return pairs, won, gaps


def _luck(entries, days, yes, no, won, pairs, tries):
    """How often shuffling the films within each posting day looks at least this lopsided. Same input, same answer."""
    groups = defaultdict(list)
    for n in sorted({*yes, *no}):
        if n in entries:
            groups[days[n]].append(n)
    counts = {d: sum(n in yes for n in group) for d, group in groups.items()}
    mixed = {d: g for d, g in groups.items() if 0 < counts[d] < len(g)}
    if not mixed or not pairs:
        return 1.0
    spread = math.sqrt(sum(counts[d] * (len(g) - counts[d]) * (len(g) + 1) / 12 for d, g in mixed.items()))
    rough = math.erfc(abs(won - pairs / 2) / spread / math.sqrt(2))
    if pairs > 300 or rough > 0.4:
        return rough
    table = {}
    for group in mixed.values():
        for a, b in itertools.permutations(group, 2):
            if results.fair(entries[a], entries[b]):
                gap = entries[a]['value'] - entries[b]['value']
                table[a, b] = 1 if gap > 0 else 0.5 if gap == 0 else 0
    dice = random.Random(int(text_sha(json.dumps(sorted(map(str, table.items()))))[:12], 16))
    target, extreme = abs(won / pairs - 0.5) - 1e-9, 0
    for _ in range(tries):
        p = w = 0.0
        for d, group in mixed.items():
            chosen = set(dice.sample(group, counts[d]))
            for a in chosen:
                for b in group:
                    if b not in chosen and (a, b) in table:
                        p += 1
                        w += table[a, b]
        extreme += p == 0 or abs(w / p - 0.5) >= target
    return (extreme + 1) / (tries + 1)


def compare(table, facts, yes, no, site, measure, quick=False):
    """One measure on one platform, for two groups of films."""
    figure, label, unit, enough = MEASURES[measure]['on'][site]
    entries = {n: v for n in [*yes, *no] if n in table and (v := results.value(table[n], site, figure, enough))}
    a, b = [n for n in yes if n in entries], [n for n in no if n in entries]
    result = dict(platform=site, label=label, unit=unit, yes=sorted(a), no=sorted(b))
    if not a or not b:
        return dict(result, grade='too little data')
    days = results.together(entries)
    pairs, won, gaps = _wins(entries, days, a, b)
    middle = lambda group: round(median(entries[n]['value'] for n in group), 2)
    result.update(yes_median=middle(a), no_median=middle(b), pairs=int(pairs), won=won,
                  days=len({days[n] for n in a} & {days[n] for n in b}),
                  ages=[round(min(e['age'] for e in entries.values())), round(max(e['age'] for e in entries.values()))])
    if pairs:
        result.update(share=round(won / pairs, 2), gap=round(median(gaps), 2))
        best = max(entries, key=lambda n: entries[n]['value'])
        p2, w2, _ = _wins(entries, days, [n for n in a if n != best], [n for n in b if n != best])
        result.update(best=best, share_without_best=round(w2 / p2, 2) if p2 else None)
        if pairs >= 6:
            result['luck'] = round(_luck(entries, days, a, b, won, pairs, 400 if quick else 4000), 4)
    if figure in LENGTH_BOUND:
        lengths = [median(facts[n]['seconds'] for n in g if 'seconds' in facts[n]) for g in (a, b)]
        result['length_gap'] = round(lengths[0] - lengths[1], 1)
    result['against'] = _counter(entries, days, a, b, result)
    result['grade'] = grade(result)
    return result


def _counter(entries, days, yes, no, result):
    """The films that speak loudest against the side that won."""
    if not result.get('pairs') or result['share'] == 0.5:
        return []
    winners, losers = (yes, no) if result['share'] > 0.5 else (no, yes)
    rank = {}
    for group, sign in ((winners, -1), (losers, 1)):
        for n in group:
            rivals = losers if group is winners else winners
            same = [entries[n]['value'] - entries[m]['value'] for m in rivals if days[m] == days[n]]
            if same and sign * median(same) > 0:
                rank[n] = abs(median(same))
    return sorted(sorted(rank, key=lambda n: -rank[n])[:4])


def grade(r):
    """The same rule for every comparison, so nobody has to feel how strong something is."""
    if len(r['yes']) < 3 or len(r['no']) < 3 or r.get('pairs', 0) < 6:
        return 'too little data'
    margin = abs(r['share'] - 0.5)
    left = r.get('share_without_best')
    holds = left is not None and (left - 0.5) * (r['share'] - 0.5) > 0 and abs(left - 0.5) >= 0.1
    even = abs(r.get('length_gap', 0)) <= 4
    if r['luck'] <= 0.05 and margin >= 0.2 and r['days'] >= 3 and min(len(r['yes']), len(r['no'])) >= 5 and holds and even:
        return 'clear'
    if r['luck'] <= 0.15 and margin >= 0.15 and holds:
        return 'likely'
    if margin < 0.1:
        return 'no difference'
    return 'open'


def planned_tests(saved, question_key):
    """Films that were made to test this question, and whether the finished film really does what was planned."""
    found = []
    for n, record in saved.items():
        test = (record.get('intended') or {}).get('test')
        if test and test['question'] == question_key:
            found.append((n, test['side']))
    return found


def judge(place, table, saved, key, question, only=None):
    """Answer one question from all platforms together."""
    facts = {n: f for n, r in saved.items() if (f := records.traits(r)) and (only is None or n in only)}
    yes, no = split(facts, question)
    parts = [compare(table, facts, yes, no, site, question['measure']) for site in PLATFORMS
             if site in MEASURES[question['measure']]['on']]
    sides = {('yes' if p['share'] > 0.5 else 'no') for p in parts if p['grade'] in ('clear', 'likely')}
    grades = [p['grade'] for p in parts]
    tests = [dict(part=n, side=side, delivered=check(facts.get(n, {}), question[side])) for n, side in planned_tests(saved, key)]
    kept = [t for t in tests if t['delivered']]
    counted = set(yes) | set(no)
    side = sides.pop() if len(sides) == 1 else None
    if side is None and grades and any(g in ('clear', 'likely') for g in grades):
        strength = 'mixed'
    elif side:
        leaning = [p for p in parts if p.get('share') is not None and p['grade'] != 'too little data']
        disagree = any((p['share'] > 0.5) != (side == 'yes') and abs(p['share'] - 0.5) >= 0.15 for p in leaning)
        backed = sum(g in ('clear', 'likely') for g in grades) >= 2 or any(p['grade'] == 'clear' and p['luck'] <= 0.01 for p in parts)
        strength = 'mixed' if disagree else 'fair' if 'clear' in grades and backed else 'hint'
        if strength == 'fair' and _tests_agree(table, facts, kept, question, side):
            strength = 'strong'
    elif all(g == 'too little data' for g in grades):
        strength = 'too little data'
    elif 'open' in grades:
        strength = 'open'
    else:
        strength = 'no difference'
    return dict(ask=question['ask'], measure=question['measure'], strength=strength, side=side, platforms=parts,
                films=len(counted), tests=tests, **{k: question[k] for k in KEPT if k in question})


def _tests_agree(table, facts, kept, question, side):
    """At least 3 films made for the test have to point the same way, against each other or against the ordinary films."""
    if len(kept) < 3:
        return False
    made = {t['part'] for t in kept}
    yes, no = ([n for n in group if n in made] or group for group in split(facts, question))
    for site in MEASURES[question['measure']]['on']:
        r = compare(table, facts, yes, no, site, question['measure'], quick=True)
        if r.get('pairs', 0) >= 6 and (r['share'] > 0.5) == (side == 'yes') and abs(r['share'] - 0.5) >= 0.15:
            return True
    return False


def scope(table, saved, first):
    """The films that can be compared: new enough in format, measured and posted."""
    return {n for n in saved if n >= first and any(p['state'] != 'uncertain' for p in table.get(n, {}).values())}


def standing(table, only):
    """How well each film did against its neighbours on every platform, from 0 to 1. The weakest platform counts most."""
    figures = {'youtube': [('stayed', 100), ('viewed', 100), ('views', 0)], 'tiktok': [('completion', 100), ('views', results.SHOWN_AT_ALL)],
               'instagram': [('views', 0), ('share_rate', 300)]}
    marks = defaultdict(lambda: defaultdict(list))
    for site, wanted in figures.items():
        for figure, enough in wanted:
            entries = {n: v for n in only if (v := results.value(table[n], site, figure, enough))}
            days = results.together(entries)
            for n, e in entries.items():
                near = [m for m in entries if m != n and days[m] == days[n]]
                if len(near) < 3:
                    near = sorted((m for m in entries if m != n), key=lambda m: abs(entries[m]['published'] - e['published']))[:6]
                if near:
                    beaten = sum(1 if e['value'] > entries[m]['value'] else 0.5 if e['value'] == entries[m]['value'] else 0 for m in near)
                    marks[n][site].append(beaten / len(near))
    result = {}
    for n, sites in marks.items():
        each = {s: round(sum(v) / len(v), 2) for s, v in sites.items()}
        result[n] = dict(platforms=each, weakest=min(each.values()), average=round(sum(each.values()) / len(each), 2), on=len(each))
    return dict(sorted(result.items(), key=lambda kv: (-(kv[1]['on'] == 3), -kv[1]['weakest'], -kv[1]['average'], kv[0])))


def rewards(table, only):
    """Which early signs go together with more views, in same-day comparisons of single films."""
    found = []
    for site, figure, label in (('youtube', 'stayed', 'the share of people who stay'), ('youtube', 'viewed', 'the average percentage viewed'),
                                ('tiktok', 'completion', 'the share who watch the full video'),
                                ('instagram', 'share_rate', 'shares per 1,000 plays'), ('instagram', 'save_rate', 'saves per 1,000 plays')):
        sign = {n: v for n in only if (v := results.value(table[n], site, figure, 100))}
        seen = {n: v for n in sign if (v := results.value(table[n], site, 'views', 100))}
        days = results.together(seen)
        pairs = won = 0
        for a, b in itertools.combinations(sorted(seen), 2):
            if days[a] == days[b]:
                pairs += 1
                both = (sign[a]['value'] - sign[b]['value']) * (seen[a]['value'] - seen[b]['value'])
                won += 1 if both > 0 else 0.5 if both == 0 else 0
        if pairs >= 6:
            found.append(dict(platform=site, label=label, won=won, pairs=pairs))
    return found


def leads(place, table, saved, only, measures=('stay', 'finish', 'share', 'follow'), everything=False):
    """Look through every described trait for patterns nobody asked about yet. These are ideas for tests, not findings."""
    facts = {n: f for n, r in saved.items() if n in only and (f := records.traits(r))}
    _, words = records.vocabulary()
    options = [(f'{field} = {v}', f'{field} != {v}') for field, about in words.items() for v in about['values']]
    for field in ('premise_clear_at', 'words', 'shot_seconds', 'turns', 'cuts_first_5s', 'longest_pause', 'quiet_ending', 'marv_share'):
        have = [f[field] for f in facts.values() if field in f]
        if len(have) >= 8:
            cut = round(median(have), 1)
            options.append((f'{field} <= {cut}', f'{field} > {cut}'))
    asked = {q['yes'] for q in questions(place).values()} | {q['no'] for q in questions(place).values()}
    found = []
    for yes_text, no_text in options:
        if not everything and (yes_text in asked or no_text in asked):
            continue
        yes, no = split(facts, dict(yes=yes_text, no=no_text))
        if len(yes) < 3 or len(no) < 3:
            continue
        for measure in measures:
            for site in MEASURES[measure]['on']:
                r = compare(table, facts, yes, no, site, measure, quick=True)
                if r['grade'] in ('clear', 'likely'):
                    found.append(dict(trait=yes_text, better=r['share'] > 0.5, **{k: r[k] for k in (
                        'platform', 'label', 'unit', 'yes_median', 'no_median', 'pairs', 'won', 'luck', 'days')}, measure=measure, films=len(r['yes'])))
    looked = len(options) * sum(len(MEASURES[m]['on']) for m in measures)
    found.sort(key=lambda r: (r['luck'], -abs(r['won'] / r['pairs'] - 0.5)))
    return found if everything else found[:8], looked


def update(place, data, keep=True):
    """Judge every question again. Old verdicts stay in the history, so a finding can weaken in plain sight."""
    saved = records.everything(place)
    only = scope(data['table'], saved, settings()['compare_from_part'])
    old = read_json(place.learning / FILE, {'questions': {}})
    today = place.now().date().isoformat()
    fresh = {}
    for key, question in questions(place).items():
        verdict = judge(place, data['table'], saved, key, question, only)
        history = old['questions'].get(key, {}).get('history', [])
        short = dict(date=today, strength=verdict['strength'], side=verdict['side'], films=verdict['films'],
                     numbers={p['platform']: [p.get('yes_median'), p.get('no_median'), p.get('won'), p.get('pairs')]
                              for p in verdict['platforms'] if p.get('pairs')})
        if history and history[-1]['date'] == today:
            history = history[:-1]
        if not history or {k: v for k, v in history[-1].items() if k != 'date'} != {k: v for k, v in short.items() if k != 'date'}:
            history = history + [short]
        fresh[key] = dict(verdict, last_checked=today, history=history[:1] + history[1:][-40:])
    for key, entry in old['questions'].items():
        fresh.setdefault(key, dict(entry, retired=True))
    ideas, looked = leads(place, data['table'], saved, only)
    result = dict(checked=place.now().isoformat(), films=sorted(only), questions=fresh, leads=ideas, looked_at=looked,
                  standing=standing(data['table'], only), rewards=rewards(data['table'], only),
                  captures=[dict(platform=c['platform'], name=c['name'], observed=c['observed'].isoformat(), through=c['through'])
                            for c in data['captures']])
    if keep:
        result['moved'] = records.remember_posts(place, saved, data['table'], data['posts'])
        write_json(place, FILE, result)
    return result, saved


def add_question(place, key, entry):
    """Write down a new question before its films exist."""
    if not re.fullmatch(r'[a-z][a-z0-9-]{2,30}', key):
        raise Problem('Give the question a short name such as cold-open, in small letters.')
    if key in questions(place):
        raise Problem(f'There is already a question called {key}.')
    for field in ('ask', 'yes', 'no', 'yes_is', 'no_is', 'measure', 'try_yes', 'try_no', 'if_yes', 'if_no'):
        if not entry.get(field):
            raise Problem(f'The question needs "{field}".')
    if entry['measure'] not in MEASURES:
        raise Problem(f'Unknown measure {entry["measure"]}. Use one of {", ".join(MEASURES)}.')
    known = known_traits(place)
    for side in ('yes', 'no'):
        for piece in re.split(r'\s+and\s+', entry[side]):
            m = CONDITION.match(piece)
            if not m or m[1] not in known:
                raise Problem(f'"{piece}" does not name anything the records know. They know: {", ".join(sorted(known))}.')
    extra = read_json(place.learning / EXTRA, {})
    extra[key] = dict(entry, added=place.now().date().isoformat(), expect=entry.get('expect', 'yes'))
    write_json(place, EXTRA, extra)


def known_traits(place):
    return {k for r in records.everything(place).values() for k in records.traits(r)}


def label_of(site):
    return LABELS[site]
