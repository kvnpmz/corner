"""Run the blind battery from trials.json through listen.AppServer and score it.

Each clip is copied to a fresh random name in a neutral folder for every trial,
because Codex shows the model each audio file's path.
"""

import argparse
import json
import secrets
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from listen import AppServer

STAGE = Path('/tmp/listen')


def norm(text):
    return (text or '').replace('\u2019', "'").strip(' .,?!;:"').lower()


def score(trial, answer):
    truth = trial['truth']
    if answer is None:
        return None
    test = trial['test']
    if test == 'beep count':
        return answer.get('count') == truth['count']
    if test in ('inserted pause', 'natural pause'):
        if answer.get('long_pause') != truth['long_pause']:
            return False
        return not truth['long_pause'] or norm(answer.get('word_before_pause')) == truth['word_before_pause']
    if test == 'emphasis A/B':
        return norm(answer.get('word')) == truth['word'] and answer.get('prominent_in') == truth['prominent_in']
    if test == 'emphasised word':
        return norm(answer.get('word')) == truth['word']
    if test == 'glitch':
        if answer.get('glitch') != truth['glitch']:
            return False
        return not truth['glitch'] or norm(answer.get('word')) == truth['word']
    if test == "she's verbatim":
        return norm(answer.get('first_word')) == truth['first_word']
    if test == 'sung or spoken':
        return None if truth['delivery'] is None else answer.get('delivery') == truth['delivery']
    if test == 'supplied transcript':
        return answer.get('accurate') == truth['accurate']
    key = next(iter(truth))
    return answer.get(key) == truth[key] if key in answer else None


def stage(trial, run):
    folder = STAGE / run
    folder.mkdir(parents=True, exist_ok=True)
    staged = []
    for rel in trial['clips']:
        target = folder / f'{secrets.token_hex(5)}.wav'
        shutil.copyfile(HERE / rel, target)
        staged.append(str(target))
    return staged


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--only', nargs='*', help='trial id prefixes')
    parser.add_argument('--parallel', type=int, default=4)
    parser.add_argument('--effort', default='medium')
    parser.add_argument('--label', default='battery')
    args = parser.parse_args()
    trials = json.loads((HERE / 'trials.json').read_text())
    if args.only:
        trials = [t for t in trials if any(t['id'].startswith(p) for p in args.only)]
    run = time.strftime('%Y%m%dT%H%M%S') + '-' + secrets.token_hex(2)
    jobs = []
    for trial in trials:
        trial['staged'] = stage(trial, run)
        jobs.append(dict(prompt=trial['prompt'], audio=trial['staged'], schema=trial['schema'], effort=args.effort))
    server = AppServer()
    began = time.time()
    try:
        session = server.start()
        limits_before = server.limits()
        results = server.ask_many(jobs, parallel=args.parallel)
        limits_after = server.limits()
    finally:
        log = server.close()
        shutil.rmtree(STAGE / run, ignore_errors=True)
    out = HERE / 'results' / f'{args.label}-{run}.jsonl'
    tally = defaultdict(lambda: [0, 0])
    with out.open('w') as handle:
        for trial, result in zip(trials, results):
            verdict = score(trial, result.get('answer')) if result['status'] == 'completed' else None
            row = dict(id=trial['id'], block=trial['block'], test=trial['test'], truth=trial['truth'],
                       staged=[Path(p).name for p in trial['staged']], verdict=verdict, answer=result.get('answer'),
                       text=result['text'], status=result['status'], errors=result['errors'], warnings=result['warnings'],
                       wall_s=result['wall_s'], first_delta_s=result['first_delta_s'], duration_ms=result['duration_ms'],
                       usage=result['usage'], meta=trial.get('meta'))
            handle.write(json.dumps(row) + '\n')
            if verdict is not None:
                tally[trial['test']][0] += bool(verdict)
                tally[trial['test']][1] += 1
            mark = {True: 'PASS', False: 'FAIL', None: '----'}[verdict]
            print(f"{mark} {trial['id']:16s} {json.dumps(result.get('answer') or result['text'] or result['errors'])[:150]}")
    summary = dict(run=run, label=args.label, session=session, trials=len(trials), parallel=args.parallel,
                   effort=args.effort, seconds=round(time.time() - began, 1), limits_before=limits_before,
                   limits_after=limits_after, tally={k: f'{v[0]}/{v[1]}' for k, v in tally.items()},
                   stderr_errors=[line[-300:] for line in log.splitlines() if 'ERROR' in line and 'bubblewrap' not in line][:20])
    (HERE / 'results' / f'{args.label}-{run}.summary.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
