"""One check result, and the clean environment every check runs in."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Result:
    name: str
    status: str
    detail: str = ""

    @property
    def failed(self):
        return self.status == "FAIL"


def base_env(root=None, *, limits=None):
    from cornerctl import resources
    from cornerctl.config import load_config

    env = {
        key: value
        for key, value in os.environ.items()
        if key in ("PATH", "LANG", "LANGUAGE", "LC_ALL", "TZ", "TERM", "XDG_RUNTIME_DIR")
    }
    env["PATH"] = "/workspace/venv/bin:" + env.get("PATH", "/usr/local/bin:/usr/bin:/bin")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    env["OPENBLAS_NUM_THREADS"] = "1"
    for key in ("CORNER_ENGINE", "PYTHONPATH", "PYTHONHOME", "PYTHONOPTIMIZE"):
        env.pop(key, None)
    if root is not None:
        tmp = Path(root) / "tmp"
        tmp.mkdir(parents=True, exist_ok=True)
        env.update(
            HOME=str(tmp),
            TMPDIR=str(tmp),
            XDG_CACHE_HOME=str(tmp / "cache"),
            PYTHONNOUSERSITE="1",
            HF_HUB_OFFLINE="1",
            UV_OFFLINE="1",
            PIP_NO_INDEX="1",
        )
    env.update(resources.environment(limits or load_config()["limits"]))
    return env
