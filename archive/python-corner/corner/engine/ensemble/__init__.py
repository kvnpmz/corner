"""Series adapters from Four Stars and Half a Mile. A scene selects its own cast."""

from cornerctl.slot_guard import current
from importlib import import_module
from pathlib import Path

import registry
from directions import identifier, require
from ensemble import shirts


class Staged:
    """One character whose pose also carries out the scene: feet, hands, seat, table and contact."""

    def __init__(self, key, module):
        self.key, self.module = key, module

    def __getattr__(self, name):
        return getattr(self.module, name)

    def pose(self, row, frame):
        import business
        return business.finish(self.key, self.module.pose(row, frame), frame)


def register(actors, custom):
    """Cast the actors. A man the film leaves out of its overrides wears his series shirt."""
    defaults = dict(M="marv", G="gus", C="women", F="women")
    require(custom.keys() <= actors.keys(), "cast", "unlisted character override")
    worn = int(current().name.removeprefix("part")) >= shirts.SINCE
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
        if worn and k in ("M", "G") and k not in custom:
            module = shirts.Shirted(module)
        registry.register(k, Staged(k, module))
    require(set(registry._registered) == actors.keys(), "roster", "unexpected registrations")
    return list(actors)
