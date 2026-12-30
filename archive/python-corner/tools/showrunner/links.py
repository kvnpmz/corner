"""Decide which post on each platform shows which episode, and say how sure that is."""
import functools
import math
import re
from collections import Counter, defaultdict
from datetime import timedelta

import films
import records
from posts import LABELS, PLATFORMS, published_at
from store import Problem, read_json, when, write_json

FILE = 'links.json'
STATES = {
    'confirmed': 'confirmed by the owner',
    'judged': 'an agent compared the caption with the film',
    'matched': 'length, time and words agree and nothing else fits',
    'uncertain': 'only a guess, so it is left out of every comparison',
}
SHOWN = {'youtube': 1, 'tiktok': 0}
"""YouTube shows one second more than the whole seconds of a film. TikTok shows the whole seconds."""
EARLY = timedelta(hours=6)
CLOSE = timedelta(hours=13)
COMMON = set('''a an and are as at be by can do does during for from gets getting goes going has have her him his how in
    into is it its man marv men not of off on one or out own she so that the their them there they this to together two
    until was way what when where while who why will with woman you your gus agent agents after before about'''.split())


@functools.lru_cache(maxsize=50_000)
def stems(text):
    found = set()
    for word in re.findall(r"[a-z]{3,}", text.casefold().replace("'s", '')):
        if word not in COMMON:
            found.add(re.sub(r'(ing|ions?|ers?|ed|es|s|e|y|al)$', '', word) if len(word) > 4 else word)
    return found


def film_facts(place, part):
    """What matching needs to know about one film. The story counts more than single words of dialogue."""
    src = films.sources(place, part)
    card = films.card(src)
    record = records.load(place, part) or {}
    told = record.get('described') or {}
    story = [films.title(src), card.get('Story', ''), told.get('caption', ''), told.get('premise', ''),
             told.get('setting', ''), told.get('opening_picture', ''), told.get('escalation', ''), told.get('conflict', '')]
    said = ' '.join(r['text'] for r in films.lines(src)) + ' ' + ' '.join(card.get(k, '') for k in ('Ending', 'Setting', 'Objects'))
    story = stems(' '.join(story))
    return dict(part=part, seconds=films.seconds(src), finished=films.finished(src), story=story, said=stems(said) - story)


def decisions(place):
    """Saved decisions about single posts. The owner's come first, then an agent's."""
    return read_json(place.learning / FILE, {'confirmed': {}, 'judged': {}, 'rejected': {}})


def _alike(a, b):
    """How much two captions have in common, from 0 to 1."""
    if a['caption'].casefold().split() == b['caption'].casefold().split() and a['caption']:
        return 1.0
    x, y = stems(a['caption']), stems(b['caption'])
    return len(x & y) / len(x | y) if x and y else 0.0


def _apart(a, b):
    gap = abs(published_at(a) - published_at(b))
    return gap if a['exact_time'] and b['exact_time'] else max(timedelta(0), gap - timedelta(hours=12))


def uploads(posts, lengths):
    """Group the posts that went up as one film on several platforms, by caption, time and length."""
    groups = []
    for site in ('tiktok', 'youtube', 'instagram'):
        for post in sorted((p for p in posts if p['platform'] == site), key=lambda p: (p['published'], p['id'])):
            whole = post.get('shown_seconds', 0) - SHOWN[site] if site in SHOWN else None
            if whole is not None and whole not in lengths:
                continue
            best = None
            for group in groups:
                if site in group['posts'] or (whole is not None and group['whole'] is not None and group['whole'] != whole):
                    continue
                gap = min(_apart(post, other) for other in group['posts'].values())
                if gap > CLOSE:
                    continue
                like = max(_alike(post, other) for other in group['posts'].values())
                if like >= 0.5 and (best is None or (like, -gap) > best[0]):
                    best = ((like, -gap), group)
            if best:
                best[1]['posts'][site] = post
            else:
                groups.append(dict(posts={site: post}, whole=whole))
    return groups


def _ready(group):
    """Work out once what every film is compared with: the posting time and the words of the captions."""
    exact = [published_at(p) for p in group['posts'].values() if p['exact_time']]
    group['posted'] = min(exact or [published_at(p) + timedelta(hours=12) for p in group['posts'].values()])
    group['words'] = set().union(*(stems(p['caption']) for p in group['posts'].values()))
    return group


def _score(film, group, weight):
    """How well one film fits one upload, with the reasons. None means it cannot be that film."""
    posted = group['posted']
    if posted < film['finished'] - EARLY:
        return None
    why, score = [], 0.0
    if group['whole'] is not None:
        if group['whole'] != math.floor(film['seconds'] + 1e-6):
            return None
        score += 3
        why.append(f"same length, {group['whole']} s")
    wait = max(timedelta(0), posted - film['finished'])
    score += 2 if wait <= timedelta(days=2) else 0 if wait <= timedelta(days=8) else -3
    why.append(f'posted {wait.total_seconds() / 3600:.0f} h after the film was finished')
    told, said = group['words'] & film['story'], group['words'] & film['said']
    words = min(8.0, sum(weight[w] for w in told) + 0.3 * sum(weight[w] for w in said))
    if told or said:
        why.append('shares ' + ', '.join(sorted(told, key=lambda w: (-weight[w], w))[:4] or sorted(said)[:3]))
    return dict(score=score + words, words=words, why=why)


def _assign(table):
    """Give each film at most one upload so that the total fits best. Then measure how clear each choice is."""
    chosen, used = {}, {}
    for (f, g), s in sorted(table.items(), key=lambda kv: (-kv[1]['score'], kv[0])):
        if f not in chosen and g not in used and s['score'] > 0:
            chosen[f], used[g] = g, f
    value = lambda f, g: table[f, g]['score'] if (f, g) in table else -99.0
    improved = True
    while improved:
        improved = False
        for a in sorted(chosen):
            for b in sorted(chosen):
                if a < b and value(a, chosen[b]) + value(b, chosen[a]) > value(a, chosen[a]) + value(b, chosen[b]) + 1e-9:
                    chosen[a], chosen[b] = chosen[b], chosen[a]
                    improved = True
    owner = {g: f for f, g in chosen.items()}
    leads = {}
    for f, g in chosen.items():
        mine, rivals = value(f, g), [0.0]
        for (other_f, other_g), s in table.items():
            if other_f == f and other_g != g:
                holder = owner.get(other_g)
                rivals.append(s['score'] if holder is None else s['score'] + value(holder, g) - value(holder, other_g))
            elif other_g == g and other_f != f and other_f not in chosen:
                rivals.append(s['score'])
        leads[f] = mine - max(rivals)
    return chosen, leads


def match(place, posts, parts=None):
    """Assign posts to episodes. Saved decisions first, then the best overall fit."""
    facts = {n: film_facts(place, n) for n in (parts if parts is not None else films.parts(place))}
    facts = {n: f for n, f in facts.items() if f['finished'] and f['seconds']}
    counts = Counter(w for f in facts.values() for w in f['story'] | f['said'])
    weight = defaultdict(float, {w: math.log((len(facts) + 1) / c) for w, c in counts.items()})
    saved = decisions(place)
    result, taken = {n: {} for n in facts}, set()
    for kind in ('confirmed', 'judged'):
        for n, sites in saved[kind].items():
            for site, entry in sites.items():
                if site not in result.setdefault(int(n), {}) and (site, entry['id']) not in taken:
                    taken.add((site, entry['id']))
                    result[int(n)][site] = dict(id=entry['id'], state=kind, why=[entry['why']],
                                                other_edit=bool(entry.get('other_edit')))
    refused = {(int(n), site, i) for n, sites in saved['rejected'].items() for site, ids in sites.items() for i in ids}
    lengths = {math.floor(f['seconds'] + 1e-6) for f in facts.values()}
    for step in ('whole', 'single'):
        free = [p for key, p in posts.items() if key not in taken]
        groups = uploads(free, lengths) if step == 'whole' else [
            dict(posts={p['platform']: p}, whole=(p.get('shown_seconds', 0) - SHOWN[p['platform']]) if p['platform'] in SHOWN else None)
            for p in free if p['platform'] not in SHOWN or p.get('shown_seconds', 0) - SHOWN[p['platform']] in lengths]
        table = {}
        groups = [_ready(g) for g in groups]
        for n, film in facts.items():
            for i, group in enumerate(groups):
                if any(s in result[n] or (n, s, p['id']) in refused for s, p in group['posts'].items()):
                    continue
                fit = _score(film, group, weight)
                if fit and (group['whole'] is not None or fit['words'] > 2):
                    table[n, i] = _near_siblings(fit, group, result[n], posts) if step == 'single' else fit
        chosen, leads = _assign(table)
        for n, i in chosen.items():
            fit, group = table[n, i], groups[i]
            enough = 5 if group['whole'] is not None else 8
            sure = fit['score'] >= enough and leads[n] >= 3
            if not sure and len(group['posts']) == 1 and group['whole'] is None and fit['score'] < 5:
                continue
            for site, post in group['posts'].items():
                taken.add((site, post['id']))
                result[n][site] = dict(id=post['id'], state='matched' if sure else 'uncertain', why=fit['why'],
                                       score=round(fit['score'], 1), lead=round(leads[n], 1), other_edit=False)
    return result


def _near_siblings(fit, group, slots, posts):
    """A leftover post gains if it went up together with this film's posts elsewhere."""
    (post,) = group['posts'].values()
    others = [posts[s, x['id']] for s, x in slots.items() if x['state'] != 'uncertain' and (s, x['id']) in posts]
    if any(_apart(post, o) <= timedelta(hours=1) and o['exact_time'] and post['exact_time'] for o in others):
        return dict(fit, score=fit['score'] + 2, why=fit['why'] + ['posted within an hour of its other posts'])
    return fit


def decide(place, posts, part, site, ident, why, kind='confirmed', other_edit=False):
    """Remember for good that this post shows this episode."""
    if site not in PLATFORMS:
        raise Problem(f'Unknown platform {site}. Use one of {", ".join(PLATFORMS)}.')
    if (site, ident) not in posts:
        raise Problem(f'No {LABELS[site]} post {ident} in any saved capture. Copy the ID from the end of its address.')
    if part not in films.parts(place):
        raise Problem(f'Part {part} is not a finished film.')
    saved = decisions(place)
    if kind == 'judged':
        settled = saved['confirmed'].get(str(part), {}).get(site)
        other = next((n for n, s in saved['confirmed'].items() if s.get(site, {}).get('id') == ident and n != str(part)), None)
        if settled or other or ident in saved['rejected'].get(str(part), {}).get(site, []):
            raise Problem('The owner has already decided about this. Only the owner can change it.')
    for group in ('confirmed', 'judged'):
        for n, sites in saved[group].items():
            if sites.get(site, {}).get('id') == ident or (n == str(part) and site in sites):
                del sites[site]
    saved[kind].setdefault(str(part), {})[site] = dict(id=ident, why=why, date=place.now().date().isoformat(),
                                                       **({'other_edit': True} if other_edit else {}))
    refused = saved['rejected'].get(str(part), {}).get(site, [])
    if ident in refused:
        refused.remove(ident)
    write_json(place, FILE, saved)


def reject(place, part, site, ident):
    """Remember for good that this post does not show this episode."""
    if site not in PLATFORMS:
        raise Problem(f'Unknown platform {site}. Use one of {", ".join(PLATFORMS)}.')
    saved = decisions(place)
    slot = saved['rejected'].setdefault(str(part), {}).setdefault(site, [])
    if ident not in slot:
        slot.append(ident)
    for group in ('confirmed', 'judged'):
        if saved[group].get(str(part), {}).get(site, {}).get('id') == ident:
            del saved[group][str(part)][site]
    write_json(place, FILE, saved)


def posted_time(post, siblings):
    """The posting time and whether it is exact. YouTube gives only a day, so a post of the same film lends its hour."""
    if post['exact_time']:
        return when(post['published']), True
    noon = published_at(post)
    close = [published_at(s) for s in siblings if s['exact_time'] and abs(published_at(s) - noon) < timedelta(hours=38)]
    if close:
        return min(close, key=lambda t: abs(t - noon)), False
    return noon, False
