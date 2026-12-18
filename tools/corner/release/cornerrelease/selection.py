"""Identify the source revision used for a release."""

import subprocess

from .errors import GuardError


def revision(project):
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--verify", "HEAD"], cwd=project.root,
            text=True, stderr=subprocess.PIPE
        ).strip()
    except subprocess.CalledProcessError as exc:
        raise GuardError("commit the episode sources before release") from exc
