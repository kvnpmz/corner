"""Register exactly the cast named in the edit, including offscreen actors."""
import os
from pathlib import Path

import craft
import ensemble
import registry
from directions import read, require

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1] / "engine"
require(Path(os.environ["CORNER_ENGINE"]).resolve() == ENGINE == Path(registry.__file__).resolve().parent,
        "registry", "restore live engine")
order = ensemble.register(read(HERE / "cues.json")["actors"], getattr(craft, "CAST", {}))
