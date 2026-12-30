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
HELP = 'KPIs, audits, discovery and --write'
EXAMPLES = [
    ('corner metrics --episodes 5-12', 'KPIs versus the baseline'),
    ('corner metrics --episodes 25 --write', 'append the episode to metrics/episodes.jsonl'),
    ('corner metrics --discover 14', 'find the sessions of an episode'),
    ('corner metrics --audit 37-41', 'measure a batch beside the one before it, changes nothing'),
    ('corner metrics --audit 37-41 --draft', 'and start its report, with every table filled in'),
]

COMPARE_FIELDS = ['prod_calls', 'prod_input_M', 'prod_active_min', 'busy_h', 'human_msgs']


def add_arguments(parser):
    parser.add_argument('--episodes', help='episode or range, for example 5-10 or 11')
    parser.add_argument('--discover', type=int, metavar='N',
                        help='list candidate sessions for episode N')
    parser.add_argument('--write', action='store_true',
                        help='append one JSON line per episode to metrics/episodes.jsonl')
    parser.add_argument('--audit', metavar='A-B', help='measure a batch of released films, see corner/AUDITING.md')
    parser.add_argument('--against', metavar='A-B',
                        help='with --audit, the batch to compare with, by default the one audited before it')
    parser.add_argument('--draft', action='store_true',
                        help='with --audit, start corner/benchmarks/AUDIT-A-B.md unless it exists')
    return parser


def parse_episodes(text, name='--episodes'):
    if not text:
        return None
    text = str(text).strip()
    m = re.fullmatch(r'(\d+)(?:\s*-\s*(\d+))?', text)
    if not m:
        raise UsageError(f'{name} must look like 5-10 or 11')
    a = int(m.group(1))
    b = int(m.group(2) or a)
    if b < a:
        raise UsageError(f'{name} range is reversed')
    if b - a > 50:
        raise UsageError(f'{name} range is too wide')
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
        prod_times = [t for sid in _ids(entry['sessions'].get('goose'))
                      for t in goose_data.get(sid, {}).get('times', [])]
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


def kickoff(text, n):
    """What a session that opens with this message does for Part n: plan, prod, helper or None.

    Only the opening words count. An audit belongs to no film, and development sessions name films further down. Notes on
    a first review, or its approval, may open a chat of their own."""
    head = ' '.join((text or '').split())[:240]
    if re.match(r'audit\b', head, re.I):
        return None
    if m := re.match(rf"(?:let.?s )?(plan|make|produce|implement)\b.{{0,40}}\bcorner\b.{{0,12}}\bpart ?{n}\b", head, re.I):
        return 'plan' if m[1].lower() == 'plan' else 'prod'
    if re.match(rf'(?:continue|i approve) (?:the corner,? )?part ?{n}\b.*(?:corner|SHA-256)', head, re.I):
        return 'prod'
    if not re.search(rf'\bpart ?{n}\b', head, re.I) or not re.search(r'\bcorner\b|PROMPT\.md|PLAN_NEXT\.md', head, re.I):
        return None
    if re.match(r'(?:read|follow|work)\b', head, re.I):
        return 'plan' if 'PLAN_NEXT.md' in head else 'prod' if 'PROMPT.md' in head else 'helper'
    return 'helper'


def productions(cfg, parts):
    """Planning, production and helper sessions of these films, from what each session was first asked.

    Goose stores the backend thread behind every reply, which also finds threads that were restarted. Threads started
    without it, or not linked yet, are known by their own first words."""
    out = {n: {name: dict(plan=[], prod=[], helper=[]) for name in ('goose', 'codex', 'claude')} for n in parts}
    if not out:
        return out
    conn = goose.connect(cfg['metrics']['goose_db'])
    try:
        for sid, name, first in goose.openings(conn, cfg['metrics'].get('goose_cutoff', '2026-12-12 22:00')):
            for n in out:
                kind = kickoff(first, n) or kickoff(name, n)
                if kind:
                    out[n]['goose'][kind].append(sid)
                    for provider, thread in goose.backends(conn, sid):
                        out[n]['claude' if 'claude' in (provider or '') else 'codex'][kind].append(thread)
    finally:
        conn.close()
    openings, starts = [], {}
    for item in codex.load_index(cfg['metrics']['codex_index']):
        openings.append(('codex', item['id'], item.get('thread_name')))
    for path in Path(cfg['metrics']['codex_dir']).glob('**/rollout-*.jsonl'):
        openings.append(('codex', codex.session_id_from_path(path), codex.first_user_message(path)))
    for path in Path(cfg['metrics']['claude_dir']).glob('*.jsonl'):
        starts[path.stem], first = claude.first_prompt(path)
        openings.append(('claude', path.stem, first))
    for backend, sid, first in openings:
        for n in out:
            if kind := kickoff(first, n):
                out[n][backend][kind].append(sid)
    for groups in out.values():
        for backend, kinds in groups.items():
            for ids in kinds.values():
                ids[:] = dict.fromkeys(ids) if backend == 'goose' else sorted(
                    set(ids), key=lambda sid: (starts.get(sid) or 0, sid))
    return out


def _discover(n, ctx):
    cfg = ctx.cfg
    groups = productions(cfg, [n])[n]
    toml_lines = []
    for backend, kinds in groups.items():
        toml_lines.append(f'[episodes.P{n}.sessions.{backend}]')
        for key, vals in kinds.items():
            if vals:
                value = vals[0] if backend == 'codex' and key == 'prod' and len(vals) == 1 else vals
                toml_lines.append(f'{key} = ' + json.dumps(value))
        if not any(kinds.values()):
            toml_lines.append(f'# no matching {backend} sessions')
        toml_lines.append('')
    return Result(cmd=NAME, episode=n, max_lines=cfg['limits']['metrics_lines'],
                  summary=[f'discover P{n} • check session IDs before saving', *toml_lines,
                           'paste the TOML block into ' + str(cfg['metrics']['sessions'])],
                  data={'episode': n, **groups, 'toml': '\n'.join(toml_lines)})


def _audit(args, ctx):
    from .. import auditreport
    parts, against = parse_episodes(args.audit, '--audit'), parse_episodes(args.against, '--against')
    found = auditreport.run(ctx.cfg, ctx.project_root, parts, against, args.draft)
    marks = auditreport.unwritten(found.target)
    state = 'none' if marks is None else 'started' if found.saved else 'kept'
    report = {'none': 'not started, --draft writes it', 'started': f'written, {marks} places marked WRITE wait for you',
              'kept': 'exists, left as it is' + (f', {marks} WRITE marks open' if marks else '')}[state]
    lines = [*found.lines, *(f'Part {n} could not be measured: {why}' for n, why in found.new.lost),
             f'Evidence: {found.folder}/partN.txt for each film, report.md with the tables', f'Report: {found.target}, {report}']
    facts = lambda batch: {str(f.n): f.facts for f in batch.films} if batch else {}
    return Result(cmd=NAME, summary=lines, max_lines=len(lines) + 2, next=[f'corner prompt audit {args.audit}'],
                  artifacts=dict(evidence=str(found.folder), report=str(found.target)),
                  data=dict(films=facts(found.new), against=facts(found.old), lost=dict(found.new.lost), report=state, open=marks))


def run(args, ctx):
    cfg = ctx.cfg
    if args.audit:
        return _audit(args, ctx)
    if args.against or args.draft:
        raise UsageError('--against and --draft go with --audit A-B')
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
