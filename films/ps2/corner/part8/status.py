from sound import *
from pathlib import Path as P
import re

history = {}
for n in (6, 7):
    f = P("out/part%d/source_hashes.json" % n)
    history[f.name + str(n)] = len(json.load(f.open()))
    for k, h in json.load(f.open()).items():
        assert digest(k) == h, k
hashes = json.load(open("out/part7/comparisons/preservation.json"))["master_and_production"]
hashes.update(
    {
        "out/part7.mp4": "32545cf27573300e705ccb67ae7333eba7ead745d264c91d2bf08be1b0b35320",
        "out/part7/Part-7-production.zip": "002a7de746dd3575d4f8b201ca4b311a9935d6bb0fd6eb802a0da7779e90d184",
    }
)
# The original Part 7 proof records the former export path verbatim.
# Resolve the signed Part 6 ZIP at its verified permanent location.
old = "/mnt/data/Part-6-production.zip"
if old in hashes:
    hashes["out/legacy-deliveries/Part-6-production.zip"] = hashes.pop(old)
for k, h in hashes.items():
    assert digest(k) == h
f = P("out/part8/verification/before.sha256")
sp.run(["sha256sum", "-c", "--quiet", f], check=True)
dump(
    "out/part8/verification/preservation.json",
    dict(files=len(f.read_text().splitlines()), history=history, hashes=hashes, result="pass"),
)
