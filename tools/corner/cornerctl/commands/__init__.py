"""Explicit command registry with lazy module loading (no dynamic discovery)."""

import importlib

SPECS = {
    'new': 'same as fork',
    'prepare': 'commit episode sources and prepare the cut',
    'save': 'retry a failed local source milestone',
    'build': 'run a build mode as a background job',
    'check': 'test the scene; --deep goes further',
    'direct': 'check, measure and preview a scene',
    'doctor': 'what this computer can do now (read-only)',
    'evidence': 'movie evidence, shot comparisons and snapshots',
    'explain': 'error text or key: cause and what is safe now',
    'fork': 'claim an episode number and install directed-v1',
    'gate': 'is this movie ready for the owner (read-only)',
    'help': 'help WORDS searches guides and engine',
    'inspect': 'Python definitions, outlines, callers and diffs',
    'lint': 'report fitness or enforce --strict',
    'listen': 'ask about audio',
    'metrics': 'baseline KPIs, discovery and --write',
    'prompt': 'plan | save | check | produce | iterate | release N',
    'ratchet': 'measure a cut beside a released film',
    'release': 'preflight, release, status or withdraw',
    'reference': 'find earlier designs and see released frames',
    'review': 'shot sheets, motion, changed frames and crops',
    'status': 'stage, SHA and agent digest; --brief',
    'stop': 'end the running job',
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
