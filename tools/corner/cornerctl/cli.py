"""Argparse entry point and global flag handling for corner."""

import argparse
import os
import sys

from .config import load_config, project_root
from .contract import Context, Result, emit, error_result
from .errors import CornerError, UsageError
from .commands import COMMANDS, SPECS, get as get_command

VALUE_FLAGS = {
    '--notes', '--decision', '--sha', '--episodes', '--discover',
    '--compare-package', '--package', '--scratch', '--from', '--until',
    '--wait', '--watch', '--only', '--episode',
    '--symbol', '--callers', '--budget', '--page', '--if-sha', '--base',
    '--movie', '--compare', '--shot', '--frames', '--crop', '--board',
    '--before', '--frame', '--checks', '--events', '--snapshot', '--archive-iteration',
}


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
        if token in VALUE_FLAGS:
            out.append(token)
            if i + 1 < len(argv):
                out.append(argv[i + 1])
                i += 2
            else:
                i += 1
            continue
        out.append(token)
        i += 1
    return out, json_mode, quiet, project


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
            return release_cmd.run_raw(cleaned[1:], ctx, json_mode, quiet,
                                       project_override)
        except CornerError as exc:
            return emit(ctx, error_result('release',
                                          release_cmd._guess_episode(cleaned[1:]), exc))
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
        result = module.run(args, ctx)
        if isinstance(result, int):
            return result
        if result is None:
            result = Result(cmd=name, episode=ep_num)
        if result.episode is None and ep_num is not None:
            result.episode = ep_num
        return emit(ctx, result)
    except CornerError as exc:
        return emit(ctx, error_result(name, ep_num, exc))
    except BrokenPipeError:
        return 0
    except Exception as exc:
        if os.environ.get('CORNER_DEBUG'):
            raise
        return emit(ctx, error_result(name, ep_num, exc))


if __name__ == '__main__':
    raise SystemExit(main())
