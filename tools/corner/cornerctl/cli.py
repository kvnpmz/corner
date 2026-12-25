"""Argparse entry point and global flag handling for corner."""

from .config import Layout
from . import contracts, series

import argparse
import os
import re
import sys

from .config import load_config, project_root
from .contract import Context, Result, emit, error_result
from .errors import CornerError, RefusedError, UsageError
from .commands import COMMANDS, SPECS, get as get_command

VALUE_FLAGS = {
    '--notes', '--decision', '--sha', '--episodes', '--discover', '--audit',
    '--scratch', '--from', '--until',
    '--wait', '--watch', '--only', '--episode',
    '--symbol', '--callers', '--budget', '--page', '--if-sha', '--base',
    '--movie', '--compare', '--shot', '--frames', '--crop', '--board',
    '--before', '--frame', '--checks', '--events', '--snapshot', '--archive-iteration',
    '--ask', '--choices', '--effort', '--against', '--title', '--replace', '--lens', '--on', '--at', '--bone',
}

ACTIVE = ('build', 'check', 'direct', 'evidence', 'gate', 'ratchet', 'review', 'verify')


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def make_parser(only=None):
    parser = Parser(prog='corner', description='The Corner production CLI')
    parser.add_argument('--json', action='store_true', help='print one JSON object')
    parser.add_argument('--quiet', action='store_true', help='suppress summary lines')
    parser.add_argument('--project', metavar='DIR', help='project root')
    sub = parser.add_subparsers(dest='command', metavar='COMMAND')
    names = [only] if only in SPECS else sorted(SPECS)
    for name in names:
        module = get_command(name)
        sp = sub.add_parser(name, help=module.HELP, description=module.HELP)
        module.add_arguments(sp)
    return parser


def _extract_globals(argv):
    json_mode = False
    quiet = False
    project = None
    out = []
    i = 0
    while i < len(argv):
        token = argv[i]
        if token == '--json':
            json_mode = True
            i += 1
            continue
        if token == '--quiet':
            quiet = True
            i += 1
            continue
        if token == '--project':
            if i + 1 >= len(argv):
                raise UsageError('--project needs a directory')
            project = argv[i + 1]
            i += 2
            continue
        if token.startswith('--project='):
            project = token.split('=', 1)[1]
            i += 1
            continue
        if token in VALUE_FLAGS and i + 1 < len(argv):
            value = argv[i + 1]
            out += [f'{token}={value}'] if re.match(r'-[\d.]', value) else [token, value]
            i += 2
            continue
        out.append(token)
        i += 1
    return out, json_mode, quiet, project


def explanation(n, text):
    """The command that explains a refusal which names no next step itself, or None when it is not a known failure."""
    from . import repairs
    entry = next((e for e in repairs.match(text) if e.key != 'traceback'), None)
    return entry and f'corner explain {entry.key} --episode {n}'


def main(argv=None):
    raw = list(sys.argv[1:] if argv is None else argv)
    try:
        cleaned, json_mode, quiet, project_override = _extract_globals(raw)
    except CornerError as exc:
        cfg = load_config()
        ctx = Context(cfg, project_root(cfg), False, False, 'cli', COMMANDS)
        return emit(ctx, error_result('cli', None, exc))

    cfg = load_config(project_override)
    root = project_root(cfg, project_override)
    cmd_name = cleaned[0] if cleaned and not cleaned[0].startswith('-') else ''
    ctx = Context(cfg, root, json_mode=json_mode, quiet=quiet, cmd=cmd_name,
                  registry=COMMANDS)

    if cmd_name == 'release':
        from .commands import release as release_cmd
        try:
            n = release_cmd._guess_episode(cleaned[1:])
            contracts.select(root, n)
            if n and not Layout(root).film(n).exists():
                word, why, hint = series.state(root, n)
                if word not in ('production', 'releasing'):
                    raise RefusedError(f'{why}, so there is nothing to release', next_hint=hint)
                if not {'--status', '--preflight'}.intersection(cleaned):
                    contracts.validate(root, n)
            return release_cmd.run_raw(cleaned[1:], ctx, json_mode, quiet,
                                       project_override)
        except CornerError as exc:
            n = release_cmd._guess_episode(cleaned[1:])
            if n and isinstance(exc, RefusedError) and not exc.next_hint and '--preflight' not in cleaned:
                exc.next_hint = f'corner release {n} --preflight'
            return emit(ctx, error_result('release', n, exc))
        except BrokenPipeError:
            return 0
        except Exception as exc:
            if os.environ.get('CORNER_DEBUG'):
                raise
            return emit(ctx, error_result('release',
                                          release_cmd._guess_episode(cleaned[1:]), exc))

    parser = make_parser(cmd_name if cmd_name in COMMANDS else None)
    try:
        args = parser.parse_args(cleaned)
    except CornerError as exc:
        return emit(ctx, error_result(cmd_name or 'cli', None, exc))

    if not getattr(args, 'command', None):
        exc = UsageError('a command is required; run corner help')
        return emit(ctx, error_result('cli', None, exc))

    name = args.command
    ctx.cmd = name
    module = get_command(name)
    episode = getattr(args, 'episode', None)
    ep_num = episode if isinstance(episode, int) else None
    try:
        if name=='status' and ep_num is None:
            active=[p for p in (root/'episodes').glob('part*') if p.name[4:].isdigit()]
            if len(active)>1:
                raise UsageError('several episodes in progress, use corner status N for '
                                 + ', '.join(map(str,series.live(root))))
            if active:
                args.episode=ep_num=int(active[0].name[4:])
            elif Layout(root).latest():
                args.episode=ep_num=Layout(root).latest()
        contracts.select(root, ep_num)
        identity = None
        if ep_num:
            layout = Layout(root)
            cfg['verify']['script_command'] = ['sh', layout.relative + '/run', '{script}']
            word, why, hint = series.state(root, ep_num)
            if name in (*ACTIVE, 'prepare', 'save') and word in (*series.OPEN, 'taken'):
                raise RefusedError(why, next_hint=f'corner fork {ep_num}' if word == 'planned' else hint)
            if name in ('status', 'ratchet') and layout.film(ep_num).exists():
                identity = contracts.released(root, ep_num)
            elif ((name in ACTIVE or name in ('status', 'prompt')) and not layout.film(ep_num).exists()
                  and (layout.next.exists() or name in ACTIVE)):
                if name=='status' and word in series.OPEN:
                    if (layout.next/'PROMPT.md').exists():
                        contracts.read(layout.next/'PROMPT.md')
                elif name!='status' and not (name=='prompt' and args.kind in module.PLANNING):
                    if name in ('build', 'check', 'verify'):
                        from .production import wiring
                        identity = wiring(layout, ep_num)['contract']
                    else:
                        from .fitness import structural
                        identity = structural(root, ep_num)['contract']
        if name in ('build', 'check', 'direct', 'gate', 'review', 'evidence', 'verify', 'lint', 'prompt'):
            layout = Layout(root)
            if ep_num and layout.film(ep_num).exists() and name not in ('prompt', 'lint'):
                if name != 'evidence' or not (args.check_delivery or args.check_archive or args.history):
                    raise RefusedError(f'part {ep_num} is released', next_hint=f'corner status {ep_num}')
            if ep_num and not layout.film(ep_num).exists():
                try:
                    current = layout.number()
                except ValueError as exc:
                    raise UsageError(str(exc)) from exc
                if current is not None and current != ep_num:
                    raise UsageError(f'{layout.relative}/EPISODE.md is Part {current}, not Part {ep_num}')
                if current is None and name in ACTIVE:
                    raise UsageError(f'missing {layout.relative}/EPISODE.md. {why}', next_hint=hint)
                if name in ('build', 'check', 'verify'):
                    series.insist_unapproved(layout, ep_num)
        result = module.run(args, ctx)
        if isinstance(result, int):
            return result
        if result is None:
            result = Result(cmd=name, episode=ep_num)
        if result.episode is None and ep_num is not None:
            result.episode = ep_num
        identity = identity or (result.data or {}).get('contract')
        if identity:
            result.data = {**(result.data or {}), 'contract': identity}
            if name=='status':
                result.summary[0] += ' • ' + identity
        return emit(ctx, result)
    except CornerError as exc:
        if ep_num and not exc.next_hint and name != 'explain':
            exc.next_hint = explanation(ep_num, str(exc)) or (
                f'corner status {ep_num}' if isinstance(exc, RefusedError) and name != 'status' else None)
        return emit(ctx, error_result(name, ep_num, exc))
    except BrokenPipeError:
        return 0
    except Exception as exc:
        if os.environ.get('CORNER_DEBUG'):
            raise
        return emit(ctx, error_result(name, ep_num, exc))


if __name__ == '__main__':
    raise SystemExit(main())
