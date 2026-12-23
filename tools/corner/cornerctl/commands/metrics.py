"""metrics command: reproduce the measured baseline and report fresh numbers."""

import json
import re
import time
import tomllib
from pathlib import Path

from ..contract import Result
from ..errors import FailError, UsageError, EnvError
from ..sources import claude, codex, goose
from ..util import iso_utc, parse_minute

NAME = 'metrics'
HELP = 'baseline KPIs, discovery and --write'
EXAMPLES = [
    ('corner metrics --episodes 5-12', 'KPIs versus the baseline'),
    ('corner metrics --episodes 25 --write', 'append the episode to metrics/episodes.jsonl'),
    ('corner metrics --discover 14', 'find the sessions of an episode'),
]

COMPARE_FIELDS = ['prod_calls', 'prod_input_M', 'prod_active_min', 'busy_h', 'human_msgs']


def add_arguments(parser):
    parser.add_argument('--episodes', help='episode or range, for example 5-10 or 11')
    parser.add_argument('--discover', type=int, metavar='N',
                        help='list candidate sessions for episode N')
    parser.add_argument('--write', action='store_true',
                        help='append one JSON line per episode to metrics/episodes.jsonl')
    return parser


def parse_episodes(text):
    if not text:
        return None
    text = str(text).strip()
    m = re.fullmatch(r'(\d+)(?:\s*-\s*(\d+))?', text)
    if not m:
        raise UsageError('--episodes must look like 5-10 or 11')
    a = int(m.group(1))
    b = int(m.group(2) or a)
    if b < a:
        raise UsageError('--episodes range is reversed')
    if b - a > 50:
        raise UsageError('--episodes range is too wide')
    return list(range(a, b + 1))


def load_sessions(path):
    p = Path(path)
    if not p.is_file():
        raise EnvError(f'metrics sessions config is missing: {p}')
    with open(p, 'rb') as handle:
        return tomllib.load(handle)


def _window_bounds(cfg_toml, episode, now=None):
    windows = cfg_toml.get('windows') or {}
    key = f'P{episode}'
    if key not in windows:
        raise FailError(f'no window start for part {episode} in sessions.toml')
    w0 = parse_minute(windows[key])
    starts = {}
    for name, value in windows.items():
        m = re.fullmatch(r'P(\d+)', name)
        if m:
            starts[int(m.group(1))] = parse_minute(value)
    later = [starts[e] for e in starts if e > episode]
    w1 = min(later) if later else (now if now is not None else time.time())
    return int(w0), int(w1)


def _baseline_for(baseline, episode):
    if not baseline:
        return None
    return (baseline.get('episodes') or {}).get(f'P{episode}')


def _baseline_poll(baseline, episode):
    if not baseline:
        return None
    entry = (baseline.get('token_attribution_input_by_trigger') or {}).get(f'P{episode}')
    if entry and entry.get('poll_wait'):
        return entry['poll_wait'].get('share')
    return None


def _pct(value, base):
    if base in (None, 0) or value is None:
        return None
    return round((value - base) / float(base) * 100.0, 1)


def _ids(section):
    value = (section or {}).get('prod', [])
    return [value] if isinstance(value, str) else value


def _production(cfg, entry):
    sessions = entry.get('sessions', {})
    summaries, ids, seen = [], {}, set()
    for backend in ('codex', 'claude'):
        directory = cfg['metrics'][backend + '_dir']
        for sid in _ids(sessions.get(backend)):
            path = (codex.find_rollout(directory, sid) if backend == 'codex'
                    else claude.find_transcript(directory, sid))
            if not path:
                raise EnvError(f'{backend} session missing or ambiguous: {sid}')
            if str(path) in ids:
                raise FailError(f'duplicate production session {sid}')
            ids[str(path)] = sid
            summary = (codex.summarize(path, cache_dir=cfg['limits']['cache_dir'])
                       if backend == 'codex' else claude.summarize(path, seen))
            if not summary['calls']:
                raise FailError(f'no distinct usage records in {sid}')
            summaries.append((backend, summary))
    if not summaries:
        raise FailError('no production sessions in sessions.toml')

    # Only remove confirmed suspension intervals from wall-clock measurements.
    # Do not subtract them a second time from backend durations.
    try:
        sleep = sorted((codex._dt(a), codex._dt(b)) for a, b in entry.get('sleep', []))
    except (TypeError, ValueError):
        raise FailError('invalid sleep intervals in sessions.toml') from None
    if any(a is None or b is None or b <= a or (i and a < sleep[i-1][1])
           for i, (a, b) in enumerate(sleep)):
        raise FailError('expected non-overlapping sleep intervals in sessions.toml')

    def excluded(a, b):
        return sum(goose.overlap(a, b, x, y) for x, y in sleep)

    def total(field):
        return sum(s.get(field, 0) for _, s in summaries)

    intervals = sorted((i for _, s in summaries for i in s['intervals']), key=lambda i: i[0])
    durations = [seconds if seconds is not None else b-a-excluded(a, b)
                 for a, b, seconds in intervals]
    gaps = [[iso_utc(a), iso_utc(b)] for _, s in summaries for a, b in s.get('long_gaps', [])
            if b-a-excluded(a, b) >= 900]
    inp = total('input_tokens')
    poll_supported = all(backend == 'codex' for backend, _ in summaries)
    return dict(prod_session=list(ids.values())[0], prod_sessions=list(ids.values()),
                backends=sorted({b for b, _ in summaries}),
                models=sorted({m for _, s in summaries for m in s['models']}),
                prod_calls=total('calls'), prod_input_M=round(inp / 1e6, 2),
                prod_input_tokens=inp, prod_output_tokens=total('output_tokens'),
                prod_cached_tokens=total('cached_tokens'), cache_write_tokens=total('cache_write_tokens'),
                reasoning_tokens=total('reasoning_tokens'),
                prod_cached_M=round(total('cached_tokens') / 1e6, 2),
                prod_output_k=round(total('output_tokens') / 1000, 1),
                prod_peak_ctx_k=round(max(s['peak_context'] for _, s in summaries) / 1000, 1),
                prod_active_min=round(sum(durations) / 60, 1),
                prod_turns=len(intervals), prod_turn_minutes=[round(d / 60, 1) for d in durations],
                backend_timed_turns=sum(s is not None for _, _, s in intervals),
                wall_minus_active_min=round((sum(b-a for a,b,_ in intervals)-sum(durations))/60, 1),
                background_wait_min=round(total('waiting') / 60, 1),
                incomplete=any(s['incomplete'] for _, s in summaries), review_gaps=gaps,
                compactions=total('compactions'),
                poll_calls=total('poll_calls') if poll_supported else None,
                poll_share=round(total('poll_tokens')/inp, 3) if poll_supported and inp else None,
                poll_input_M=round(total('poll_tokens') / 1e6, 2) if poll_supported else None,
                tool_calls=sum(sum(s['tool_calls'].values()) for _, s in summaries),
                read_calls=total('read_calls'), read_text_bytes=total('read_bytes'),
                read_input_M=round(total('read_tokens') / 1e6, 2))


def compute_episode(cfg, cfg_toml, baseline, goose_data, merged, episode, now=None):
    key = f'P{episode}'
    entry = (cfg_toml.get('episodes') or {}).get(key)
    if not entry:
        raise FailError(f'no session mapping for part {episode} in sessions.toml')
    computed = dict(ep=key, **_production(cfg, entry))
    if key in cfg_toml.get('windows', {}):
        # Keep the original all-workspace window method for the Dec 14 baseline only.
        prod_times = [t for sid in _ids(entry['sessions'].get('goose'))
                      for t in goose_data.get(sid, {}).get('times', [])]
        # Close the last historical window instead of accumulating all future work.
        end = max(prod_times)+1 if prod_times else now
        w0, w1 = _window_bounds(cfg_toml, episode, now=end)
        window = goose.window_stats(goose_data, merged, w0, w1)
        computed.update(window_start=iso_utc(w0), window_end=iso_utc(w1), scope='workspace')
    else:
        prod = _ids(entry['sessions'].get('goose'))
        data = {sid: goose_data[sid] for sid in prod if sid in goose_data}
        if len(data) != len(prod):
            raise EnvError(f'missing Goose session for {key}')
        window = (goose.window_stats(data, goose.merged_busy_intervals(data), 0, float('inf'))
                  if prod else dict(busy_h=None, human=None))
        computed['scope'] = 'production'
    computed.update(busy_h=window['busy_h'], human_msgs=window['human'])
    base = _baseline_for(baseline, episode)
    base_poll = _baseline_poll(baseline, episode)
    deltas = {}
    baselines = {}
    if base:
        for field in COMPARE_FIELDS:
            if field in base:
                baselines[field] = base[field]
                deltas[field] = _pct(computed.get(field), base[field])
        if base_poll is not None:
            baselines['poll_share'] = base_poll
            deltas['poll_share'] = _pct(computed.get('poll_share'), base_poll)
    partial = bool(base and base.get('partial'))
    return {
        'episode': episode, 'computed': computed,
        'baseline': baselines, 'deltas_pct': deltas,
        'baseline_partial': partial,
    }


def _fmt_line(item):
    ep = item['episode']
    c = item['computed']
    d = item['deltas_pct']
    b = item['baseline']

    def pair(field, fmt):
        value = c.get(field)
        if value is None:
            return '-'
        text = format(value, fmt)
        if field in d and d[field] is not None:
            text += f" ({d[field]:+.1f}%)"
        return text

    poll = c.get('poll_share')
    poll_text = f"{poll:.3f}" if poll is not None else '-'
    if 'poll_share' in d and d['poll_share'] is not None:
        poll_text += f" ({d['poll_share']:+.1f}%)"
    note = ' (baseline partial)' if item.get('baseline_partial') else ''
    warning = ' (partial)' if c['incomplete'] else ''
    if c['review_gaps']:
        warning += ' (review long gaps in --json)'
    return (f"P{ep} calls {pair('prod_calls', 'd')} input_M {pair('prod_input_M', '.2f')} "
            f"active_min {pair('prod_active_min', '.1f')} busy_h {pair('busy_h', '.2f')} "
            f"human {pair('human_msgs', 'd')} poll {poll_text} reads ~{c['read_calls']} "
            f"{','.join(c['models'] or c['backends'])}{note}{warning}")


def compute_all(cfg, episodes):
    cfg_toml = load_sessions(cfg['metrics']['sessions'])
    baseline = None
    bpath = Path(cfg['metrics']['baseline'])
    if bpath.is_file():
        baseline = json.loads(bpath.read_text())
    ids = None
    if not any(f'P{ep}' in cfg_toml.get('windows', {}) for ep in episodes):
        ids = {sid for ep in episodes for sid in _ids(
            cfg_toml.get('episodes', {}).get(f'P{ep}', {}).get('sessions', {}).get('goose'))}
    data = {}
    if ids is None or ids:
        conn = goose.connect(cfg['metrics']['goose_db'])
        try:
            data = goose.load_window_data(conn, cfg['metrics'].get('goose_cutoff', '2026-12-12 22:00'), ids)
        finally:
            conn.close()
    merged = goose.merged_busy_intervals(data)
    results = [compute_episode(cfg, cfg_toml, baseline, data, merged, ep)
               for ep in episodes]
    return results, cfg_toml


def _write_episodes(cfg, items):
    path = Path(cfg['metrics']['episodes_jsonl'])
    path.parent.mkdir(parents=True, exist_ok=True)
    now = iso_utc()
    with open(path, 'a') as handle:
        for item in items:
            payload = {'at': now, **{k: v for k, v in item.items()}}
            handle.write(json.dumps(payload, separators=(',', ':')) + '\n')
    return path


def _discover_match(text, n):
    if not text or text.startswith('You are labelling steps of your own earlier work'):
        return False
    if re.search(rf'(plan|make|produce|implement).*corner.*part\s*{n}\b', text, re.I):
        return True
    if re.search(rf'corner[/\\]+(?:episodes[/\\]+)?part\s*{n}\b', text, re.I):
        return True
    if re.search(rf'\bpart\s*{n}\b', text, re.I) and re.search(
            r'(PLAN_NEXT\.md|corner/part|part\s*%d\b.*PROMPT\.md)' % n, text, re.I):
        return True
    return False


def _discover(n, ctx):
    cfg = ctx.cfg
    conn = goose.connect(cfg['metrics']['goose_db'])
    try:
        data = goose.load_window_data(conn, cfg['metrics'].get('goose_cutoff', '2026-12-12 22:00'))
    finally:
        conn.close()
    goose_groups = {'plan': [], 'prod': [], 'helper': []}
    for sid, entry in data.items():
        name = entry.get('name') or ''
        first = goose.first_human_text(entry)
        if first.startswith('You are labelling steps of your own earlier work'):
            continue
        if not (_discover_match(name, n) or _discover_match(first, n)):
            continue
        hay = (name + ' ' + first).lower()
        if 'plan' in hay or 'plan_next' in hay:
            goose_groups['plan'].append(sid)
        elif ('make' in hay or 'produce' in hay or 'implement' in hay
              or 'prompt.md' in hay):
            goose_groups['prod'].append(sid)
        else:
            goose_groups['helper'].append(sid)

    index = codex.load_index(cfg['metrics']['codex_index'])
    codex_groups = {'plan': [], 'prod': [], 'helper': []}
    matched_ids = set()
    for item in reversed(index):
        sid = item.get('id')
        thread = item.get('thread_name') or ''
        if sid and _discover_match(thread, n):
            matched_ids.add(sid)
            low = thread.lower()
            if low.startswith('plan') or 'plan ' in low[:12]:
                codex_groups['plan'].append(sid)
            elif low.startswith('preplan'):
                codex_groups['helper'].append(sid)
            elif 'make' in low or 'produce' in low or 'implement' in low:
                codex_groups['prod'].append(sid)
            else:
                codex_groups['helper'].append(sid)
    # Replayed Codex threads can start with a large context dump mentioning
    # several films. Match the first turn to a mapped Goose production message.
    times = [t for sid in goose_groups['prod'] for t, _ in data[sid]['human']]
    claude_groups = {'plan': [], 'prod': [], 'helper': []}
    starts = {}
    for path in Path(cfg['metrics']['claude_dir']).glob('*.jsonl'):
        timestamp, first = claude.first_prompt(path)
        if _discover_match(first, n):
            starts[path.stem] = timestamp if timestamp is not None else float('inf')
            key = 'plan' if first.lower().startswith('plan ') else (
                'prod' if re.search(r'make |produce|implement|PROMPT\.md', first, re.I) else 'helper')
            claude_groups[key].append(path.stem)
    for path in Path(cfg['metrics']['codex_dir']).glob('**/rollout-*.jsonl'):
        sid = codex.session_id_from_path(path)
        first = codex.first_user_message(path)
        if first.startswith('Conversation context from goose'):
            with open(path, errors='replace') as stream:
                for line in stream:
                    if 'task_started' not in line:
                        continue
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    if row.get('payload', {}).get('type') == 'task_started':
                        start = codex._dt(row.get('timestamp'))
                        if start and any(abs(start-t) < 5 for t in times):
                            codex_groups['prod'].append(sid)
                        break
        elif first and _discover_match(first, n) and sid not in matched_ids:
            low = first.lower()
            if 'plan_next' in low or 'planning session' in low or low.startswith('plan '):
                codex_groups['plan'].append(sid)
            elif ('implement' in low or 'make ' in low or 'produce' in low or 'prompt.md' in low):
                codex_groups['prod'].append(sid)
            else:
                codex_groups['helper'].append(sid)

    lines = [f'discover P{n} • check session IDs before saving']
    toml_lines = []
    for backend, groups in [('goose', goose_groups), ('codex', codex_groups), ('claude', claude_groups)]:
        toml_lines.append(f'[episodes.P{n}.sessions.{backend}]')
        for key, vals in groups.items():
            vals[:] = sorted(set(vals), key=lambda sid: (starts.get(sid, 0), sid))
            if vals:
                value = vals[0] if backend == 'codex' and key == 'prod' and len(vals) == 1 else vals
                toml_lines.append(f'{key} = ' + json.dumps(value))
        if not any(groups.values()):
            toml_lines.append(f'# no matching {backend} sessions')
        toml_lines.append('')
    lines.extend(toml_lines)
    lines.append('paste the TOML block into ' + str(cfg['metrics']['sessions']))
    data_out = {'episode': n, 'goose': goose_groups, 'codex': codex_groups, 'claude': claude_groups,
                'toml': '\n'.join(toml_lines)}
    return Result(cmd=NAME, episode=n, summary=lines, data=data_out,
                  max_lines=ctx.cfg['limits']['metrics_lines'])


def run(args, ctx):
    cfg = ctx.cfg
    if args.discover is not None:
        return _discover(args.discover, ctx)
    nums = parse_episodes(args.episodes)
    if nums is None:
        cfg_toml = load_sessions(cfg['metrics']['sessions'])
        eps = []
        for name in (cfg_toml.get('episodes') or {}):
            m = re.fullmatch(r'P(\d+)', name)
            if m:
                eps.append(int(m.group(1)))
        if not eps:
            raise FailError('no episodes in metrics/sessions.toml')
        nums = [max(eps)] if not args.write else sorted(eps)
    items, _cfg_toml = compute_all(cfg, nums)
    summary = [_fmt_line(item) for item in items]
    data = {
        'episodes': {str(item['episode']): item for item in items},
        'baseline': cfg['metrics']['baseline'],
    }
    if args.write:
        path = _write_episodes(cfg, items)
        summary.append(f'wrote {len(items)} episode line(s) to {path}')
        data['wrote'] = str(path)
    next_hint = f"corner metrics --episodes {nums[-1]}-{nums[-1]} --json"
    return Result(cmd=NAME, summary=summary, data=data,
                  max_lines=cfg['limits']['metrics_lines'], next=[next_hint])
