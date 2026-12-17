import os,registry
from pathlib import Path
from characters import skip
assert Path(registry.__file__).resolve().parent==Path(os.environ['CORNER_ENGINE']).resolve()
registry.register("T",skip)
from characters import ex
registry.register("X", ex)
guests=["X","T"]
order="MGDEIORXBSPCJVLKNAFTW"
