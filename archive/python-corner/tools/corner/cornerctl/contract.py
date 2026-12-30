"""Output contract for cornerctl commands."""

import json
import time

from .errors import CornerError


class Result:
    def __init__(self, cmd, episode=None, summary=None, code=0, token=None,
                 artifacts=None, errors=None, next=None, log=None,
                 extra_fields=None, data=None, max_lines=None):
        self.cmd = cmd
        self.episode = episode
        self.summary = list(summary or [])
        self.code = code
        self.token = token
        self.artifacts = dict(artifacts or {})
        self.errors = list(errors or [])
        self.next = list(next or [])
        self.log = log
        self.extra_fields = list(extra_fields or [])
        self.data = data
        self.max_lines = max_lines

    def note(self, line):
        self.summary.append(str(line))
        return self


class Context:
    def __init__(self, cfg, project_root, json_mode=False, quiet=False, cmd="",
                 registry=None):
        self.cfg = cfg
        self.project_root = project_root
        self.json_mode = json_mode
        self.quiet = quiet
        self.cmd = cmd
        self.registry = registry or {}
        self.started = time.monotonic()
        self.run_id = None

    def path(self, *parts):
        return self.project_root.joinpath(*strings(parts))

    def config_path(self, dotted, default=None):
        node = self.cfg
        for key in dotted.split('.'):
            if not isinstance(node, dict) or key not in node:
                return default
            node = node[key]
        return node


def strings(parts):
    return [str(p) for p in parts if p not in (None, '')]


def token_for(code, token=None):
    if token:
        return token
    if code == 0:
        return 'ok'
    if code == 3:
        return 'refused'
    if code == 1:
        return 'fail'
    return 'error'


def _result_line(token, cmd, episode, secs, log, extra_fields):
    ep = '-' if episode is None else str(episode)
    fields = [f"RESULT {token}", f"cmd={cmd}", f"ep={ep}", f"secs={secs:.1f}"]
    if log:
        fields.append(f"log={log}")
    for key, value in extra_fields or []:
        fields.append(f"{key}={value}")
    return ' '.join(fields)


def emit(ctx, result):
    """Write one command result to stdout and return the exit code."""
    secs = round(time.monotonic() - ctx.started, 2)
    token = token_for(result.code, result.token)
    ok = result.code == 0
    cmd = result.cmd or ctx.cmd
    summary = [str(line) for line in result.summary]

    if ctx.run_id:
        result.extra_fields.append(('run', ctx.run_id))
    if ctx.json_mode:
        payload = {
            'ok': ok,
            'result': token,
            'cmd': cmd,
            'episode': result.episode,
            'secs': secs,
            'summary': summary[:15],
            'artifacts': result.artifacts,
            'errors': result.errors,
            'next': result.next,
            'log': result.log,
        }
        if ctx.run_id:
            payload['run'] = ctx.run_id
        if result.data:
            for key, value in result.data.items():
                payload[key] = value
        print(json.dumps(payload, default=str, separators=(',', ':')))
        return result.code

    max_lines = result.max_lines or ctx.config_path('limits.output_lines', 15)
    body_budget = max(1, int(max_lines) - 1)
    lines = [] if ctx.quiet else summary
    if len(lines) > body_budget:
        keep = max(0, body_budget - 1)
        lines = lines[:keep] + [f"... {len(lines) - keep} more lines (use --json)"]
    for line in lines:
        print(line)
    print(_result_line(token, cmd, result.episode, secs, result.log,
                       result.extra_fields))
    return result.code


def error_result(cmd, episode, exc):
    if isinstance(exc, CornerError):
        code = exc.code
        token = exc.token
        hint = getattr(exc, 'next_hint', None)
    else:
        code = 4
        token = 'error'
        hint = None
    message = str(exc) or exc.__class__.__name__
    result = Result(cmd=cmd, episode=episode, summary=[f"ERROR: {message}"],
                    code=code, token=token, errors=[message])
    if hint:
        result.next.append(hint)
        result.note('NEXT ' + hint)
    return result
