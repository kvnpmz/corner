"""Claude Code project transcripts. Count assistant messages, not streamed blocks or request echoes."""
import collections
import json
from pathlib import Path

from .codex import _dt, read_command


def records(path):
    with open(path, errors='replace') as stream:
        for line in stream:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if (isinstance(row, dict) and not row.get('isSidechain')
                    and row.get('type') in ('user', 'assistant', 'system')):
                yield row


def text_of(content):
    if isinstance(content, str):
        return content
    return '\n'.join(c.get('text', '') for c in content or ()
                     if isinstance(c, dict) and c.get('type') == 'text')


def prompt(row):
    if row.get('type') != 'user' or row.get('isCompactSummary') or row.get('isMeta'):
        return ''
    content = row['message']['content']
    if isinstance(content, list) and any(c.get('type') == 'tool_result' for c in content):
        return ''
    text = text_of(content)
    return '' if text.startswith(('<local-command-', '<command-name>')) else text


def first_prompt(path):
    for row in records(path):
        if text := prompt(row):
            return _dt(row.get('timestamp')), text
    return None, ''


def find_transcript(directory, sid):
    paths = [p for p in Path(directory).glob('*.jsonl') if p.stem.startswith(sid)]
    return paths[0] if len(paths) == 1 else None


def summarize(path, seen=None):
    """Deduplicate by message id, retaining final usage and every distinct tool block."""
    seen = set() if seen is None else seen
    usage, tools, triggered = {}, {}, set()
    models = set()
    intervals, gaps = [], []
    start = previous = end_id = None
    background = set()
    waiting = 0
    read_bytes = compactions = 0
    last_read = False
    for row in records(path):
        t = _dt(row.get('timestamp'))
        if t is None:
            continue
        if row.get('subtype') == 'compact_boundary':
            if start is not None:
                compactions += 1
            continue
        msg = row.get('message') or {}
        blocks = msg.get('content', [])
        if row['type'] == 'user':
            text = prompt(row)
            if text:
                # A completion notification for the job just handed off continues
                # that turn. A later unrelated notification starts a separate one.
                if (text.startswith('<task-notification>') and intervals and start is None
                        and 0 <= t - intervals[-1][1] < 900
                        and any(f'<task-id>{job}</task-id>' in text for job in background)):
                    waiting += t - intervals[-1][1]
                    start = intervals.pop()[0]
                else:
                    if start is not None and previous is not None:
                        intervals.append((start, previous, None))
                    start = previous = t
                last_read = False
                background.clear()
            if isinstance(blocks, list):
                for block in blocks:
                    if block.get('type') != 'tool_result':
                        continue
                    result = row.get('toolUseResult')
                    if isinstance(result, dict) and result.get('backgroundTaskId'):
                        background.add(result['backgroundTaskId'])
                    if tools.get(block.get('tool_use_id'), ('', False))[1]:
                        last_read = True
                        read_bytes += len(text_of(block.get('content')).encode())
        elif row['type'] == 'assistant':
            mid = msg.get('id')
            if not mid or mid in seen or msg.get('model') == '<synthetic>':
                continue
            if msg.get('model'):
                models.add(msg['model'])
            if msg.get('usage'):
                usage[mid] = msg['usage']
            if last_read:
                triggered.add(mid)
                last_read = False
            for block in blocks:
                if block.get('type') == 'tool_use':
                    name = block['name']
                    read = name in ('Read', 'Grep', 'Glob') or (
                        name == 'Bash' and read_command(block['input'].get('command')))
                    tools[block['id']] = (name, read)
            if msg.get('stop_reason') == 'end_turn':
                if start is not None:
                    intervals.append((start, t, None))
                    start = None
                elif intervals and mid == end_id:
                    intervals[-1] = (intervals[-1][0], t, None)
                end_id = mid
        else:
            continue
        if previous is not None and t - previous >= 900 and (start is not None or (
                intervals and intervals[-1][1] == t)):
            gaps.append((previous, t))
        previous = t
    if start is not None and previous is not None and previous > start:
        # A rate limit or killed backend can leave a turn open. Account only
        # through its last observed activity, never until the next session.
        intervals.append((start, previous, None))
    seen.update(usage)
    counts = collections.Counter()
    inputs = {}
    for mid, u in usage.items():
        inputs[mid] = sum(u.get(k) or 0 for k in (
            'input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
        counts['cached_tokens'] += u.get('cache_read_input_tokens') or 0
        counts['cache_write_tokens'] += u.get('cache_creation_input_tokens') or 0
        counts['output_tokens'] += u.get('output_tokens') or 0
        counts['reasoning_tokens'] += (u.get('output_tokens_details') or {}).get('thinking_tokens', 0)
    return dict(counts, calls=len(inputs), models=sorted(models), input_tokens=sum(inputs.values()),
                peak_context=max(inputs.values(), default=0), compactions=compactions,
                intervals=intervals, long_gaps=gaps, incomplete=start is not None, waiting=waiting,
                tool_calls=dict(collections.Counter(name for name, _ in tools.values())),
                read_calls=sum(flag for _, flag in tools.values()), read_bytes=read_bytes,
                read_tokens=sum(inputs.get(mid, 0) for mid in triggered), poll_calls=0, poll_tokens=0)
