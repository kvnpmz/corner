"""Codex rollout source: parsing, metrics and session discovery."""

import collections
import datetime
import glob
import json
import os
import re
import tempfile
from pathlib import Path
from types import SimpleNamespace as Row

POLL_RE = re.compile(
    r"""load\(['"]poll['"]\)|tail -\d+ out/|write_stdin|yield_time_ms":\s*\d{4,}""",
    re.I,
)

CATEGORY_PATTERNS = [
    ('release', re.compile(
        r'corner-release|release\.py|package\.py|rebuild\.py|deliver\.py|'
        r'publication\.py|render_proof|\brelease\b', re.I)),
    ('voice', re.compile(r'\bvoices?\b|audition|mix_part|tts|speech', re.I)),
    ('render', re.compile(
        r'\brender|play\.py|print\.py|ffmpeg|blender|encode|film', re.I)),
    ('check', re.compile(
        r'video_check|check\.py|\btests?_|gates?\.py|\bgates\b|exhaustive|'
        r'smoke|preflight', re.I)),
    ('media', re.compile(
        r'\.jpg|\.png|\.mp4|ffprobe|image|frame|crop|contact', re.I)),
    ('write', re.compile(
        r'cat\s*>|tee |write_text|open\([^)]*[\'"]w|apply_patch|touch |cp |'
        r'mv |mkdir|python.*-c', re.I)),
    ('read', re.compile(r'\brg\b|\bsed\b|\bcat\b|\bhead\b|\btail\b|\bls\b|'
                        r'read_file|grep', re.I)),
]


def classify_command(text):
    for name, pattern in CATEGORY_PATTERNS:
        if pattern.search(text or ''):
            return name
    return 'other'


def find_rollout(codex_dir, session_id):
    root = Path(os.path.expanduser(str(codex_dir)))
    matches = [p for p in root.glob('**/rollout-*.jsonl')
               if session_id_from_path(p).startswith(session_id)]
    return str(matches[0]) if len(matches) == 1 else None


def session_id_from_path(path):
    stem = Path(path).stem
    return stem[-36:] if len(stem) >= 36 else stem


def recent_rollout_paths(codex_dir, hours=48, now=None):
    root = Path(os.path.expanduser(str(codex_dir)))
    if not root.is_dir():
        return []
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc).timestamp()
    cutoff = now - hours * 3600
    found = []
    for path in root.glob('**/rollout-*.jsonl'):
        try:
            st = path.stat()
        except OSError:
            continue
        if st.st_mtime >= cutoff:
            found.append((st.st_mtime, str(path)))
    found.sort(reverse=True)
    return [p for _, p in found]


def load_index(index_path):
    entries = []
    try:
        with open(os.path.expanduser(str(index_path)), 'r', errors='replace') as fh:
            for line in fh:
                try:
                    item = json.loads(line)
                except Exception:
                    continue
                if isinstance(item, dict) and item.get('id'):
                    entries.append(item)
    except OSError:
        pass
    return entries


def first_user_message(path, scan_bytes=16 * 1024 * 1024):
    """First UserMessage text from a rollout, before the first token record."""
    seen = 0
    try:
        with open(path, 'r', errors='replace') as fh:
            for line in fh:
                seen += len(line)
                if seen > scan_bytes:
                    break
                try:
                    data = json.loads(line)
                except Exception:
                    continue
                typ = data.get('type')
                payload = data.get('payload') or {}
                if typ == 'token_usage_record':
                    break
                if typ == 'event_msg' and payload.get('type') == 'item_completed':
                    item = payload.get('item') or {}
                    if item.get('type') == 'UserMessage':
                        return ''.join(
                            c.get('text', '') for c in item.get('content', [])
                            if isinstance(c, dict))
    except OSError:
        return ''
    return ''


def _dt(text):
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    text = str(text)
    if text.endswith('Z'):
        text = text[:-1] + '+00:00'
    try:
        return datetime.datetime.fromisoformat(text).timestamp()
    except Exception:
        return None


def read_command(text):
    """Approximate source reads separately from broad topic classification."""
    return bool(re.search(r"""(?:^|[;&`'"\n(])\s*(?:rg|grep|cat|sed|head|tail|ls|wc|corner inspect)\b"""
                          r'|\b(?:read_file|read_text)\b', text or '')) and not re.search(
                              r'\bcat\s*>|apply_patch|write_text', text or '')


def parse_rollout(path):
    """Parse one rollout into the metric summary used by metrics and status."""
    calls = {}
    last_out = None
    token_records = []
    turns = []
    gaps, turn_gaps = [], []
    cur_start = None
    models = set()
    reads = read_bytes = reasoning = writes = 0
    last_read = False
    read_tokens = 0
    tool_calls = collections.Counter()
    compactions = 0
    first_user = None
    last_event = 'unknown'
    last_activity = None
    last_tool_call = ''
    assistant_lines = []

    with open(path, 'r', errors='replace') as fh:
        for line in fh:
            try:
                data = json.loads(line)
            except Exception:
                continue
            typ = data.get('type')
            payload = data.get('payload') or {}
            ptype = payload.get('type')
            ts = data.get('timestamp')
            ts_epoch = _dt(ts)
            if ts_epoch is not None:
                if cur_start is not None and last_activity is not None and ts_epoch-last_activity >= 900:
                    turn_gaps.append((last_activity, ts_epoch))
                last_activity = ts_epoch

            if typ == 'event_msg' and ptype == 'task_started':
                cur_start = ts_epoch
                turn_gaps = []
                last_out, last_read = None, False
                last_event = 'task_started'
            elif typ == 'event_msg' and ptype in ('task_complete', 'turn_aborted'):
                if cur_start is not None and ts_epoch is not None:
                    ms = payload.get('duration_ms')
                    seconds = ms / 1000 if isinstance(ms, (int, float)) and ms >= 0 else None
                    turns.append((cur_start, ts_epoch, seconds))
                    if seconds is None:
                        gaps.extend(turn_gaps)
                cur_start = None
                last_event = ptype
            elif typ == 'event_msg' and ptype == 'item_completed':
                item = payload.get('item') or {}
                if item.get('type') == 'UserMessage' and first_user is None:
                    first_user = ''.join(
                        c.get('text', '') for c in item.get('content', [])
                        if isinstance(c, dict))
            elif typ == 'response_item' and ptype == 'custom_tool_call':
                text = payload.get('input') or ''
                calls[payload.get('call_id')] = ('exec', payload.get('name'), text)
                last_tool_call = text
            elif typ == 'response_item' and ptype == 'function_call':
                name = payload.get('name') or ''
                args = payload.get('arguments') or ''
                calls[payload.get('call_id')] = ('fn', name, args)
                last_tool_call = f'{name} {args}'
            elif typ == 'response_item' and ptype in (
                    'custom_tool_call_output', 'function_call_output'):
                call_id = payload.get('call_id')
                kind, name, text = calls.get(call_id, ('?', '?', ''))
                if name == 'wait':
                    cat, poll = 'wait', True
                elif kind == 'fn':
                    cat, poll = 'fn:' + name, False
                else:
                    is_poll = bool(POLL_RE.search(text))
                    cat = 'wait' if is_poll else classify_command(text)
                    poll = is_poll
                tool_calls[cat] += 1
                last_out = (cat, poll)
                last_read = not poll and read_command(text)
                if last_read:
                    reads += 1
                    output = payload.get('output', '')
                    if isinstance(output, list):
                        output = ''.join(c.get('text', '') for c in output if isinstance(c, dict))
                    read_bytes += len(str(output).encode())
            elif typ == 'token_usage_record':
                usage = payload.get('usage') or {}
                inp = int(usage.get('input_tokens', 0) or 0)
                cached = int(usage.get('cached_input_tokens', 0) or 0)
                out = int(usage.get('output_tokens', 0) or 0)
                if payload.get('model'):
                    models.add(payload['model'])
                reasoning += int(usage.get('reasoning_output_tokens') or 0)
                writes += int(usage.get('cache_write_input_tokens') or 0)
                if last_read:
                    read_tokens += inp
                last_read = False
                if last_out is None:
                    attr, poll = 'prompt', False
                else:
                    cat, poll = last_out
                    if poll:
                        attr = 'poll_wait'
                    elif cat.startswith('fn:'):
                        attr = cat.replace('fn:', 'fn_').replace(':', '_')
                    elif cat == 'wait':
                        attr = 'poll_wait'
                    else:
                        attr = cat
                token_records.append((inp, cached, out, attr, poll))
            elif typ == 'compacted':
                compactions += 1
            elif typ == 'response_item' and ptype == 'message':
                if payload.get('role') == 'assistant':
                    parts = []
                    for c in payload.get('content', []) or []:
                        if isinstance(c, dict) and isinstance(c.get('text'), str):
                            parts.append(c['text'])
                    text = ' '.join(' '.join(parts).split())
                    if text:
                        assistant_lines.append(text[:160])
                        assistant_lines = assistant_lines[-3:]

    total_in = sum(t[0] for t in token_records)
    cached = sum(t[1] for t in token_records)
    output = sum(t[2] for t in token_records)
    peak = max((t[0] for t in token_records), default=0)
    poll_tokens = sum(t[0] for t in token_records if t[4])
    poll_calls = sum(1 for t in token_records if t[4])
    attr = collections.defaultdict(lambda: [0, 0])
    for inp, _cached, _out, cat, _poll in token_records:
        attr[cat][0] += 1
        attr[cat][1] += inp
    durations = [s if s is not None else b-a for a, b, s in turns]
    active = sum(durations)
    turn_minutes = [round(s / 60, 1) for s in durations]
    last_cmd = ' '.join((last_tool_call or '').split())[:120]

    return {
        'path': str(path),
        'intervals': turns, 'models': sorted(models), 'long_gaps': gaps,
        'read_calls': reads, 'read_bytes': read_bytes, 'read_tokens': read_tokens,
        'reasoning_tokens': reasoning, 'cache_write_tokens': writes,
        'incomplete': cur_start is not None,
        'calls': len(token_records),
        'input_tokens': total_in,
        'input_M': round(total_in / 1e6, 2),
        'cached_tokens': cached,
        'cached_M': round(cached / 1e6, 2),
        'output_tokens': output,
        'output_k': round(output / 1000.0, 1),
        'peak_context': peak,
        'active_seconds': round(active, 1),
        'active_min': round(active / 60.0, 1),
        'turns': len(turns),
        'turn_minutes': turn_minutes,
        'compactions': compactions,
        'poll_tokens': poll_tokens,
        'poll_calls': poll_calls,
        'poll_share': round(poll_tokens / total_in, 4) if total_in else 0.0,
        'attr': {k: [v[0], v[1]] for k, v in attr.items()},
        'tool_calls': dict(tool_calls),
        'first_user': first_user or '',
        'last_event': last_event,
        'last_activity': last_activity,
        'last_tool_call': last_cmd,
        'assistant_lines': assistant_lines,
    }


def summarize(path, cache_dir=None):
    """Parse a rollout, optionally caching the summary by path mtime and size."""
    cache_path = None
    if cache_dir:
        try:
            st = os.stat(path)
            safe = re.sub(r'[^A-Za-z0-9_.-]', '_', Path(path).name)
            cache_path = Path(cache_dir) / f'v3.{safe}.{st.st_mtime_ns}.{st.st_size}.json'
            if cache_path.is_file():
                with open(cache_path, 'r') as fh:
                    return json.load(fh)
        except (OSError, ValueError):
            cache_path = None
    summary = parse_rollout(path)
    if cache_path is not None:
        try:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile('w', dir=cache_path.parent, delete=False) as fh:
                json.dump(summary, fh)
            os.replace(fh.name, cache_path)
        except OSError:
            pass
    return summary


def thread():
    """An empty thread for trace() to fill. Both backends use the same fields."""
    return Row(rounds=[], calls=[], steps=[], shells=[], patches=[], folds=[], notes=[], asks=[], meter=[])


def trace(path):
    """One thread in full and in order, for an audit: rounds, calls, model steps, shell commands, patches, compactions
    (folds), progress notes and the owner's messages (asks). Times are epoch seconds. `think` runs from the result
    before a call to the call itself, `round` counts from one."""
    out, pending, named, last = thread(), [], {}, None
    with open(path, errors='replace') as stream:
        for line in stream:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            p, t = row.get('payload') or {}, _dt(row.get('timestamp'))
            kind, here = p.get('type', row.get('type')), len(out.rounds)
            if kind == 'task_started':
                out.rounds.append(Row(a=t, b=None, secs=None, reply=''))
                last, pending = t, []
            elif kind in ('task_complete', 'turn_aborted') and here:
                ms, turn = p.get('duration_ms'), out.rounds[-1]
                turn.b, turn.secs = t, ms / 1000 if ms else t - turn.a
                turn.reply = p.get('last_agent_message') or ''
            elif kind == 'item_completed':
                item = p.get('item') or {}
                a, b = ((p.get(k) or 0) / 1000 or t for k in ('started_at_ms', 'completed_at_ms'))
                if item.get('type') == 'ContextCompaction':
                    out.folds.append(Row(a=a, b=b, round=here))
                elif item.get('type') == 'CommandExecution':
                    out.shells.append(Row(a=a, b=b, round=here, cmd=item['command'][-1], rc=item.get('exit_code'),
                                          out=item.get('aggregated_output') or ''))
                elif item.get('type') == 'FileChange':
                    out.patches.append(Row(a=a, b=b, round=here, files=item.get('changes') or {},
                                           ok=item.get('status') == 'completed'))
                elif item.get('type') == 'UserMessage':
                    out.asks.append(Row(t=t, round=here, text=''.join(
                        c.get('text', '') for c in item.get('content', []) if isinstance(c, dict))))
            elif kind in ('custom_tool_call', 'function_call'):
                call = Row(a=t, b=None, think=t - (last or t), wait=0, round=here, name=p.get('name') or '',
                           src=p.get('input') or p.get('arguments') or '', out='', images=0, step=None)
                out.calls.append(call)
                pending.append(call)
                named[p.get('call_id')] = call
            elif kind in ('custom_tool_call_output', 'function_call_output') and p.get('call_id') in named:
                call, body = named[p['call_id']], p.get('output') or ''
                call.b, call.wait, last = t, t - call.a, t
                parts = [] if isinstance(body, str) else [c for c in body if isinstance(c, dict)]
                call.out = body if isinstance(body, str) else '\n'.join(c.get('text') or '' for c in parts)
                call.images = sum(c.get('type') == 'input_image' for c in parts)
            elif kind == 'message' and p.get('role') == 'assistant' and p.get('phase') == 'commentary':
                out.notes.append(Row(t=t, round=here, text=' '.join(c.get('text') or '' for c in p.get('content') or [])))
            elif kind == 'token_count' and (p.get('rate_limits') or {}).get('primary'):
                out.meter.append((t, p['rate_limits']['primary'].get('used_percent')))
            elif kind == 'token_usage_record':
                use = p.get('usage') or {}
                step = Row(t=t, round=here, calls=pending, input=use.get('input_tokens') or 0,
                           cached=use.get('cached_input_tokens') or 0, output=use.get('output_tokens') or 0,
                           reasoning=use.get('reasoning_output_tokens') or 0)
                for call in pending:
                    call.step = step
                out.steps.append(step)
                pending = []
    for step in out.steps:
        step.kind = 'call' if step.calls else 'fold' if any(abs(f.b - step.t) < .5 for f in out.folds) else 'final'
    return out
