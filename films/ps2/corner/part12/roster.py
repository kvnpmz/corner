import os,registry
from pathlib import Path
from characters import skip
assert Path(registry.__file__).resolve().parent==Path(os.environ['CORNER_ENGINE']).resolve()
registry.register("T",skip)
from characters import ex
registry.register("X", ex)
guests=["X","T"]
order="MGDEIORXBSPCJVLKNAFTW"
from characters import mother,father,husband
for key,module in zip('YQH',(mother,father,husband)):
    registry.register(key,module)
    guests.append(key)
order+='YQH'
assert len(set(order))==len(order) and set(guests)==set(registry._registered)
