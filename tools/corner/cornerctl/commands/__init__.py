"""Explicit command registry with lazy module loading (no dynamic discovery)."""

import importlib

SPECS = {
    'new': 'same as fork, needs the number the owner assigned',
    'prepare': 'commit episode sources and prepare the cut',
    'save': 'retry a failed local source milestone',
    'build': 'run a build mode with a detached log and digest',
    'check': 'run video_check --force [--deep]; log + digest',
    'direct': 'check, compile or preview cues',
    'doctor': 'environment and live-production guard (read-only)',
    'evidence': 'movie evidence, shot comparisons and snapshots',
    'explain': 'error text or key: cause and exact fixes',
    'fork': 'claim the episode number you name and install directed-v1',
    'gate': 'sidecar + candidate bytes + named SHA (read-only)',
    'help': 'catalogue; help COMMAND shows examples',
    'inspect': 'bounded Python definitions, outlines and diffs',
    'lint': 'report fitness or enforce --strict',
    'listen': 'ask about audio',
    'metrics': 'baseline KPIs, discovery and --write',
    'prompt': 'plan | save | check | produce | iterate | release N',
    'ratchet': 'measure a cut beside a released film',
    'release': 'corner-release pass-through; --preflight',
    'reference': 'render and compare the accepted shots privately',
    'review': 'shot sheets, motion, changed frames and crops',
    'status': 'stage, SHA and agent digest; --brief',
    'verify': 'all checks in one job; first failure and fixes',
}

_cache = {}


def get(name):
    if name not in SPECS:
        raise KeyError(name)
    if name not in _cache:
        _cache[name] = importlib.import_module(f'cornerctl.commands.{name}')
    return _cache[name]


class Registry:
    def __iter__(self):
        return iter(sorted(SPECS))

    def __len__(self):
        return len(SPECS)

    def __contains__(self, name):
        return name in SPECS

    def __getitem__(self, name):
        if name not in SPECS:
            raise KeyError(name)
        return get(name)

    def keys(self):
        return sorted(SPECS)


COMMANDS = Registry()
