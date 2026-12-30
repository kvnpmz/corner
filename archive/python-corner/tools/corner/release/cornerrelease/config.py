"""Episode configuration. Every check comes from the managed release.toml in the slot."""

import copy
import tomllib
from pathlib import Path

from .errors import UsageError

DEFAULTS = {"verify": {"checker": "", "checker_shared": "", "reviews": []}}


def fill(template, **values):
    text = str(template)
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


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
