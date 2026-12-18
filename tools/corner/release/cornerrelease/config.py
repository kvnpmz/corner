"""Episode configuration: verification and guide defaults."""

import copy
import tomllib
from pathlib import Path

from .errors import UsageError

DEFAULTS = {
    "verify": {
        "checker": "",
        "checker_shared": "/workspace/tools/video_check.py",
        "video_check": [
            "sh",
            "next/run",
            "{checker}",
            "next",
            "--root",
            "{root}",
            "--force",
        ],
        "video_check_deep": [
            "sh",
            "next/run",
            "{checker}",
            "next",
            "--root",
            "{root}",
            "--force",
            "--deep",
        ],
        "engine_check": [
            "sh",
            "next/run",
            "engine/check.py",
            "next",
            "{master}",
        ],
        "pass_prefix": "PASS next ",
        "reviews": [
            {
                "name": "gates",
                "script": "next/gates.py",
                "command": ["sh", "next/run", "next/gates.py"],
                "required": True,
            },
            {
                "name": "captions",
                "script": "next/captions_check.py",
                "command": ["sh", "next/run", "next/captions_check.py"],
                "required": True,
            },
            {
                "name": "opening",
                "script": "next/opening.py",
                "command": ["sh", "next/run", "next/opening.py", "{master}"],
                "required": True,
            },
            {
                "name": "performance",
                "script": "next/performance_review.py",
                "command": [
                    "sh",
                    "next/run",
                    "next/performance_review.py",
                    "{master}",
                ],
                "required": True,
            },
            {
                "name": "eyes",
                "script": "next/eye_review.py",
                "command": ["sh", "next/run", "next/eye_review.py"],
                "required": True,
            },
            {
                "name": "sightlines",
                "script": "next/sightlines.py",
                "command": ["sh", "next/run", "next/sightlines.py"],
                "required": True,
            },
        ],
    },
    "guides": {
        "card": "EPISODE.md",
        "plan_next": "PLAN_NEXT.md",
        "filmmaking": "FILMMAKING.md",
        "max_lines": 15,
    },
    "episode": {"title": ""},
}


def fill(template, **values):
    text = str(template)
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


def fill_command(command, **values):
    return [fill(token, **values) for token in command]


def _merge(base, extra):
    result = copy.deepcopy(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def _read_toml(path):
    if not path.is_file():
        return {}
    try:
        with open(path, "rb") as stream:
            return tomllib.load(stream)
    except tomllib.TOMLDecodeError as exc:
        raise UsageError(f"bad TOML in {path}: {exc}") from exc


def load(project, override_dir=None):
    config = copy.deepcopy(DEFAULTS)
    local = Path(project.part) / "release.toml"
    local_data = _read_toml(local)
    override = Path(override_dir) / f"part{project.n}.toml" if override_dir is not None else None
    override_data = _read_toml(override) if override is not None else {}
    config = _merge(config, local_data)
    config = _merge(config, override_data)
    config["_sources"] = [
        str(path)
        for path in (
            local,
            override,
        )
        if path is not None and Path(path).is_file()
    ]
    for review in config["verify"]["reviews"]:
        review.setdefault("required", False)
    return config
