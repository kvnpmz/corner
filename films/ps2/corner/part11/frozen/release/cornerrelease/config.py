"""Episode configuration: defaults that reproduce Part 10, plus optional TOML."""

import copy
import tomllib
from pathlib import Path

from .errors import UsageError

DEFAULTS = {
    "verify": {
        "checker": "out/part{n}/checker/tools/video_check.py",
        "checker_shared": "/workspace/tools/video_check.py",
        "video_check": [
            "sh",
            "part{n}/run",
            "{checker}",
            "{ep}",
            "--root",
            "{root}",
            "--force",
        ],
        "video_check_deep": [
            "sh",
            "part{n}/run",
            "{checker}",
            "{ep}",
            "--root",
            "{root}",
            "--force",
            "--deep",
        ],
        "engine_check": [
            "sh",
            "part{n}/run",
            "part{n}/frozen/engine/check.py",
            "part{n}",
            "{master}",
        ],
        "pass_prefix": "PASS part{n} ",
        "render_proof": ["sh", "part{n}/run", "part{n}/render_proof.py", "{mode}"],
        "proof_script": "part{n}/render_proof.py",
        "proof_outputs": ["out/part{n}/verification/release/{mode}.json"],
        "proof_keys": ["frames", "rgb", "renderer", "msaa", "width"],
        "proof_required": False,
        "frames": [],
        "history": True,
        "reviews": [
            {
                "name": "gates",
                "script": "part{n}/gates.py",
                "command": ["sh", "part{n}/run", "part{n}/gates.py"],
                "required": True,
            },
            {
                "name": "captions",
                "script": "part{n}/captions_check.py",
                "command": ["sh", "part{n}/run", "part{n}/captions_check.py"],
                "required": True,
            },
            {
                "name": "opening",
                "script": "part{n}/opening.py",
                "command": ["sh", "part{n}/run", "part{n}/opening.py", "{master}"],
                "required": True,
            },
            {
                "name": "performance",
                "script": "part{n}/performance_review.py",
                "command": [
                    "sh",
                    "part{n}/run",
                    "part{n}/performance_review.py",
                    "{master}",
                ],
                "required": True,
            },
            {
                "name": "eyes",
                "script": "part{n}/eye_review.py",
                "command": ["sh", "part{n}/run", "part{n}/eye_review.py"],
                "required": True,
            },
            {
                "name": "sightlines",
                "script": "part{n}/sightlines.py",
                "command": ["sh", "part{n}/run", "part{n}/sightlines.py"],
                "required": True,
            },
        ],
    },
    "pack": {
        "docs": ["EPISODE.md", "SCRIPT.md", "README.md", "INDEX.md"],
        "docs_required": ["EPISODE.md", "SCRIPT.md"],
        "iterations": ["01", "02"],
        "strict_links": True,
        "extra_inputs": [],
        "extra_artifacts": [],
        "extra_sources": [],
        "extra_docs": [],
        "extra_dirs": [],
    },
    "rebuild": {
        "commands": [["bash", "build_part{n}.sh"]],
        "promote": True,
        "verify": True,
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
    config = _merge(config, _read_toml(local))
    if override_dir is not None:
        override = Path(override_dir) / f"part{project.n}.toml"
        config = _merge(config, _read_toml(override))
    config["_sources"] = [
        str(path)
        for path in (
            local,
            Path(override_dir) / f"part{project.n}.toml" if override_dir else None,
        )
        if path is not None and Path(path).is_file()
    ]
    for review in config["verify"]["reviews"]:
        review.setdefault("required", False)
    docs = list(config["pack"].get("docs", []))
    for name in config["pack"].get("extra_docs", []):
        if name not in docs:
            docs.append(name)
    config["pack"]["docs"] = docs
    return config
