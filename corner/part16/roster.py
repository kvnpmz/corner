"""The Part 16 cast: Marv and Gus on the V4 figure, registered in the live engine."""
import os
from pathlib import Path

import registry
from characters import gus, marv, women

HERE = Path(__file__).resolve().parent
ENGINE = Path(os.environ["CORNER_ENGINE"]).resolve()
assert ENGINE == (HERE / "frozen/engine" if (HERE / "frozen").exists() else HERE.parent / "engine")
assert Path(registry.__file__).resolve().parent == ENGINE
order = "MGCF"
for key, module in zip(order, (marv, gus, women, women)):
    registry.register(key, module)
assert set(order) == set(registry._registered)
