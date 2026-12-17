"""metrics command: reproduce the measured baseline and report fresh numbers."""

import datetime
import json
import re
import time
import tomllib
from pathlib import Path

from ..contract import Result
from ..errors import FailError, UsageError, EnvError
from ..sources import codex, goose
from ..util import iso_utc, parse_minute

NAME = 'metrics'
HELP = 'baseline KPIs, discovery and --write'
EXAMPLES = [
    ('corner metrics --episodes 5-13', 'KPIs versus the baseline'),
    ('corner metrics --episodes 13 --write', 'append the episode to metrics/episodes.jsonl'),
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


def compute_episode(cfg, cfg_toml, baseline, goose_data, merged, episode, now=None):
    key = f'P{episode}'
    entry = (cfg_toml.get('episodes') or {}).get(key)
    if not entry:
        raise FailError(f'no session mapping for part {episode} in sessions.toml')
    sessions = entry.get('sessions') or {}
    prod = (sessions.get('codex') or {}).get('prod')
    if isinstance(prod, list):
        prod = prod[0] if prod else None
    if not prod:
        raise FailError(f'no Codex production session for part {episode}')
    rollout = codex.find_rollout(cfg['metrics']['codex_dir'], prod)
    if not rollout:
        raise EnvError(f'Codex rollout not found for session {prod}')
    summary = codex.summarize(rollout, cache_dir=cfg['limits']['cache_dir'])
    w0, w1 = _window_bounds(cfg_toml, episode, now=now)
    window = goose.window_stats(goose_data, merged, w0, w1)

    computed = {
        'ep': key,
        'prod_calls': summary['calls'],
        'prod_input_M': round(summary['input_tokens'] / 1e6, 2),
        'prod_active_min': int(round(summary['active_seconds'] / 60.0)),
        'prod_turns': summary['turns'],
        'prod_turn_minutes': summary['turn_minutes'],
        'prod_cached_M': round(summary['cached_tokens'] / 1e6, 2),
        'prod_output_k': int(round(summary['output_tokens'] / 1000.0)),
        'prod_peak_ctx_k': int(round(summary['peak_context'] / 1000.0)),
        'compactions': summary['compactions'],
        'poll_share': round(summary['poll_share'], 3),
        'poll_calls': summary['poll_calls'],
        'poll_input_M': round(summary['poll_tokens'] / 1e6, 2),
        'busy_h': window['busy_h'],
        'human_msgs': window['human'],
        'prod_session': prod,
        'window_start': iso_utc(w0),
        'window_end': iso_utc(w1),
    }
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
    return (f"P{ep} calls {c['prod_calls']} ({d.get('prod_calls', 0):+.1f}%) "
            f"input_M {c['prod_input_M']} ({d.get('prod_input_M', 0):+.1f}%) "
            f"active_min {c['prod_active_min']} ({d.get('prod_active_min', 0):+.1f}%) "
            f"busy_h {c['busy_h']:.2f} ({d.get('busy_h', 0):+.1f}%) "
            f"human {c['human_msgs']} ({d.get('human_msgs', 0):+.1f}%) "
            f"poll {poll_text}{note}")


def compute_all(cfg, episodes):
    cfg_toml = load_sessions(cfg['metrics']['sessions'])
    baseline = None
    bpath = Path(cfg['metrics']['baseline'])
    if bpath.is_file():
        baseline = json.loads(bpath.read_text())
    conn = goose.connect(cfg['metrics']['goose_db'])
    try:
        data = goose.load_window_data(conn, cfg['metrics'].get('goose_cutoff', '2026-12-12 22:00'))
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
    if not text:
        return False
    if re.search(rf'(plan|make|produce|implement).*corner.*part\s*{n}\b', text, re.I):
        return True
    if re.search(rf'corner[/\\]+part\s*{n}\b', text, re.I):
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
    earliest = None
    for sid, entry in data.items():
        name = entry.get('name') or ''
        first = goose.first_human_text(entry)
        if not (_discover_match(name, n) or _discover_match(first, n)):
            continue
        created = entry.get('created_at') or ''
        if created and (earliest is None or created < earliest):
            earliest = created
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
    for path in codex.recent_rollout_paths(cfg['metrics']['codex_dir'], hours=48)[:80]:
        sid = codex.session_id_from_path(path)
        if sid in matched_ids:
            continue
        first = codex.first_user_message(path)
        if first and _discover_match(first, n):
            matched_ids.add(sid)
            low = first.lower()
            if 'plan_next' in low or 'planning session' in low or low.startswith('plan '):
                codex_groups['plan'].append(sid)
            elif ('implement' in low or 'make ' in low or 'produce' in low
                  or 'prompt.md' in low):
                codex_groups['prod'].append(sid)
            else:
                codex_groups['helper'].append(sid)

    for groups in (goose_groups, codex_groups):
        for key in groups:
            seen = []
            for value in groups[key]:
                if value not in seen:
                    seen.append(value)
            groups[key] = seen

    lines = [f"discover P{n}"]
    toml_lines = []
    if earliest:
        stamp = earliest[:16] if len(earliest) >= 16 else earliest
        toml_lines.append('[windows]')
        toml_lines.append(f'P{n} = "{stamp}"')
        toml_lines.append('')
    toml_lines.append(f'[episodes.P{n}.sessions.goose]')
    for key in ('plan', 'prod', 'helper'):
        vals = goose_groups[key]
        if vals:
            toml_lines.append(f'{key} = ' + json.dumps(vals))
    if not any(goose_groups.values()):
        toml_lines.append('# no matching Goose sessions')
    toml_lines.append('')
    toml_lines.append(f'[episodes.P{n}.sessions.codex]')
    if codex_groups['prod']:
        toml_lines.append(f'prod = "{codex_groups["prod"][0]}"')
    for key in ('plan', 'helper'):
        vals = codex_groups[key]
        if vals:
            toml_lines.append(f'{key} = ' + json.dumps(vals))
    if not any(codex_groups.values()):
        toml_lines.append('# no matching Codex sessions')

    lines.extend(toml_lines)
    lines.append('paste the TOML block into ' + str(cfg['metrics']['sessions']))
    data_out = {'episode': n, 'goose': goose_groups, 'codex': codex_groups,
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
