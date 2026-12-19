"""Series adapters from Four Stars and Half a Mile. A scene selects its own cast."""

from cornerctl.slot_guard import current
from importlib import import_module
from pathlib import Path

import registry
from directions import identifier, require


def register(actors, custom):
    defaults = dict(M="marv", G="gus", C="women", F="women")
    require(custom.keys() <= actors.keys(), "cast", "unlisted character override")
    for k in actors:
        require(identifier(k) and (k in defaults or k in custom), k, "add an adapter to craft.CAST")
        module = custom[k] if k in custom else import_module(f"ensemble.{defaults[k]}")
        path = Path(module.__file__).resolve()
        require(
            any(path.is_relative_to(Path.cwd() / d) for d in ("engine", current())),
            k,
            "use a live engine or episode module",
        )
        require(getattr(module, "KEY", k) == k, k, "adapter ID differs")
        registry.register(k, module)
    require(set(registry._registered) == actors.keys(), "roster", "unexpected registrations")
    return list(actors)
