"""Learn from published Corner films and make the next batch. Start with: showrunner status"""
import argparse
import shutil
import sys
from datetime import datetime

import batch as plans
import describe
import films
import fresh
import learn
import links
import pages
import posts as post_data
import records
import results
import runner
import summary
from posts import LABELS, PLATFORMS
from store import Place, Problem, lock, typed, when

FINISHED, TROUBLE, USAGE, STILL_RUNNING = 0, 1, 2, 5


def say(*lines):
    print(typed('\n'.join(str(line) for line in lines)), flush=True)


def study(place, keep=True):
    """Measure films, match posts, judge every question and write both pages."""
    report = records.refresh(place)
    data = results.load(place)
    found, saved = learn.update(place, data, keep)
    now = fresh.state(place, data['captures'])
    pages.publish(place, found, saved, now['text'])
    return report, data, found, saved, now


def missing(place, now, undescribed, gaps):
    """What a batch would still profit from, with the command that gets it."""
    lines = [now['text'], *gaps]
    for site, why in fresh.last_attempt(place).items():
        lines.append(f'The last collection got nothing new from {LABELS[site]}: {why}.')
    if not now['fresh']:
        lines += [f'TO DO: newer numbers. Tell the owner: "{fresh.REQUEST}"',
                  f"       Then run, up to three times: showrunner refresh --wait {learn.settings()['data']['wait_minutes']}"]
    if undescribed:
        lines += [f"TO DO: {fresh.parts(undescribed)} {'has' if len(undescribed) == 1 else 'have'} no description of the finished film yet.",
                  '       Run: showrunner describe --missing']
    return lines


def do_status(place, args):
    if args.batch:
        name = plans.name_of(plans.parse(args.batch))
        if not plans.load(place, name):
            raise Problem(f'There is no batch {name}.')
        return show(place, name)
    data, saved = results.load(place), records.everything(place)
    now = fresh.state(place, data['captures'])
    say('Numbers', *('  ' + x for x in missing(place, now, fresh.undescribed(place, saved), fresh.coverage(place, data['table'], saved))))
    batches = plans.everything(place)
    say('Batches', *(f"  {b['name']}: {runner.standing(place, b['name'])[1]}" for b in batches[-5:]) if batches else ['  none yet'])
    say(f'Pages\n  {place.learning / pages.BRIEF}\n  {place.learning / pages.LEARNINGS}')
    return FINISHED


def do_learn(place, args):
    report, data, found, saved, now = study(place)
    if report['new'] or report['changed']:
        say(f"Measured {fresh.parts(sorted(report['new'] + report['changed']))}.")
    say(*missing(place, now, fresh.undescribed(place, saved), fresh.coverage(place, data['table'], saved) + fresh.moved(found)))
    say(f"Compared {len(found['films'])} films and wrote", f'  {place.learning / pages.LEARNINGS}', f'  {place.learning / pages.BRIEF}')
    return FINISHED


def do_refresh(place, args):
    now = fresh.state(place, post_data.captures(place))
    if now['fresh'] and not args.collect:
        say(now['text'], 'They are new enough. Nothing to do.')
        return FINISHED
    if args.collect:
        code = fresh.collect(place)
        now = fresh.state(place, post_data.captures(place))
        say(now['text'])
        return FINISHED if code == 0 else TROUBLE
    say(now['text'])
    if fresh.can_collect(place):
        say('This is the desktop with the signed-in browser profile. The background collector can run without using the desktop; run: showrunner refresh --collect')
    else:
        say(f'Only the owner can collect new numbers. Tell them: "{fresh.REQUEST}"')
    if args.wait:
        say(f'Waiting up to {args.wait:g} minutes for them.')
        now = fresh.wait(place, args.wait)
        say(now['text'], 'All platforms are new.' if now['fresh'] else 'Time is up. Go on with what is there. The brief says how old it is.')
    return FINISHED if now['fresh'] else STILL_RUNNING


def do_describe(place, args):
    if args.missing:
        records.refresh(place)
        parts = fresh.undescribed(place, records.everything(place))
        if not parts:
            say('Every finished film has a description.')
            return FINISHED
    else:
        parts = plans.parse(' '.join(args.parts))
    done, failed = describe.several(place, parts)
    if done:
        say(f'Described {fresh.parts(done)}.')
    for n, why in failed.items():
        say(f'Part {n}: {why}')
    return TROUBLE if failed else FINISHED


def do_prepare(place, args):
    parts = plans.parse(' '.join(args.parts))
    name = plans.name_of(parts)
    with lock(place, 'prepare'):
        batch, new = plans.prepare(place, parts, args.lanes)
    if new is None:
        say(f'Batch {name} has a fixed plan already.')
        return show(place, name)
    say(*missing(place, new['numbers'], new['undescribed'], new['gaps']))
    if not new['numbers']['fresh'] or new['undescribed']:
        say(f'After that, run showrunner prepare {name} again, so the brief knows about it. If it cannot be done, go on.')
    _, words = records.vocabulary()
    owner = [int(n) for n, m in batch['episodes'].items() if m['start'] != 'free']
    if owner:
        say(f'There is a script or brief for {fresh.parts(owner)} already. It will be made as it is.')
    say('', '-' * 70, new['text'].rstrip(), '-' * 70, '',
        f'The lanes of this batch: {", ".join(batch["lanes"]) or "none"}.', 'Kinds of story for "family":',
        *(f'  {v}: {about}' for v, about in words['family']['values'].items()), 'Places for "place":',
        *(f'  {v}: {about}' for v, about in words['place']['values'].items()),
        f'NEXT: fill in {plans.home(place, name) / plans.PLAN}', f'      then run: showrunner check {name}')
    return FINISHED


def do_check(place, args):
    name = plans.name_of(plans.parse(args.batch))
    with lock(place, 'prepare'):
        batch = plans.check(place, name)
    say(f'The plan of batch {name} is fixed. Each episode has a page for its writer and planner:',
        *(f"  Part {n}: {m['page']}" if m.get('page') else f'  Part {n}: made from the script or brief that is already there' for n, m in batch['episodes'].items()),
        'If the owner wants to see the plan first, show it and stop here.', f'NEXT: showrunner run {name}')
    return FINISHED


def show(place, name):
    batch, word = runner.standing(place, name)
    say(f'Batch {name}: {word}', *('  ' + row for row in runner.rows(place, batch)))
    hint = {'planning': f'fill in {plans.home(place, name) / plans.PLAN}, then showrunner check {name}', 'planned': f'showrunner run {name}. To plan anew with newer numbers: showrunner drop {name}, then prepare again',
            'running': f'showrunner watch {name}', 'interrupted': f'showrunner run {name}, which picks up where it stopped',
            'incomplete': f'showrunner report {name}. To try the stopped episodes again: showrunner run {name}',
            'finished': f'showrunner report {name}'}[word]
    say(f'NEXT: {hint}')
    return {'running': STILL_RUNNING, 'incomplete': TROUBLE, 'interrupted': TROUBLE}.get(word, FINISHED)


def do_run(place, args):
    name = plans.name_of(plans.parse(args.batch))
    with lock(place, 'prepare'):
        _, already = runner.start(place, name)
    say({True: f'Batch {name} was already running.', False: f'Batch {name} works in the background. It goes on if this chat ends.'}[already]
        if runner.standing(place, name)[1] == 'running' else f'Batch {name} has nothing left to do.')
    show(place, name)
    return FINISHED


def do_work(place, args):
    try:
        runner.work(place, args.batch)
    except BlockingIOError:
        say('This batch is already running.')
        return USAGE
    summary.build(place, args.batch)
    return FINISHED


def do_watch(place, args):
    name = plans.name_of(plans.parse(args.batch))
    runner.watch(place, name, args.minutes)
    return show(place, name)


def do_stop(place, args):
    name = plans.name_of(plans.parse(args.batch))
    runner.stop(place, name, args.now)
    say('Stopping the chats now.' if args.now else 'No new chat will start. Those at work may finish.', f'To go on later: showrunner run {name}')
    return FINISHED


def do_drop(place, args):
    name = plans.name_of(plans.parse(args.batch))
    with lock(place, 'prepare'):
        left = runner.drop(place, name)
    say(f'Batch {name} is given up. Its folder is set aside and finished films stay.')
    for kinds, text in ((('free',), 'Free for a new plan: {}.'),
                        (('script', 'brief'), 'A script or brief is already there: {}. It stays, and a new batch makes it as it is. Only the owner decides to throw it away.'),
                        ((None,), 'Production had begun: {}. The number stays taken until the owner decides what happens to that film.')):
        those = [n for n, kind in left.items() if kind in kinds]
        if those:
            say(text.format(fresh.parts(those)))
    return FINISHED


def do_report(place, args):
    say(summary.build(place, plans.name_of(plans.parse(args.batch))))
    return FINISHED


def reading(s):
    """What one reading of a post says, in a line."""
    bits = []
    for key, label, unit in (('views', 'views', ''), ('stayed', 'stayed', '%'), ('viewed', 'viewed', '%'), ('completion', 'full video', '%'),
                             ('watch', 'watched', ' s'), ('share_rate', 'shares per 1,000', ''), ('save_rate', 'saves per 1,000', ''), ('followers', 'followers', '')):
        if s.get(key) is not None:
            bits.append(f'{pages.num(s[key], unit)} {label}')
    return ', '.join(bits)


def do_film(place, args):
    n = args.part
    record = records.load(place, n)
    if not record:
        raise Problem(f'Part {n} has no record. Run showrunner learn first.')
    told, meant, m = record.get('described') or {}, record.get('intended') or {}, record.get('measured') or {}
    say(f"Part {n} • {record['title']}")
    if record.get('film'):
        say(f"  {record['film']['path']}, {m.get('seconds', 0):.1f} s, {record['film']['state']}, description {records.state(record)}")
    if told:
        say(f"  {told['premise']}", '  ' + ', '.join(f'{pages.FIELDS[f]}: {told[f]}' for f in pages.FIELDS if told.get(f)))
        say(f"  clear at {told.get('premise_clear_at', '?')} s, turns at {told.get('turns', [])}, twists: " + ('; '.join(f"{t['at']} s {t['what']}" for t in told.get('twists') or []) or 'none'))
        if told.get('rhyme'):
            say(f"  rhyme: {told['rhyme']}")
    if m.get('opening_line'):
        say(f"  first line at {m['first_word_at']} s, {m['opening_line']['speaker']}: {m['opening_line']['text']}", f"  goon first at {m.get('goon_first', '—')} s, {m['goon_count']} times")
    if meant:
        say(f"  meant to be: {meant.get('lane', '')} {meant.get('family', '')}. {meant.get('direction', '')}")
        if meant.get('test'):
            say(f"  tries out: {meant['test']['asked_for']} Delivered: {summary.delivered(record, meant['test'])}")
    row = results.load(place)['table'].get(n, {})
    for site in PLATFORMS:
        p = row.get(site)
        if not p:
            say(f'  {LABELS[site]}: no post found')
            continue
        say(f"  {LABELS[site]}: {p['caption'][:70]} ({p['id']}, {links.STATES[p['state']]}{', another edit' if p['other_edit'] else ''})",
            f"    posted {when(p['published']):%Y-%m-%d %H:%M}{'' if p['exact_time'] else ', the hour is taken from another platform or assumed'}")
        for name, s in p['at'].items():
            late = p['seen'][-1]['age'] >= results.CHECKPOINTS[name][1]
            say(f"    after {name}{' (roughly, read at ' + str(round(s['age'])) + ' h)' if s['approximate'] else ''}: {reading(s)}" if s
                else f"    after {name}: " + ('missing, nobody collected numbers around that time' if late else 'not that old when it was last read'))
        say(f"    latest, after {p['seen'][-1]['age']:.0f} h: {reading(p['seen'][-1])}")
    return FINISHED


def do_stories(place, args):
    """One line per story, so that nobody has to open old films to find out what has been told."""
    saved = records.everything(place)
    say('Every story so far, newest first.', *(f"{pages.recent_story(saved, n)} ({', '.join(filter(None, (pages.told(saved, n).get(f) for f in ('family', 'place')))) or 'planned'})"
                                               for n in reversed(pages.recent_films(saved, len(saved)))))
    return FINISHED


def do_posts(place, args):
    data, first = results.load(place), learn.settings()['compare_from_part']
    shown, used = 0, {(s, p['id']) for row in data['matches'].values() for s, p in row.items()}
    for n, row in sorted(data['matches'].items(), reverse=True):
        for site, slot in row.items():
            if args.all or slot['state'] == 'uncertain':
                shown += 1
                post = data['posts'].get((site, slot['id']), {})
                say(f"Part {n} {(records.load(place, n) or {}).get('title', '')} on {LABELS[site]}: {slot['state']}", f"  \"{post.get('caption', '')[:90]}\" {post.get('published', '')[:16]} {post.get('url', '')}", f"  because: {'; '.join(slot['why'])}")
                if slot['state'] == 'uncertain':
                    say(f'  If it is right: showrunner confirm {n} {site} {slot["id"]}', f'  If it is wrong: showrunner reject {n} {site} {slot["id"]}')
    if not shown:
        say('No match needs checking.')
    since = min((when(p['published']) if p['exact_time'] else post_data.published_at(p) for (s, i), p in data['posts'].items() if (s, i) in used), default=None)
    loose = [p for key, p in data['posts'].items() if key not in used and since and post_data.published_at(p) >= since]
    gaps = [n for n, row in data['matches'].items() if n >= first and row and len(row) < 3]
    if loose and (gaps or args.all):
        say('', 'Posts from the same weeks that belong to no episode:', *(f"  {LABELS[p['platform']]} {p['id']} {p['published'][:10]} \"{p['caption'][:70]}\"" for p in sorted(loose, key=lambda p: p['published'], reverse=True)[:12]))
        say('If one of them shows an episode: showrunner confirm N PLATFORM ID')
    return FINISHED


def post_of(text):
    return post_data.post_id(text) if '/' in text else text


def do_confirm(place, args):
    links.decide(place, post_data.collect(place), args.part, args.platform, post_of(args.post), args.because or 'confirmed by the owner', 'confirmed', args.other_edit)
    say(f'Remembered: {LABELS[args.platform]} {post_of(args.post)} shows Part {args.part}.')
    return FINISHED


def do_link(place, args):
    links.decide(place, post_data.collect(place), args.part, args.platform, post_of(args.post), args.because, 'judged', args.other_edit)
    say(f'Noted as an agent\'s judgment: {LABELS[args.platform]} {post_of(args.post)} shows Part {args.part}. The owner can overrule it.')
    return FINISHED


def do_reject(place, args):
    links.reject(place, args.part, args.platform, post_of(args.post))
    say(f'Remembered: {LABELS[args.platform]} {post_of(args.post)} does not show Part {args.part}.')
    return FINISHED


def do_ask(place, args):
    """Compare any two groups of films, or list what goes with one measure."""
    data, saved = results.load(place), records.everything(place)
    only = learn.scope(data['table'], saved, learn.settings()['compare_from_part'])
    if args.traits:
        say('A condition compares one of these with a value, for example: goon_first <= 5 and stakes = high', '  ' + ', '.join(sorted(learn.known_traits(place))))
        return FINISHED
    if not args.yes:
        found, looked = learn.leads(place, data['table'], saved, only, (args.measure,), everything=True)
        say(f"{results.MEASURES[args.measure]['name'].capitalize()}: {looked} comparisons, strongest first. With that many, some look good by accident.", *(pages.lead_line(x) for x in found[:15]) if found else ['Nothing stands out.'])
        return FINISHED
    question = dict(ask=args.yes, yes=args.yes, no=args.no or None, measure=args.measure, yes_is=f'films with {args.yes}', no_is=f'films with {args.no}' if args.no else 'the others')
    entry = learn.judge(place, data['table'], saved, 'ask', question, only)
    say(f"{pages.capital(pages.SAY[entry['strength']])}: {learn.STRENGTHS[entry['strength']]}.", *(pages.result_line(entry, p) for p in entry['platforms']))
    main_part = max(entry['platforms'], key=lambda p: p.get('pairs') or 0)
    say(f"- Films: {pages.films(main_part['yes'], 20)} against {pages.films(main_part['no'], 20)}.")
    return FINISHED


def do_question(place, args):
    entry = {k: getattr(args, k) for k in ('ask', 'yes', 'no', 'yes_is', 'no_is', 'measure', 'if_yes', 'if_no', 'try_yes', 'try_no')}
    learn.add_question(place, args.key, entry)
    say(f'Added {args.key}. It is judged from now on, and showrunner learn puts it on the page.')
    return FINISHED


def do_replay(place, args):
    """Show what the system would have said on an earlier day, in a folder of its own."""
    target = Place(place.root, args.into, now=args.as_of)
    if target.learning.exists() and any(target.learning.iterdir()):
        raise Problem(f'{target.learning} is not empty. Name a new folder.')
    if target.learning == place.learning or place.learning in target.learning.parents:
        raise Problem('Choose a folder outside the real records.')
    target.learning.mkdir(parents=True, mode=0o700, exist_ok=True)
    for n, record in records.everything(place).items():
        made = (record.get('film') or {}).get('finished')
        if made and when(made) <= args.as_of:
            records.save(target, dict(record, intended=None))
    if (place.learning / links.FILE).exists():
        shutil.copy2(place.learning / links.FILE, target.learning / links.FILE)
    data = results.load(target, args.as_of)
    found, saved = learn.update(target, data)
    pages.publish(target, found, saved, fresh.state(target, data['captures'])['text'])
    say(f"With what was known on {args.as_of:%B %-d at %H:%M}: {len(found['films'])} films compared.", f'  {target.learning / pages.LEARNINGS}', f'  {target.learning / pages.BRIEF}')
    return FINISHED


def parser():
    p = argparse.ArgumentParser(prog='showrunner', description=__doc__)
    sub = p.add_subparsers(dest='command', required=True, metavar='COMMAND')

    def add(name, run, text, *args):
        c = sub.add_parser(name, description=text, **({'help': text} if text else {}))
        for flags, options in args:
            c.add_argument(*flags, **options)
        c.set_defaults(run=run)
    parts = (('parts',), dict(nargs='+', metavar='N', help='episode numbers, such as 54-58'))
    one = (('batch',), dict(help='a batch, such as 54-58'))
    part = (('part',), dict(type=int, metavar='N'))
    site = (('platform',), dict(choices=PLATFORMS))
    post = (('post',), dict(help='its ID or address'))
    edit = (('--other-edit',), dict(action='store_true', help='the post shows a different cut of the film'))
    measure = (('--measure',), dict(choices=list(results.MEASURES), default='stay'))
    add('status', do_status, 'what is current, what is missing and how the batches stand', (('batch',), dict(nargs='?')))
    add('prepare', do_prepare, 'learn from the newest numbers, write the brief and lay out an empty plan', parts,
        (('--lanes',), dict(help='proven/variation/experiment, such as 3/1/1, if the owner wants another mix')))
    add('check', do_check, 'accept the filled-in plan and write one page per episode', one)
    add('run', do_run, 'make the films in the background, or go on after an interruption', one)
    add('watch', do_watch, 'wait until something changes, then show where the batch stands', one, (('--minutes',), dict(type=float, default=9)))
    add('stop', do_stop, 'start nothing new', one, (('--now',), dict(action='store_true', help='also end the chats at work')))
    add('drop', do_drop, 'give up a batch that is not running, so its numbers are free again', one)
    add('report', do_report, 'the finished review movies and what to know about them', one)
    add('learn', do_learn, 'measure films, match posts, judge the questions and write both pages')
    add('refresh', do_refresh, 'check how old the numbers are and ask for newer ones', (('--wait',), dict(type=float, metavar='MINUTES')),
        (('--collect',), dict(action='store_true', help='run the collector here, which takes over the desktop')))
    add('describe', do_describe, 'let a separate chat note what a finished film contains', (('parts',), dict(nargs='*', metavar='N')), (('--missing',), dict(action='store_true')))
    add('film', do_film, 'everything known about one episode', part)
    add('stories', do_stories, 'every story told so far, one line each')
    add('posts', do_posts, 'matches between posts and episodes that somebody should check', (('--all',), dict(action='store_true')))
    add('confirm', do_confirm, 'the owner says which episode a post shows', part, site, post, edit, (('--because',), dict()))
    add('reject', do_reject, 'the owner says a post does not show this episode', part, site, post)
    add('link', do_link, 'an agent judges which episode a post shows', part, site, post, edit, (('--because',), dict(required=True)))
    add('ask', do_ask, 'compare any two groups of films', (('yes',), dict(nargs='?', help='such as "goon_first <= 5"')), (('no',), dict(nargs='?', help='the other side, or everything else')),
        measure, (('--traits',), dict(action='store_true', help='list what can be asked about')))
    add('question', do_question, 'keep a new question and judge it every time', (('key',), dict()), *(((f'--{k.replace("_", "-")}',), dict(required=True))
        for k in ('ask', 'yes', 'no', 'yes_is', 'no_is', 'if_yes', 'if_no', 'try_yes', 'try_no')), measure)
    add('replay', do_replay, 'show what would have been known on an earlier day', (('--as-of',), dict(type=when, required=True, metavar='2026-12-27T18:00')), (('--into',), dict(required=True, metavar='FOLDER')))
    add('work', do_work, None, one)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if args.command == 'describe' and not (args.parts or args.missing):
        parser().error('describe needs an episode number or --missing')
    try:
        return args.run(Place(), args)
    except Problem as exc:
        print(typed(str(exc)), file=sys.stderr)
        return TROUBLE


if __name__ == '__main__':
    sys.exit(main())
