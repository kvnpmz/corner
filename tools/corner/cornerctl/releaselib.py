"""Import corner-release's own library so preflight uses its exact rules."""

import importlib
import sys
from pathlib import Path

from .errors import EnvError


class ReleaseLib:
    def __init__(self, home, package):
        self.home = home
        self.package = package
        self.steps_order = tuple(package.STEPS)
        self.config = importlib.import_module('cornerrelease.config')
        self.paths = importlib.import_module('cornerrelease.paths')
        self.selection = importlib.import_module('cornerrelease.selection')
        self.errors = importlib.import_module('cornerrelease.errors')
        self.checks = importlib.import_module('cornerrelease.checks')

    def project(self, root, n):
        return self.paths.Project(root, n)

    def load_config(self, project):
        return self.config.load(project, self.home / 'episodes')


_cache = {}


def load(cfg):
    """Return the release library next to the configured corner-release tool."""
    tool = Path(cfg['project']['release_tool'])
    home = tool.resolve().parent
    if str(home) in _cache:
        return _cache[str(home)]
    if not tool.is_file() or not (home / 'cornerrelease' / '__init__.py').is_file():
        raise EnvError(f'corner-release library not found next to {tool}')
    if str(home) not in sys.path:
        sys.path.insert(0, str(home))
    try:
        package = importlib.import_module('cornerrelease')
    except ImportError as exc:
        raise EnvError(f'cannot import corner-release from {home}: {exc}')
    if Path(package.__file__).resolve().parent != home / 'cornerrelease':
        raise EnvError(f'a different cornerrelease is already imported: {package.__file__}')
    lib = ReleaseLib(home, package)
    _cache[str(home)] = lib
    return lib
