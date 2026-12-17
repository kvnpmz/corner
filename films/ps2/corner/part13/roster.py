import os,registry
from pathlib import Path
from characters import mother,father
assert Path(registry.__file__).resolve().parent==Path(os.environ['CORNER_ENGINE']).resolve()
for key,module in zip('YQ',(mother,father)):registry.register(key,module)
guests=['Y','Q']
order='MGDICRFVSKWYQ'
assert set(guests)==set(registry._registered)
