"""The Part 15 cast: Marv and Gus on the V4 figure, registered in the live engine."""
import os
from pathlib import Path

import registry
from characters import gus, marv

assert Path(registry.__file__).resolve().parent == Path(os.environ["CORNER_ENGINE"]).resolve()
order = "MG"
for key, module in zip(order, (marv, gus)):
    registry.register(key, module)
assert set(order) == set(registry._registered)
