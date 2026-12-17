import os,registry
from pathlib import Path
from characters import host,server
assert Path(registry.__file__).resolve().parent==Path(os.environ['CORNER_ENGINE']).resolve()
for key,module in zip('HT',(host,server)):registry.register(key,module)
guests=['H','T']
order='MGDICRFVSKWHT'
assert set(guests)==set(registry._registered)
