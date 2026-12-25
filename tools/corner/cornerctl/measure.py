"""Numbers from the live scene: where people and things are, what its own checks say, and how loud it is.

Nothing here opens the GPU, takes the film's lock or writes a file, so all of it can run beside a build.
"""
import argparse
from functools import partial
import json

from . import looks
from .errors import CornerError, UsageError
from .previews import answer, names, scene


def _short(values):
    return [round(float(v), 3) for v in values]


def _spot(lens, point):
    """The pixel of a point in the delivered picture, or None when the picture does not show it."""
    import screening

    try:
        return [int(v) for v in screening.project(lens, point)]
    except ValueError:
        return None


def where(spec, who=None, at=(), bones=()):
    """Eyes, gaze, hands, props and anything a pose carries, in metres and in pixels, on each chosen frame."""
    import business
    import craft
    from ensemble import hands
    import numpy as np
    import screening

    play, _, current = scene()
    face, rows = screening.faces(play, craft), []
    points = {f'@{i}': np.array([float(v) for v in point.split(',')]) for i, point in enumerate(at, 1)}
    named = [k for k in who or () if k in business.things(play)]
    who = who and [k for k in who if k not in named]
    for f in looks.choose(spec, play.N, names(play)):
        lens, shot, seen = play.lenses[f], play.cut[f]['id'], {}
        for k in dict.fromkeys([*(who or ()), *play.cut[f]['visible']]):
            try:
                seen[k] = face(k, f)
            except (ValueError, KeyError):
                continue
        for k in play.cut[f]['visible'] if who is None else who:
            pose, row = play.pose(k, f), dict(frame=f, shot=shot, actor=k)
            if k in seen:
                targets = {**{j: other['centre'] for j, other in seen.items() if j != k}, **points}
                row.update(eyes=_short(seen[k]['centre']), px=_spot(lens, seen[k]['centre']),
                           looks={j: round(screening.sightline(seen[k], to), 1) for j, to in targets.items()})
            solved = pose.get('P') or {}
            if 'wrist.L' in solved:
                grips = {side: hands.grip(pose, side) for side in 'LR'}
                row['hands'] = {side: dict(at=_short(grip), px=_spot(lens, grip)) for side, grip in grips.items()}
            row['carries'] = {name: dict(at=_short(v[0]), px=_spot(lens, v[0])) for name, v in pose.items()
                              if isinstance(v, tuple) and len(v) == 2 and np.shape(v[0]) == (3,) and np.shape(v[1]) == (3, 3)}
            row['bones'] = {name: dict(at=_short(solved[name]), px=_spot(lens, solved[name])) for name in bones if name in solved}
            rows.append(row)
        rows += [dict(frame=f, shot=shot, point=name, px=_spot(lens, point)) for name, point in points.items()]
        props = business.places(play, f, None if who is None else named)
        if props:
            rows.append(dict(frame=f, shot=shot, props={k: dict(at=_short(v), px=_spot(lens, v)) for k, v in props.items()}))
    return dict(rows=rows, current=current)


def _attempt(call):
    """What a check says in words, instead of an exception that would end the others."""
    import directed

    try:
        return call(), None
    except (ValueError, KeyError, IndexError, AssertionError, TypeError) as exc:
        return None, directed.explain(exc)


def _aims(play, craft, wanted):
    """Eyelines over their limit, one line for each actor and target."""
    import screening

    rows = [r for r in screening.aims(play, craft, screening.faces(play, craft)) if r['frame'] in wanted]
    wrong = {}
    for r in rows:
        if r['angle'] >= r['limit']:
            wrong.setdefault((r['actor'], r['at'], r['limit']), []).append(r)
    lines = []
    for (actor, target, limit), found in wrong.items():
        worst = max(found, key=lambda r: r['angle'])
        lines.append(f"{actor} looks past {target} on frames {found[0]['frame']} to {found[-1]['frame']}, "
                     f"worst {worst['angle']:.1f} degrees at {worst['frame']}, limit {limit}")
    return len(rows), lines


def trial(spec=None):
    """Every check of the scene that needs neither sound nor a movie. One failure never hides the next."""
    import craft
    import mesh_checks
    import movie as films
    import production
    import screening

    play, track, current = scene()
    frames = looks.choose(spec, play.N, names(play)) if spec else None
    wanted = set(range(play.N) if frames is None else frames)
    hidden = getattr(craft, 'HIDDEN', {})
    shots = [s for s in play.shots if s['id'] not in hidden and wanted & set(range(s['start'], s['end']))]
    calls = dict(story=partial(production.story, play),
                 eyelines=partial(_aims, play, craft, wanted),
                 subtitles=partial(screening.covered, play, track, screening.faces(play, craft), hidden),
                 **{f"faces {s['id']}": partial(screening.opened, play, craft, s) for s in shots})
    answers = dict(zip(calls, films.apart([partial(_attempt, call) for call in calls.values()])))
    failed = [f'{name.split()[0]}: {error}' for name, (_, error) in answers.items() if error]
    aims, covered = answers['eyelines'][0] or (0, []), answers['subtitles'][0] or []
    failed += [f'eyelines: {line}' for line in aims[1]]
    advice = [f"a subtitle covers {row['actor']}'s face in {row['shot']} at frame {row['frame']}, "
              + (f'"subtitles": {row["place"]} on that shot frees it' if row['place'] else 'no height is free there')
              for row in covered if row['shot'] in {s['id'] for s in shots}]
    (surveyed, error) = _attempt(partial(production.survey, play, frames))
    if error:
        failed.append(f'clearance: {error}')
    else:
        report, warnings = surveyed
        failed += [f"clearance: {case['text']}" for case in mesh_checks.cases(report)]
        advice += warnings
    done = [f'{aims[0]} eyeline frames', f'{len(shots)} shots with every face in view']
    if not error:
        done.append(f"{report['pairs']} declared contacts on {report['frames']} frames")
    return dict(failed=failed, advice=advice, checked=done, current=current)


def levels(spec=None):
    """How loud each stem is under each line, or over the spans asked for, in dB below full scale."""
    from math import log10
    from scipy.io import wavfile
    import directed
    import soundstage

    play, _, current = scene()
    known = {**names(play), **{e['id']: (e['start'], e['end']) for e in play.events}}
    if spec:
        try:
            spans = {part: known.get(part) or tuple(int(v) for v in part.split(':')) for part in spec.split(',')}
        except ValueError:
            raise UsageError(f"choose lines, shots or START:END from {', '.join(known)[:150]}") from None
        if not all(len(span) == 2 and 0 <= span[0] < span[1] <= play.N for span in spans.values()):
            raise UsageError('expected START:END within the film')
    else:
        spans = {e['id']: known[e['id']] for e in play.events}
    stems = {k: wavfile.read(soundstage.AUDIO/f'{k}.wav', mmap=True)[1] for k in (*soundstage.STEMS, 'premix')}
    rows = []
    for name, (a, b) in spans.items():
        part = {k: x[a*1600:b*1600] for k, x in stems.items()}
        under = soundstage.db(part['premix'] - part['dialogue'])
        rows.append(dict(name=name, start=a, end=b, **{k: soundstage.db(part[k]) for k in soundstage.STEMS}, under=under,
                         leads=round(soundstage.db(part['dialogue']) - under, 1),
                         peak=round(20 * log10(max(1e-8, float(abs(part['premix']).max()))), 1)))
    try:
        directed.prepared()
        current = True
    except (CornerError, ValueError, KeyError, OSError):
        current = False
    return dict(rows=rows, current=current)


def take(key):
    """When each word of each alternative begins, and where it is silent for a tenth of a second or more, in frames."""
    import sound
    import subtitles
    import voicebank

    rows = []
    for option in json.loads(voicebank.OPTIONS.read_bytes())[key]:
        event = option['event']
        x, words = sound.wav(event['path']), event['text'].split()
        if option.get('words'):
            begin, error = [(at, None) for at in option['words']], None
        else:
            begin, error = _attempt(partial(subtitles.starts, x, words))
        rows.append(dict(words=[] if error else [[round(at * 30), word] for (at, _), word in zip(begin, words)],
                         silent=[[round(a * 30), round(b * 30)] for _, a, b in subtitles.pauses(x)[0] if b - a >= .1]))
    return dict(rows=rows, current=True)


def main(argv=None):
    parser = argparse.ArgumentParser(prog='measure')
    parser.add_argument('what', choices=('where', 'trial', 'levels', 'take'))
    parser.add_argument('spec', nargs='?')
    parser.add_argument('--on')
    parser.add_argument('--at', action='append', default=[])
    parser.add_argument('--bone')
    args = parser.parse_args(argv)
    if args.what == 'where':
        answer(partial(where, args.spec, args.on.split(',') if args.on else None, args.at,
                       args.bone.split(',') if args.bone else ()))
    else:
        answer(partial(dict(trial=trial, levels=levels, take=take)[args.what], args.spec))


if __name__ == '__main__':
    main()
