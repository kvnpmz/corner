"""Git operations in the Corner checkout, including HOME-less verification."""
import os
from pathlib import Path


def git_command(project, *args):
    # The host owns the bind mount. Do not trust arbitrary --project paths,
    # edit global config, or depend on HOME being inherited by a worker.
    options = []
    if os.geteuid() == 0 and Path(project).resolve() == Path("/workspace/corner"):
        options = ["-c", "safe.directory=/workspace"]
    return ["git", *options, *args]
