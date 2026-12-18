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
            "part{n}",
            "--root",
            "{root}",
            "--force",
        ],
        "video_check_deep": [
            "sh",
            "part{n}/run",
            "{checker}",
            "part{n}",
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


def _previous_config(project, override_dir):
    for n in range(project.n - 1, 0, -1):
        local = project.root / f"part{n}" / "release.toml"
        extra = Path(override_dir) / f"part{n}.toml" if override_dir else None
        if local.is_file() or (extra is not None and extra.is_file()):
            return n, local, extra
    return None, None, None


def _renumber(value, old, new):
    if isinstance(value, str):
        return value.replace(f"part{old}", f"part{new}")
    if isinstance(value, list):
        return [_renumber(item, old, new) for item in value]
    if isinstance(value, dict):
        return {key: _renumber(item, old, new) for key, item in value.items()}
    return value


def _carry(project, override_dir):
    old, local, extra = _previous_config(project, override_dir)
    if old is None:
        return {}, [], ""
    base = _read_toml(local)
    if extra is not None:
        base = _merge(base, _read_toml(extra))
    picked = {}
    pack = {
        key: copy.deepcopy(base["pack"][key])
        for key in ("extra_sources", "extra_dirs")
        if isinstance(base.get("pack"), dict) and key in base["pack"]
    }
    rebuild = {
        key: copy.deepcopy(base["rebuild"][key])
        for key in ("commands",)
        if isinstance(base.get("rebuild"), dict) and key in base["rebuild"]
    }
    if pack:
        picked["pack"] = pack
    if rebuild:
        picked["rebuild"] = rebuild
    picked = _renumber(picked, old, project.n)
    if "extra_sources" in picked.get("pack", {}):
        found = {
            rel
            for rel in picked["pack"]["extra_sources"]
            if (project.root / str(rel)).is_file()
        }
        for name in ("compare.json", "ensemble.json", "trials.json"):
            rel = f"out/part{project.n}/{name}"
            if (project.root / rel).is_file():
                found.add(rel)
        for path in project.out.glob("clip-*.mp4"):
            if path.is_file():
                found.add(f"out/part{project.n}/{path.name}")
        picked["pack"]["extra_sources"] = sorted(found)
    labels = []
    for path in (local, extra):
        if path is None or not path.is_file():
            continue
        try:
            labels.append(str(path.relative_to(project.root)))
        except ValueError:
            labels.append(str(path))
    return picked, list(picked), ", ".join(labels)


def load(project, override_dir=None):
    config = copy.deepcopy(DEFAULTS)
    local = Path(project.part) / "release.toml"
    local_data = _read_toml(local)
    override = Path(override_dir) / f"part{project.n}.toml" if override_dir is not None else None
    override_data = _read_toml(override) if override is not None else {}
    config = _merge(config, local_data)
    config = _merge(config, override_data)
    carried, sections, origin = {}, [], ""
    if not local_data and not override_data:
        carried, sections, origin = _carry(project, override_dir)
        config = _merge(config, carried)
    explicit_iterations = any(
        isinstance(data.get("pack"), dict) and "iterations" in data["pack"]
        for data in (local_data, override_data)
    )
    if not explicit_iterations:
        folder = project.out / "iterations"
        if folder.is_dir():
            config["pack"]["iterations"] = sorted(
                path.name
                for path in folder.iterdir()
                if path.is_dir() and not path.name.startswith(".")
            )
    config["_sources"] = [
        str(path)
        for path in (
            local,
            override,
        )
        if path is not None and Path(path).is_file()
    ]
    config["_carried"] = sections
    config["_carried_from"] = origin
    for review in config["verify"]["reviews"]:
        review.setdefault("required", False)
    docs = list(config["pack"].get("docs", []))
    for name in config["pack"].get("extra_docs", []):
        if name not in docs:
            docs.append(name)
    config["pack"]["docs"] = docs
    return config
