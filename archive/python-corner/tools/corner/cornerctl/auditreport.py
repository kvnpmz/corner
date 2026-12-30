"""Lay out what audit.py measured: a digest, one evidence file per film, and a report whose tables are filled in.

templates/audit-report.md holds the headings and the standing text. A WRITE mark is left wherever somebody has to judge.
corner/AUDITING.md says how, and what every number means."""

import collections
import re
import subprocess
import time
from pathlib import Path
from textwrap import shorten
from types import SimpleNamespace as Row

from . import audit
from .commands.metrics import productions
from .config import TOOL_ROOT, Layout
from .errors import FailError
from .util import place

YARDSTICK = dict(uncached=8, output=40)

GLANCE = (
    ('Film', '{title}'), ('Goose session', '{goose}'), ('Thread', '{threads}'), ('Kickoff', '{kickoff}'), ('Release reply', '{reply}'),
    ('From kickoff to release, min', '{elapsed:.0f}'), ('**Agent active, min**', '**{active:.1f}**'),
    ('Asleep or cut off inside a round, min', '{asleep:.0f}'), ('Waiting for you between rounds, min', '{waiting:.1f}'),
    ('Rounds / your messages', '{rounds} / {messages}'), ('Model', '{models}'), ('Model steps', '{steps:,}'),
    ('Tool calls, of them waits', '{calls:,}, {waits}'), ('Input tokens', '{input:,}'), ('Of which cached', '{cached_share:.2%}'),
    ('Uncached input', '{uncached:,}'), ('Output tokens, of them reasoning', '{output:,}, {reasoning:,}'),
    ('Context per step, mean / peak', '{context:,.0f} / {peak:,}'), ('Compactions, seconds', '{fold_secs}'),
    ('Images viewed', '{images}'), ('Logged commands, min', '{run_min:.1f}'),
    ('Queued for a free slot, min', '{queued:.1f}'), ("Goose's cost estimate", '${cost:.2f}'))
CUES = (
    ('Shots / starting at a named moment', '{shots} / {named_shots}'),
    ('Cameras fixed / built-in move / own code', '{fixed_cameras} / {moving_cameras} / {own_cameras}'),
    ('Cues / at a named moment', '{cues} / {named_cues}'), ('Kinds of cue', '{cue_kinds}'),
    ('Cues with settings of their own', '{tuned_cues}'),
    ('Actors / placed by the engine / with idle life', '{actors} / {placed_actors} / {idle_actors}'),
    ('Named moments, marks, surfaces, props', '{names}'), ('Lines / takes tried', '{lines} / {takes}'),
    ('Engine and kit modules its code uses', '{engine}'))
PROGRAMMING = (
    ('Calls that changed film code + other calls with Python', '{patch_calls} + {inline_calls}'),
    ('**Their output tokens, share of all output**', '**{programming_output:,} · {programming_share:.0%}**'),
    ('In round one', '{programming_first:,} of {first_output:,}'), ('Minutes before those calls', '{programming_min:.1f}'),
    ('Calls that changed only the script, cues or voices, output', '{directing_calls} · {directing_output:,}'))
DIFFERENCES = (
    ('Shots, lines, seconds', '{shots}, {lines}, {seconds:.1f}'), ('New lines of own code', '{new_code}'),
    ('Round one, min', '{first_round:.1f}'), ('Kickoff to first draft / first full copy, min', '{to_draft:.1f} / {to_copy:.1f}'),
    ('Drafts failed or stopped', '{drafts_failed} of {drafts}'), ('Full copies failed or stopped', '{copies_failed} of {copies}'),
    ('Passing copies replaced in round one', '{replaced}'), ('First passing copy to hand-over, min', '{handover:.1f}'),
    ('Your notes, rounds and min', '{notes}, {notes_min:.1f}'), ('Pure looks / work that also looked', '{looks} / {carried_looks}'))
WAITS = (
    ('full copies that failed', 'copy failed'), ('full copies that passed', 'copy'), ('quick pre-checks', 'pre'),
    ('standalone scene checks', 'check'), ('repeated full verification', 'verify'), ('drafts that failed or were stopped', 'draft failed'),
    ('drafts that passed', 'draft'), ('previews and rehearsals', 'preview'), ('voices, take lock and prep', 'voice'),
    ('the queue for a free slot', 'queue'), ('the listener', 'listen'), ('scene trials and eye checks', 'trial'), ('the gate', 'gate'),
    ('the release', 'release'),
    ('everything else: own scripts, frames, reads, short looks', 'other'))
LOGGED = (
    ('`prepare N`, quick pre-check', 'prepare'), ('`prepare N --candidate`, full copy', 'candidate'), ('`verify N` by itself', 'verify'),
    ('`check N`', 'check'), ('`build N workprint`, draft', 'workprint'), ('`direct N` preview, rehearse, compile', 'preview rehearse compile'),
    ('`build N` voices, approve, prep', 'voices approve prep'),
    ('`direct N` trial, eyes, where, levels', 'trial eyes where levels'))
UNLOGGED = (
    ('`direct N trial`', 'trial'), ('`direct N eyes`', 'eyes'), ('`direct N check`', 'aim'), ('`listen`, `review --listen`', 'listen'),
    ('`review N`', 'review'), ('`gate N`', 'gate'), ('`release N`', 'release'))
PURPOSES = (
    ('Reads', 'read'), ('Pure looks', 'look'), ('Corner commands', 'cli'), ("The agent's own checks", 'probe'), ('Frames', 'frames'),
    ('Listening', 'listen'), ('Edits and other', 'edit'))
TRIGGERS = (
    ('A look at a running command, nothing else', ('look',)), ('A file read', ('read',)), ('The answer of a Corner command', ('cli',)),
    ("A check of the agent's own", ('probe',)), ('Frames viewed', ('frames',)), ('A listening answer', ('listen',)),
    ('An edit, your message or a fresh summary', ('edit', 'user', None)))
CARRIED = (
    ('File reads, guides and code', ('read',)), ('Pictures and what came with them', ('frames',)),
    ("Output of the agent's own checks", ('probe',)), ('Output of Corner commands', ('cli',)),
    ('Output of looks at running commands', ('look',)), ('Listening, edits, other', ('listen', 'edit')))
LOOKS = (('The command was still running', 'running'), ('Its answer had already been there', 'ready'),
         ('The look waited until the answer came', 'waited'))
HOOKS = (
    ('Movement and pose', 'base pose'), ('Contact and things in hands', 'details crossings floor'), ('Costume and cast', 'fit cast paint dress'),
    ('Camera', 'camera'), ('Stage, light and drawing', 'stage prepare draw palette inputs'), ('Sound', 'design levels reflection process repair'),
    ('Own checks', 'check check_stems check_eyes check_mouth landmarks review'))
STRETCHES = (('Under 10 s', 0, 10), ('10 to 30 s', 10, 30), ('30 to 60 s', 30, 60), ('1 to 3 min', 60, 180), ('Over 3 min', 180, 1e9))

BASES = dict(
    BASELINE={
        'Active min': '{active:.1f}', 'Round 1 min': '{first_round:.1f}', 'Steps': '{steps}', 'Input M': '{input_m:.1f}',
        'Output k': '{output_k:.0f}', 'Images': '{images}', 'CLI min': '{run_min:.1f}', 'Failed candidates': '{copies_failed} of {copies}{late}',
        'Pre-checks': '{prechecks}{checks}', 'Previews': '{previews}', 'Your messages': '{messages}'},
    PACE={
        'Steps / active min': '{step_rate:.1f}', 'Input / active min': '{input_rate:.2f}M', 'Min with build running': '{building:.1f}',
        'Looks alone / carried': '{looks} / {carried_looks}', 'First compaction after': '{first_fold}',
        'Passing candidate alone / overlapped': '{alone} / {shared} s', 'Notes min': '{notes_min:.1f}'},
    CREW={
        'Own code': '{code}', 'Of it new': '{new_code}', 'Programming calls': '{programming_calls}',
        'Programming output': '{programming_output:,}', 'Share of output': '{programming_share:.0%}', 'Programming min': '{programming_min:.1f}',
        'Named shot starts': '{named_shots} of {shots}', 'Named cue times': '{named_cues} of {cues}', 'Own cameras': '{own_cameras}',
        'Lines / takes': '{lines} / {takes}'})
DIGEST = {
    'part': '{part}', 'active': '{active:.1f}', 'round 1': '{first_round:.1f}', 'steps': '{steps}', 'input': '{input_m:.1f}M',
    'output': '{output_k:.0f}k', 'looks': '{looks}+{carried_looks}', 'drafts': '{drafts_failed}/{drafts}', 'copies': '{copies_failed}/{copies}',
    'notes': '{notes}', 'own code': '{code}', 'programming': '{programming_share:.0%}'}

MEASURES = (
    ('Note rounds between review and release', 'notes', 0, True), ('Shots', 'shots', 0, True), ('Spoken lines', 'lines', 0, True),
    ('Film seconds', 'seconds', 1, True), ('Build time shared with another film', ('together', 'build_min'), 0, False),
    ('**Active min**', 'active', 1, True), ('Thinking min', 'thinking', 1, True), ('Blocked min', 'blocked', 1, True),
    ('**Round one min**', 'first_round', 1, True), ('Round one steps', 'first_steps', 0, True),
    ('Round one input', 'first_input', 0, True), ('Round one output', 'first_output', 0, True),
    ('Kickoff to first draft, min', 'to_draft', 1, False), ('Kickoff to first full copy, min', 'to_copy', 1, False),
    ('First voice job, seconds per second of speech', ('voice_secs', 'speech'), 1, False),
    ('Voices, take lock and prep, run min', 'voices', 1, True), ('Runs queued for a free slot, min', 'queued', 1, True),
    ('Drafts, run min', 'draft_min', 1, True), ('Drafts failed or stopped, of all', ('drafts_failed', 'drafts'), 0, False),
    ('Their run min', 'drafts_failed_min', 1, True), ('Full copies, run min', 'copy_min', 1, True),
    ('Full copies failed or stopped, of all', ('copies_failed', 'copies'), 0, False), ('Their run min', 'copies_failed_min', 1, True),
    ('Failed only after the movie was drawn', 'copies_failed_late', 0, True), ('Passing copies replaced in round one', 'replaced', 0, True),
    ('First passing copy to hand-over, min', 'handover', 1, False), ('Previews and rehearsals, run min', 'preview_min', 1, True),
    ('Checks inside builds, min', 'check_min', 1, True), ('Note rounds, min', 'notes_min', 1, True),
    ('Release rounds, min', 'release_min', 1, True), ('Steps', 'steps', 0, True), ('Tool calls', 'calls', 0, True),
    ('**Input**', 'input', 0, True), ('Uncached input', 'uncached', 0, True),
    ('Uncached on the first step after a pause', 'cold', 0, False), ('**Output**', 'output', 0, True),
    ('Reasoning within it', 'reasoning', 0, True), ('Images', 'images', 0, True), ('Compactions', 'folds', 0, True),
    ('Logged commands, min', 'run_min', 1, True), ('Logged commands failed or stopped, of all', ('runs_failed', 'runs'), 0, False),
    ('Pure looks', 'looks', 0, True), ('Of them, job still running', 'looks_running', 0, True),
    ('Input after pure looks', 'look_input', 0, True), ('Work that also looked', 'carried_looks', 0, True),
    ("Goose's estimate, $", 'cost', 2, True), ('Same tokens at one fixed rate, $', 'rated', 2, True),
    ('**Own code, counted lines**', 'code', 0, True), ('Of them new', 'new_code', 0, True),
    ('**Programming share of output**', ('programming_output', 'output'), 0, False), ('Programming min', 'programming_min', 1, True),
    ('Shots starting at a named moment', ('named_shots', 'shots'), 0, False), ('Cues at a named moment', ('named_cues', 'cues'), 0, False),
    ('Shots with a camera in own code', ('own_cameras', 'shots'), 0, False))


class Blank:
    """A number a film does not have, printed as a dash."""
    def __format__(self, spec):
        return '—'


def at(t, form='%H:%M'):
    return time.strftime(form, time.localtime(t))


def mins(secs, places=1):
    return f'{secs / 60:.{places}f}' if secs else '0'


def big(n):
    return f'{n / 1e6:.2f}M' if n >= 1e6 else f'{n:,.0f}'


def part(n, whole):
    return f'{big(n)} · {n / whole:.0%}' if n else '0'


def listed(items):
    return ', '.join(map(str, items)) or '—'


def count(n, word):
    return f'{n} {word}' + 's' * (n != 1)


def cut(text, width):
    """One line of at most this many characters that cannot break a table."""
    return shorten(re.sub(r'<turn-context>.*', '', text, flags=re.S).replace('|', '/'), width, placeholder=' …')


def named(parts):
    return f'Part {parts[0]}' if len(parts) == 1 else f'Parts {parts[0]} to {parts[-1]}'


def span(parts):
    return '-'.join(map(str, dict.fromkeys((parts[0], parts[-1]))))


def table(head, rows):
    """A Markdown table. A column that is mostly numbers lines up on the right."""
    rows = [[str(c) for c in row] for row in rows]
    right = [i and sum(bool(re.match(r'[*$~+-]*[\d—]|$', row[i])) for row in rows) * 2 > len(rows) for i in range(len(head))]
    return '\n'.join('| ' + ' | '.join(row) + ' |' for row in (head, ['---:' if r else '---' for r in right], *rows))


def told(f, cell):
    text = str(cell(f)) if callable(cell) else cell.format_map({k: Blank() if v is None else v for k, v in f.facts.items()})
    return re.sub(r'\b0\.0\b', '0', text)


def side(head, films, rows):
    """One measure per row and one film per column. A cell is a pattern filled from facts(), or a function of the film.

    A row in which no film has anything is left out."""
    filled = [[name, *(told(f, cell) for f in films)] for name, cell in rows]
    filled = [row for row in filled if any(re.search(r'[1-9a-zA-Z]', c) for c in row[1:])]
    return table([head, *(f'Part {f.n}' for f in films)], filled) if filled else ''


def each(kinds, cell):
    """Rows that differ only in what they pick out: cell(film, kind) for every (name, kind)."""
    return [(name, lambda f, kind=kind: cell(f, kind)) for name, kind in kinds]


def tokens(steps, key='input'):
    return sum(getattr(s, key) for s in steps)


def first(f, kind):
    """The first logged job of this kind in round one."""
    return next((j for j in f.jobs if j.kind == kind and j.round == 1), None)


def facts(f):
    """One film as plain numbers and words. Tables, comparison, baseline rows, digest and --json all read these.

    rated is what its tokens cost at the dollars per million in YARDSTICK, the same for every film and no price list."""
    r1, copies, drafts, cast, prog = f.rounds[0], f.copies, [j for j in f.jobs if j.kind == 'workprint'], f.cast, f.programming
    notes = f.rounds[1:len(f.rounds) - f.released]
    passed, voice, own = [j for j in copies if j.ok and j.round == 1], first(f, 'voices'), prog.patches + prog.inline
    looks, back = [c for c in f.calls if c.typ == 'look'], [r.time.steps[0] for r in f.rounds[1:] if r.time.steps]
    waiting = sum(b.a - a.b for a, b in zip(f.rounds, f.rounds[1:]))
    use = lambda jobs: sum(j.secs for j in jobs) / 60
    bad = lambda jobs: [j for j in jobs if not j.ok]
    said = lambda calls: sum(c.step.output for c in calls if c.step)
    since = lambda kind: (first(f, kind).a - f.a) / 60 if first(f, kind) else None
    inp, out, cached, code = tokens(f.steps), tokens(f.steps, 'output'), tokens(f.steps, 'cached'), said(own)
    late, scene = sum('movie' in j.stages for j in bad(copies)), sum(j.kind == 'check' for j in f.jobs)
    return dict(
        part=f.n, title=f.title, goose=listed(f'`{s}`' for s in f.goose), models=listed(f.models),
        threads=listed(f'{t.backend} `{t.id[:13]}`' for t in f.threads), kickoff=at(f.a, '%b %-d, %H:%M:%S'),
        reply=at(f.b, '%b %-d, %H:%M:%S') if f.released else '**no release found**', elapsed=(f.b - f.a) / 60, waiting=waiting / 60,
        asleep=max(0, f.b - f.a - waiting - f.active) / 60, rounds=len(f.rounds), messages=f.said,
        active=f.active / 60, thinking=f.time.thinking / 60, blocked=sum(f.time.wait.values()) / 60,
        first_round=r1.secs / 60, first_steps=len(r1.time.steps), first_input=tokens(r1.time.steps),
        first_output=tokens(r1.time.steps, 'output'), to_draft=since('workprint'), to_copy=since('candidate'),
        voice_secs=voice and voice.secs, speech=audit.speech(voice) if voice else 0,
        voices=use(j for j in f.jobs if j.group == 'voice'), queued=sum(j.queued for j in f.jobs) / 60,
        drafts=len(drafts), draft_min=use(drafts), drafts_failed=len(bad(drafts)), drafts_failed_min=use(bad(drafts)),
        copies=len(copies), copy_min=use(copies), copies_failed=len(bad(copies)), copies_failed_min=use(bad(copies)),
        copies_failed_late=late, late=f', {late} after render' if late else '', replaced=max(0, len(passed) - 1),
        handover=(r1.b - passed[0].b) / 60 if passed else None,
        alone=listed(sorted(round(j.secs) for j in copies if j.ok and not j.shared[0])),
        shared=listed(sorted(round(j.secs) for j in copies if j.ok and j.shared[0])),
        build_min=use(copies + drafts), together=sum(j.shared[0] for j in copies + drafts) / 60,
        building=sum(f.time.ran[g] for g in audit.BUILDS) / 60, check_min=sum(v.secs for v in f.verified) / 60,
        previews=sum(j.group == 'preview' for j in f.jobs), preview_min=use(j for j in f.jobs if j.group == 'preview'),
        prechecks=sum(j.kind == 'prepare' for j in f.jobs), checks=f" + {count(scene, 'check')}" if scene else '',
        runs=len(f.jobs), runs_failed=len(bad(f.jobs)), run_min=use(f.jobs),
        notes=len(notes), notes_min=sum(r.secs for r in notes) / 60, release_min=f.rounds[-1].secs / 60 if f.released else 0,
        steps=len(f.steps), calls=len(f.calls), waits=sum(c.name == 'wait' for c in f.calls), step_rate=len(f.steps) / f.active * 60,
        input=inp, input_m=inp / 1e6, input_rate=inp / 1e6 / f.active * 60, cached=cached, cached_share=cached / inp, uncached=inp - cached,
        output=out, output_k=out / 1e3, reasoning=tokens(f.steps, 'reasoning'), context=inp / len(f.steps), peak=max(s.input for s in f.steps),
        cold=sum(s.input - s.cached for s in back) / len(back) if back else None, images=sum(c.images for c in f.calls),
        folds=len(f.folds), fold_secs=listed(f'{x.b - x.a:.0f}' for x in f.folds),
        first_fold='none' if not f.folds else f'{(f.folds[0].b - f.a) / 60:.1f} min' if f.folds[0].round == 1 else 'after round one',
        looks=len(looks), looks_running=sum(c.found == 'running' for c in looks), carried_looks=sum(c.also for c in f.calls),
        look_input=tokens(s for s in f.steps if s.trigger == 'look'), cost=f.cost, rated=((inp - cached) * YARDSTICK['uncached'] + out * YARDSTICK['output']) / 1e6,
        shots=cast.shots, named_shots=cast.named_shots, cues=cast.actions, named_cues=cast.named, tuned_cues=cast.tuned,
        cue_kinds=listed(f'{k} {n}' for k, n in cast.types.most_common()), names=listed(f'{k} {n}' for k, n in cast.names.items()),
        fixed_cameras=cast.views['fixed'], moving_cameras=cast.views['moving'], own_cameras=cast.views['code'],
        actors=cast.actors, placed_actors=cast.placed, idle_actors=cast.idle, lines=cast.lines, takes=cast.takes, seconds=f.seconds,
        code=f.code.lines, copied=f.code.copied, new_code=f.code.lines - f.code.copied, engine=listed(sorted(f.code.engine)),
        patch_calls=len(prog.patches), inline_calls=len(prog.inline), programming_calls=len(own), programming_output=code,
        programming_share=code / out, programming_first=said(c for c in own if c.round == 1),
        programming_min=sum(c.think for c in own) / 60, directing_calls=len(prog.directing), directing_output=said(prog.directing))


def called(f, r):
    """What a round was for: the first review, the release, or the opening words of the owner's message."""
    if r.n == 1 or any(x.kind == 'release' and x.ok and x.round == r.n for x in f.extra):
        return 'first review' if r.n == 1 else 'release'
    text = next((a.text for a in f.asks if a.round == r.n), '')
    return cut(re.sub(r'\AContinue .* with the notes below\..*\n+', '', text), 60) or 'went on by itself'


def rounds(fs):
    rows = []
    for f in fs:
        for r in f.rounds:
            t, inp = r.time, tokens(r.time.steps)
            rows.append([
                f'{f.n} R{r.n} · {called(f, r)}', f"{at(r.a, '%H:%M:%S')} → {at(r.b, '%H:%M:%S')}",
                mins(r.a - f.rounds[r.n - 2].b) if r.n > 1 else '—', mins(r.secs, 2), mins(t.thinking, 2),
                mins(sum(t.ran[g] for g in audit.BUILDS)), len(t.steps), big(inp), big(inp - tokens(t.steps, 'cached')),
                f"{tokens(t.steps, 'output'):,} ({tokens(t.steps, 'reasoning'):,})",
                f'{inp / max(1, len(t.steps)) / 1e3:.0f} / {max((s.input for s in t.steps), default=0) / 1e3:.0f}',
                sum(x.round == r.n for x in f.folds), sum(c.images for c in t.calls)])
    return table(['Film · round', 'Local start → end', 'Gap min', 'Active min', 'Thinking min', 'Min with a build running', 'Steps', 'Input',
                  'Uncached', 'Output (reasoning)', 'Mean / peak context k', 'Compactions', 'Images'], rows)


def timelines(fs):
    """Rounds, compactions, every job of 20 s or more and every failure, one paragraph per film."""
    names, out = {'candidate': 'full copy', 'workprint': 'draft', 'prepare': 'pre-check', 'rehearse': 'rehearsal'}, []
    for f in fs:
        rows = [(r.a, f'{at(r.a)} **{"kickoff" if r.n == 1 else called(f, r)}**') for r in f.rounds]
        rows += [(j.a, f'{at(j.a)}–{at(j.b)} {names.get(j.kind, j.kind)} {j.secs:.0f} s' + f' after {j.queued:.0f} s queued' * bool(j.queued)
                  + ('' if j.ok else f' **{cut(audit.reason(j), 90)}**')) for j in f.jobs if j.secs >= 20 or not j.ok]
        rows += [(x.a, f'{at(x.a)} compaction {x.b - x.a:.0f} s') for x in f.folds]
        rows += [(r.b, f'{at(r.b)} ready for you') for r in f.rounds[:len(f.rounds) - f.released]]
        out.append(f'**Part {f.n}.** ' + ' · '.join(text for _, text in sorted(rows, key=lambda x: x[0])))
    return '\n\n'.join(out)


def activity(fs):
    return side('Activity, minutes', fs, [
        ('Agent thinking and writing its next step', lambda f: f'**{mins(f.time.thinking)} · {f.time.thinking / f.active:.0%}**'),
        ('Of that, compaction', lambda f: mins(sum(x.b - x.a for x in f.folds))),
        *each([('Waiting on ' + name, group) for name, group in WAITS], lambda f, group: mins(f.time.wait[group])),
        ('**Total**', '**{active:.1f}**'),
        ('Steps while a draft or full copy ran', lambda f: f'{len(f.time.during)} · {big(tokens(f.time.during))}')])


def phases(fs):
    """Active minutes, the minutes of them spent thinking, steps and input for each stretch of each film."""
    def cell(f, name):
        s = dict(f.phases).get(name)
        return f'{mins(s.secs)} · {mins(s.thinking)} · {len(s.steps)} · {big(tokens(s.steps))}' if s else ''
    names = sorted(dict.fromkeys(name for f in fs for name, _ in f.phases), key=lambda name: not name.startswith('R1 '))
    return side('Phase', fs, each([(name.replace('R1 ', 'R1, '), name) for name in names], cell))


def step_lengths(fs):
    long = [j for f in fs for j in f.jobs if j.secs > 20]
    def quick(f):
        """Thinking before short answers, by how many jobs of the batch ran at that moment."""
        by = collections.defaultdict(list)
        for c in f.calls:
            if c.step and c.step.output < 120 and len(c.step.calls) == 1:
                by[min(3, sum(j.start <= c.a < j.b for j in long))].append(c.think)
        return ' / '.join(f'{audit.median(by[k]):.1f}' if len(by[k]) > 2 else '—' for k in range(4))
    def cell(f, stretch):
        hit = [c.think for c in f.calls if stretch[0] <= c.think < stretch[1]]
        return f'{len(hit)} · {mins(sum(hit))}' if hit else '0'
    return side('Before each call, calls · minutes', fs, [
        *each([(name, (a, b)) for name, a, b in STRETCHES], cell), ('Median, s', lambda f: f'{audit.median(c.think for c in f.calls):.1f}'),
        ('Median before short answers with 0 / 1 / 2 / 3+ jobs of the batch running, s', quick)])


def commands(fs):
    def cell(rows):
        return f'{len(rows)} / {sum(not j.ok for j in rows)} / {mins(sum(j.secs for j in rows))}' if rows else '0'
    known = ' '.join(kinds for _, kinds in LOGGED).split()
    return side('Runs / failed or stopped / minutes', fs, [
        *each(LOGGED, lambda f, kinds: cell([j for j in f.jobs if j.kind in kinds.split()])),
        ('Other logged commands', lambda f: cell([j for j in f.jobs if j.kind not in known])),
        ('**All in the event log**', lambda f: f'**{cell(f.jobs)}**'),
        ('Nested recognition waits within those runs, s', lambda f: (
            f'{sum(j.nested_wait for j in f.jobs):.1f}' if any(j.run for j in f.jobs) else '—')),
        *each([(name + ', outside the log', kind) for name, kind in UNLOGGED], lambda f, kind: cell([x for x in f.extra if x.kind == kind]))])


def checks(fs):
    def slow(f):
        by = collections.Counter()
        for v in f.verified:
            by.update(v.steps)
        return listed(f'{name} {secs:.0f}' for name, secs in by.most_common(3))
    return side('Checks inside builds', fs, [
        ('Groups before the movie / with it', lambda f: f'{sum(not v.movie for v in f.verified)} / {sum(v.movie for v in f.verified)}'),
        ('Groups that failed', lambda f: sum(bool(v.failed) for v in f.verified)),
        ('Steps reused from an earlier group', lambda f: sum(v.reused for v in f.verified)), ('Minutes in all', '{check_min:.1f}'),
        ('Slowest three, s', slow)])


def voice_jobs(fs):
    jobs = [(f, j) for f in fs if (j := first(f, 'voices'))]
    return table(['First voice job', 'Asked for', 'Queued, s', 'Seconds', 'Speech recorded, s', 'Seconds per second of speech',
                  'Recording at the same time'], [
        [f'Part {f.n}', at(j.a, '%H:%M:%S'), f'{j.queued:.0f}', f'{j.secs:.0f}', f"{f.facts['speech']:.1f}",
         f"{f.facts['voice_secs'] / f.facts['speech']:.1f}" if f.facts['speech'] else '—',
         listed(f'Part {o.n}' for o in fs if o is not f and any(v.kind == 'voices' and v.start < j.b and v.b > j.start for v in o.jobs))]
        for f, j in jobs])


def builds(fs):
    """Every draft and full copy, what became of it, and the company it had."""
    rows = []
    for f, j in sorted(((f, j) for f in fs for j in f.jobs if j.group in audit.BUILDS), key=lambda x: x[1].a):
        copy, cuts = j.kind == 'candidate', [0, *(j.stages.get(k) for k in ('drawing', 'movie')), j.secs]
        later = next((x.a for x in f.copies if x.a > j.b and x.round == j.round), None)
        end = '' if not copy else f', replaced, next started {mins(later - j.b)} min later' if later else (
            f', handed over {mins(f.rounds[j.round - 1].b - j.b)} min later')
        rows.append([
            at(j.a, '%H:%M:%S'), f"{f.n} R{j.round} {'full copy' if copy else 'draft'}",
            'pass' + end if j.ok else cut(audit.reason(j), 150),
            f'{j.secs:.0f}' + f' after {j.queued:.0f} queued' * bool(j.queued),
            ' / '.join(f'{b - a:.0f}' for a, b in zip(cuts, cuts[1:])) if None not in cuts else 'no movie',
            ' / '.join(f'{s:.0f}' for s in j.shared),
            listed(dict.fromkeys(f"{n} {'copy' if o.kind == 'candidate' else 'draft'}" for n, o in j.others))])
    return table(['Asked for', 'Film · round', 'Result', 'Seconds', 'To drawing / to movie / to result, s', 'Shared with one / two others, s',
                  'Other films building'], rows)


def looks(fs):
    def cell(f, found):
        after = [s for p, s in zip(f.steps, f.steps[1:]) if any(c.typ == 'look' and c.found == found for c in p.calls)]
        return f"{sum(c.typ == 'look' and c.found == found for c in f.calls)} · {big(tokens(after))}"
    return side('Pure looks · input of the step after them', fs, [
        *each(LOOKS, cell), ('**All pure looks**', lambda f: f"**{f.facts['looks']} · {big(f.facts['look_input'])}**"),
        ('Of them, back within 5 s with the job still running',
         lambda f: sum(c.typ == 'look' and c.found == 'running' and c.wait < 5 for c in f.calls)),
        ('Work that also looked', '{carried_looks}')])


def triggers(fs):
    return side('What each step was answering, input', fs, each(
        TRIGGERS, lambda f, kinds: part(tokens(s for s in f.steps if s.trigger in kinds), f.facts['input'])))


def carried(fs):
    def size(f, t):
        return next((f'{s.input / 1e3:.0f}k' for s in f.steps if s.t >= t), '—')
    def around(f, kind):
        return f'{size(f, j.a)} / {size(f, j.b)}' if (j := first(f, kind)) else '—'
    return side('What filled the conversation, tokens × steps that carried them', fs, [
        *each(CARRIED, lambda f, kinds: part(tokens((s for s in f.steps if s.content in kinds), 'carried'), tokens(f.steps, 'carried'))),
        ('**All carried**', lambda f: f"**{big(tokens(f.steps, 'carried'))}**"),
        ('Of it, reads in the first 20 steps', lambda f: big(tokens((s for s in f.steps[:20] if s.content == 'read'), 'carried'))),
        ('Tokens added once / per active minute', lambda f: f"{big(tokens(f.steps, 'added'))} / {tokens(f.steps, 'added') / f.active * 60:,.0f}"),
        *each([('Context when the first voice job began / ended', 'voices'), ('Context when the first draft began / ended', 'workprint')], around),
        ('First step after each pause, input / uncached', lambda f: listed(
            f'{s.input / 1e3:.0f}k / {(s.input - s.cached) / 1e3:.1f}k' for r in f.rounds[1:] for s in r.time.steps[:1]))])


def purposes(fs):
    return side('Calls by main purpose', fs, [
        *each(PURPOSES, lambda f, kind: sum(c.typ == kind for c in f.calls)),
        ('Shell commands / ended with an error', lambda f: f'{len(f.shells)} / {sum(bool(s.rc) for s in f.shells)}')])


def hooks(fs):
    """Lines in the functions through which the engine lets a film do more than it does by itself."""
    def cell(f, names):
        hit = [x for x in audit.functions(f.folder, f.n) if x.name in names.split()]
        return f'{sum(x.size for x in hit)} ({listed(dict.fromkeys(x.name for x in hit))})' if hit else '0'
    return side("Counted lines in the engine's hooks", fs, each(HOOKS, cell))


def code(fs):
    def size(f, why):
        all_, new = f.code.purposes[why], f.code.fresh[why]
        return f'{all_}, {new} new' if new < all_ else all_
    return side('Own code, counted lines', fs, [
        ('Files / physical lines', lambda f: f'{len(f.code.files)} / {f.code.physical:,}'),
        ('**Counted lines, Python + shader files**', lambda f: f'**{f.code.python} + {f.code.shader}**'),
        ('Of them, also in an earlier film',
         lambda f: f.code.copied and f"{f.code.copied} ({listed(f'Part {name[4:]}' for name in sorted(f.code.sources))})"),
        *each([('Estimate: ' + why, why) for why in audit.PURPOSES], size)])


def recurring(root, b, since=26):
    """Helpers of this batch that other films wrote too. Small ones match by the calls they wrap, longer ones by name."""
    hooked, layout = {name for _, names in HOOKS for name in names.split()}, Layout(root)
    groups, engine = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(set)
    for path in (*(root/'engine').glob('*.py'), *(root/'kit').glob('*.py')):
        for name in re.findall(r'(?m)^(?:def|class) (\w+)', path.read_text(errors='replace')):
            engine[name].add(f'`{path.stem}.{name}`')
    for n in range(since, b.parts[-1] + 1):
        for x in audit.functions(layout.archived(n), n) if layout.archived(n).is_dir() else ():
            if x.name not in hooked and not x.name.startswith('_') and x.why != 'scenery and props':
                groups[x.wraps if x.wraps and x.size <= 8 else x.name][n].append(x)
    rows = []
    for key, films in groups.items():
        names = sorted({x.name for found in films.values() for x in found})
        if len(films) > 1 and any(f.n in films for f in b.films):
            rows.append([listed(f'`{name}`' for name in names), listed(sorted(films)), sum(x.size for found in films.values() for x in found),
                         'same name' if key in names else f'`{key}`', listed(sorted({x for name in names for x in engine.get(name, ())})), 'WRITE'])
    rows.sort(key=lambda row: (-row[1].count(','), row[0]))
    return table(['Helper', 'Films', 'Lines in all', 'What makes them the same', 'Engine function of that name', 'Verdict'],
                 rows[:16]) if rows else 'Nothing in this batch.'


def largest(fs, most=8):
    """Where the new code that is not scenery went. Pieces of one name share a row, so what every film writes stands out."""
    pieces = collections.defaultdict(list)
    for f in fs:
        for x in f.code.blocks:
            if x.fresh and x.why != 'scenery and props':
                pieces[x.name].append((f, x))
    rows = [[f'`{name}`', sum(x.fresh for _, x in found), ' · '.join(
                f'Part {f.n} [{x.fresh}](../../archive/corner/part{f.n}/{x.file}#L{x.a})' for f, x in found),
             listed(sorted({x.why for _, x in found})), 'WRITE'] for name, found in pieces.items()]
    rows = sorted(rows, key=lambda row: (-row[1], row[0]))[:most]
    return table(['Piece', 'New lines', 'Where', 'Estimated purpose', 'Verdict'], rows) if rows else 'Nothing in this batch.'


def compare(old, new):
    """Both batches measured by the same rules. The last column is per film, because batches differ in size.

    A row of MEASURES is a name, a fact or a (part, whole) pair of facts, its decimals, and whether adding films up means
    anything."""
    def number(x, places):
        return big(x) if not places and x >= 1e6 else f'{x:,.{places}f}'
    def cell(films, key, places, adds):
        """What to print for one batch, and its mean per film if that says more."""
        if isinstance(key, tuple):
            pairs = [(x[key[0]] or 0, x[key[1]]) for x in films if x[key[1]]]
            rate = sum(a for a, _ in pairs) / sum(b for _, b in pairs) if pairs else None
            return ('—' if rate is None else f'{rate:.{places}f}' if places else f'{rate:.0%}'), None
        got = [x[key] for x in films if x[key] is not None]
        mean = sum(got) / len(got) if got else None
        return ('—' if not got else number(sum(got), places) if adds else 'mean ' + number(mean, places)), mean
    rows, both = [], [b.films if b else [] for b in (old, new)]
    for name, *rule in MEASURES:
        (was, before), (now, after) = (cell([f.facts for f in films], *rule) for films in both)
        if not re.search('[1-9]', was + now):
            continue
        places = max(rule[1], int(after is not None and after < 100))
        change = '' if before is None or after is None else f'{number(before, places)} → {number(after, places)}'
        rows.append([name, was, now, change + (f', {after / before - 1:+.0%}' if change and before else '')])
    lasting = lambda end: lambda films: mins(max(map(end, films)) - min(f.a for f in films), 0)
    def crowd(films):
        spans = [(j.start, j.b) for f in films for j in f.jobs if j.group in audit.BUILDS]
        return ' / '.join(mins(audit.clock(spans, others)) for others in range(3))
    def middle(films):
        copies = [j for f in films for j in f.copies if j.ok]
        halves = [[j.secs for j in copies if bool(j.shared[0]) == company] for company in (False, True)]
        return ' / '.join(f'{audit.median(half):.0f}' if half else '—' for half in halves)
    rows += [[name, *(show(films) if films else '—' for films in both), ''] for name, show in (
        ('First kickoff to the last first review, clock min', lasting(lambda f: f.rounds[0].b)),
        ('First kickoff to the last release, clock min', lasting(lambda f: f.b)),
        ('Clock min with 1+ / 2+ / 3+ builds of the batch running', crowd),
        ('Median passing full copy with no other build / with company, s', middle))]
    heads = [f"{named(b.parts)}, {count(len(b.films), 'film')}" if b else 'Nothing earlier' for b in (old, new)]
    return table(['Measure', *heads, 'Per film'], rows)


def baseline(columns, films, reports):
    """The rows earlier reports carry for one of the BASES tables, with this batch in bold below them.

    The newest report that has a film's row wins. The column names find the older rows, so keep them as they are."""
    head, rows = ['Film', *columns], {}
    for path in reports:
        for line in path.read_text(errors='replace').partition('| ' + ' | '.join(head) + ' |\n')[2].splitlines()[1:]:
            m = re.match(r'\| \**Part (\d+)', line)
            if not m:
                break
            rows.setdefault(int(m[1]), line.replace('**', ''))
    rows |= {f.n: '| ' + ' | '.join(f'**{c}**' for c in (f'Part {f.n}', *(told(f, cell) for cell in columns.values()))) + ' |' for f in films}
    return '\n'.join([table(head, []), *(rows[n] for n in sorted(rows))])


def reports(root):
    """The saved batch audits as (first part, last part, path), newest batch first."""
    found = ((re.fullmatch(r'AUDIT-(\d+)(?:-(\d+))?\.md', p.name), p) for p in (root/'benchmarks').glob('AUDIT-*.md'))
    return sorted(((int(m[1]), int(m[2] or m[1]), p) for m, p in found if m), reverse=True)


def unwritten(path):
    """How many places of a report still wait for somebody to write them, or None if there is no report yet."""
    return len(re.findall(r'\bWRITE\b', path.read_text(errors='replace'))) if path.is_file() else None


def advice(path):
    """The ranked changes an earlier report asked for."""
    text = path.read_text(errors='replace').rpartition('\n## Ranked savings')[2] if path else ''
    rows = [[c.strip() for c in line.strip('| ').split(' | ')] for line in re.findall(r'(?m)^\| *\d+ \|.*\|$', text)]
    return table(['#', 'Earlier recommendation', 'What it promised', 'In place?', 'What happened'],
                 [[row[0], row[1], cut(row[3], 220), 'WRITE', 'WRITE'] for row in rows if len(row) > 3]) if rows else (
        'WRITE: The earlier report has no ranked table. List its recommendations here.')


def changes(root, since, until):
    """Commits to the engine, tools and guides between two batches, as evidence of what was in place."""
    log = subprocess.run(['git', '-C', str(root), 'log', '--reverse', f'--since=@{int(since)}', f'--until=@{int(until)}', '--format=%h %ct %s',
                          '--', *(p.name for p in root.glob('*.md')), 'engine', 'kit', '../tools/corner'],
                         capture_output=True, text=True, timeout=30)
    rows = [line.split(' ', 2) for line in log.stdout.splitlines()]
    return '\n'.join(f"* {at(int(t), '%b %-d %H:%M')} `{sha}` {subject}" for sha, t, subject in rows) or '* Nothing was committed.'


def discrepancies(cfg, old, new):
    """What the records themselves say is odd or left out."""
    out = [f'**Part {n} could not be measured:** {why}.' for b in (new, old) if b for n, why in b.lost]
    found = productions(cfg, [f.n for f in new.films])
    for f in new.films:
        extra = sorted({*found[f.n]['codex']['prod'], *found[f.n]['claude']['prod']} - {t.id for t in f.threads})
        last = next((j.sha for j in reversed(f.copies) if j.ok), None)
        out += [f'Part {f.n}: {text}' for wrong, text in (
            (not f.released, 'no release was found in its production thread.'),
            (extra, f'production threads outside sessions.toml: {listed(extra)}.'),
            (f.later, f"{count(f.later, 'round')} after the release left out."),
            (f.outside, f"{count(len(f.outside), 'logged run')} outside its rounds: {listed(sorted({j.kind for j in f.outside}))}."),
            (len(f.threads) > 1, f'it was made in {len(f.threads)} threads.'),
            (f.sha and last and last != f.sha, f'the last passing copy {str(last)[:12]} is not the released {f.sha[:12]}.')) if wrong]
    for kind, word in (('plan', 'planning'), ('helper', 'helper')):
        aside = dict.fromkeys(f'`{sid}`' for f in new.films for sid in found[f.n]['goose'][kind])
        out += [f'Left out on purpose, {word} sessions: {listed(aside)}.'] if aside else []
    out += [f'Built during the same hours but not part of this batch: {listed(f"Part {n}" for n in sorted(new.near))}.'] if new.near else []
    return '\n'.join(f'{i}. {line}' for i, line in enumerate(out, 1)) or 'Nothing in the records.'


def evidence(f):
    """One film as a readable log: every message, call, job and compaction in order, then what stood out."""
    def ran(c, width=420):
        shells = ' ;; '.join(re.sub(r'export PATH=[^;]+;|cd /workspace/archive/python-corner/corner\s*(?:;|&&)', '', s.cmd) + f' [exit {s.rc}]' * bool(s.rc)
                             for s in c.shells)
        files = sorted({Path(name).name for p in c.patches for name in p.files})
        return cut(f"patch {', '.join(files)} " * bool(files) + (shells or c.src * (not files)), width)
    def call(c):
        size, out = (c.step.input / 1e3, c.step.output) if c.step else (0, 0)
        kind = c.typ + '+look' * c.also + f' {c.images} img' * bool(c.images)
        return f'{c.n:4} {c.think:6.1f} {c.wait:6.1f} {size:4.0f}k {out:5} {kind} | {ran(c)}'
    def job(j):
        took = f'{j.secs:.0f} s' + f' after {j.queued:.0f} s queued' * bool(j.queued)
        return f"JOB {j.kind} until {at(j.b, '%H:%M:%S')}, {took}, {cut(audit.reason(j), 300) or 'pass'} {j.stages or ''} {j.log or ''}"
    rows = [*((a.t, 'YOU ' + cut(a.text, 900)) for a in f.asks), *((x.t, 'AGENT ' + cut(x.text, 500)) for x in f.notes),
            *((r.b, 'REPLY ' + cut(r.reply, 900)) for r in f.rounds), *((x.a, f'COMPACTION {x.b - x.a:.0f} s') for x in f.folds),
            *((j.a, job(j)) for j in f.jobs), *((c.a, call(c)) for c in f.calls)]
    text = [(r.a - .002, f'\n== Round {r.n}, {called(f, r)}, {mins(r.secs)} min') for r in f.rounds]
    text += [(t, f"{at(t, '%H:%M:%S')} {line}") for t, line in rows]
    big_steps = sorted((s for s in f.steps if s.calls), key=lambda s: -s.carried)[:20]
    return '\n'.join([
        f'Part {f.n} · {f.title} · {mins(f.active)} active min · {listed(f"{t.backend} {t.id}" for t in f.threads)}',
        'Calls: clock, number, seconds of thinking before it, seconds it took, context, output tokens, main purpose | what ran',
        *(line for _, line in sorted(text, key=lambda x: x[0])), '\n== Longest thinking',
        *(f'call {c.n}, {c.think:.0f} s, {c.typ} | {ran(c, 200)}' for c in sorted(f.calls, key=lambda c: -c.think)[:12]),
        '\n== Carried longest: tokens added, tokens × steps',
        *(f'call {s.calls[0].n}, {s.added:,}, {big(s.carried)}, {s.content} | {ran(s.calls[0], 200)}' for s in big_steps),
        '\n== Own code by block: counted lines, new ones, estimated purpose',
        *(f'{x.file}:{x.a} {x.name} {x.size} {x.fresh} {x.why}' for x in f.code.blocks), ''])


def digest(old, new):
    """The batch in a screenful: a row per film, what the columns mean, and the change per film."""
    rows = [list(DIGEST), *([told(f, cell) for cell in DIGEST.values()] for f in new.films)]
    wide = [max(map(len, column)) for column in zip(*rows)]
    out = ['  '.join(c.rjust(w) for c, w in zip(row, wide)) for row in rows]
    out.append('active and round 1 in minutes, looks alone + with work, drafts and full copies failed of all, programming as share of output')
    if old and old.films:
        mean = lambda b, key: sum(f.facts[key] for f in b.films) / len(b.films)
        out.append(f'Per film since {named(old.parts)}: ' + ', '.join(
            f'{name} {mean(old, key):,.{p}f} → {mean(new, key):,.{p}f}' for name, key, p in (
                ('active', 'active', 1), ('round 1', 'first_round', 1), ('input M', 'input_m', 1), ('pure looks', 'looks', 0),
                ('own code', 'code', 0))))
    return out


def draft(cfg, root, old, new, before):
    """The report with every table filled in. What needs judgment is marked WRITE."""
    fs, seed = new.films, root/'benchmarks/CREW-BASELINE.md'
    known = [path for a, _, path in reports(root) if a < new.parts[0]] + [seed] * seed.is_file()
    start, meter = min(f.a for f in fs), sorted(m for f in fs for m in f.meter)
    blocks = dict(
        PARTS=named(new.parts), BEFORE=named(old.parts) if old else 'an earlier batch', RANGE=span(new.parts), NEXT=new.parts[-1] + 1,
        DATE=at(time.time(), '%Y-%m-%d'), COUNT=count(len(fs), 'film'),
        COMPARED='No earlier batch was measured to compare it with.' if not old else f'It is compared with {named(old.parts)}, ' + (
            f'[{before.name}]({before.name}).' if before else 'which have no report of their own.'),
        WHEN=f"{at(start, '%b %-d %H:%M')} to {at(max(f.b for f in fs), '%b %-d %H:%M')}",
        METER=f'The weekly Codex meter read {meter[0][1]:.0f}% at the start and {meter[-1][1]:.0f}% at the end. It counts all other use '
              'of the account too.' if meter else '',
        GLANCE=side('', fs, GLANCE), ROUNDS=rounds(fs), TIMELINES=timelines(fs), ACTIVITY=activity(fs), PHASES=phases(fs),
        LENGTHS=step_lengths(fs), COMMANDS=commands(fs), CHECKS=checks(fs), VOICES=voice_jobs(fs), BUILDS=builds(fs), LOOKS=looks(fs),
        PURPOSES=purposes(fs), TRIGGERS=triggers(fs), CARRIED=carried(fs), CUES=side('Said in cues', fs, CUES), HOOKS=hooks(fs), CODE=code(fs),
        PROGRAMMING=side('Writing code', fs, PROGRAMMING), RECURRING=recurring(root, new), LARGEST=largest(fs),
        DIFFERENCES=side('', fs, DIFFERENCES), COMPARISON=compare(old, new), ADVICE=advice(before),
        CHANGES=changes(root, max(f.b for f in old.films) if old and old.films else start - 86400, max(f.a for f in fs)),
        ODD=discrepancies(cfg, old, new), **{name: baseline(columns, fs, known) for name, columns in BASES.items()},
        SOURCES=table(['Film', 'Record', 'Released SHA-256'], [
            [f'Part {f.n}', listed(f'`{Path(t.path).name}`' for t in f.threads), f'`{f.sha[:12]}`'] for f in fs]))
    return re.sub(r'\{([A-Z]+)\}', lambda m: str(blocks[m[1]]), (TOOL_ROOT/'templates/audit-report.md').read_text())


def batch(cfg, root, parts):
    """These films measured together, each build with the seconds it shared with one and with two builds of other films."""
    films, lost = audit.measure(cfg, root, parts)
    near = audit.neighbours(root, films) if films else {}
    heavy = {n: [j for j in jobs if j.group in audit.BUILDS] for n, jobs in (*near.items(), *((f.n, f.jobs + f.outside) for f in films))}
    for f in films:
        for j in heavy[f.n]:
            j.others = [(n, o) for n, jobs in heavy.items() if n != f.n for o in jobs if o.start < j.b and o.b > j.start]
            spans = [(max(j.start, o.start), min(j.b, o.b)) for _, o in j.others]
            j.shared = audit.clock(spans), audit.clock(spans, 1)
        f.facts = facts(f)
    return Row(parts=parts, films=films, lost=lost, near=near)


def run(cfg, root, parts, against=None, save=False):
    """Measure a batch and the one before it. Writes to the cache folder, and a new report to benchmarks/ only if asked."""
    known = [(a, z) for a, z, _ in reports(root)]
    if not against:
        against = next((range(a, z + 1) for a, z in known if z < parts[0]), None)
    new = batch(cfg, root, parts)
    if not new.films:
        raise FailError('nothing to measure. ' + '. '.join(f'Part {n}: {why}' for n, why in new.lost))
    old = batch(cfg, root, list(against)) if against else None
    before = next((path for a, z, path in reports(root) if against and (a, z) == (against[0], against[-1])), None)
    folder = Path(cfg['limits']['cache_dir'])/f'audit-{span(parts)}'
    folder.mkdir(parents=True, exist_ok=True)
    folder.chmod(0o755)
    for f in new.films:
        place(folder, f'part{f.n}.txt', evidence(f).encode(), replace=True)
    text = draft(cfg, root, old, new, before)
    place(folder, 'report.md', text.encode(), replace=True)
    target, saved = root/f'benchmarks/AUDIT-{span(parts)}.md', False
    if save and not target.exists():
        place(target.parent, target.name, text.encode())
        saved = True
    return Row(new=new, old=old, folder=folder, target=target, saved=saved, before=before, text=text, lines=digest(old, new))
