"""Subprocess checks with full logs and short, useful failures."""

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

ERROR_LINE = re.compile(r"(?m)^(?:FAIL\b|Traceback\b|AssertionError\b|.*\bError\b)")


@dataclass
class Result:
    name: str
    status: str
    detail: str = ""

    @property
    def failed(self):
        return self.status == "FAIL"


def read_head(path, limit=4096):
    with open(path, "rb") as stream:
        return stream.read(limit).decode(errors="replace")


def read_tail(path, limit=4096):
    size = Path(path).stat().st_size
    with open(path, "rb") as stream:
        stream.seek(max(0, size - limit))
        return stream.read().decode(errors="replace")


def excerpt(path, cap=2048, context=20):
    text = Path(path).read_text(errors="replace")
    match = ERROR_LINE.search(text)
    if not match:
        return text[-cap:].strip()
    start = text.rfind("\n", 0, match.start())
    start = 0 if start < 0 else start + 1
    end = text.find("\n", match.end())
    lines = text[start:].splitlines()[:context]
    return "\n".join(lines)[:cap].strip()


class Commands:
    def __init__(self, root, logdir):
        self.root = Path(root)
        self.logdir = Path(logdir)
        self.logdir.mkdir(parents=True, exist_ok=True)

    def sublog(self, step, name):
        return self.logdir / f"{step}-{name}.log"

    def run(self, cmd, log, *, cwd=None, env=None):
        cmd = [str(token) for token in cmd]
        with open(log, "ab") as stream:
            stream.write(("\nRUN " + " ".join(cmd) + "\n").encode())
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(cwd or self.root),
                    env=env,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                )
                code = proc.returncode
            except FileNotFoundError as exc:
                stream.write(f"MISSING COMMAND {exc}\n".encode())
                code = 127
            except PermissionError as exc:
                stream.write(f"PERMISSION {exc}\n".encode())
                code = 126
        return code

    def check(self, name, cmd, log, *, prefix=None, required=True, cwd=None, env=None):
        if not Path(cmd[0]).exists() and not _on_path(cmd[0]):
            if not required:
                return Result(name, "SKIP", f"{cmd[0]} not found")
            return Result(name, "FAIL", f"missing command {cmd[0]}")
        code = self.run(cmd, log, cwd=cwd, env=env)
        head = read_head(log)
        if code != 0:
            return Result(name, "FAIL", excerpt(log) or f"exit {code}")
        if prefix and prefix not in head:
            return Result(name, "FAIL", f"exit 0 without {prefix!r}")
        return Result(name, "PASS", "")


def _on_path(name):
    if os.sep in str(name):
        return False
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if folder and (Path(folder) / name).is_file():
            return True
    return False


def base_env(root=None):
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
    return env
