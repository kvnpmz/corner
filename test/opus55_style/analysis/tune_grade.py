"""Grade one EXR with several post.py settings and print look stats vs the refs.

usage: python tune_grade.py IN.exr "k=v k=v" ["k=v ..."] ...
"""
import json
import os
import sys

sys.path.insert(0, "/workspace/test/opus55_style/work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402
import look_stats  # noqa: E402

KEYS = ["p1", "p5", "p50", "p95", "p99", "sat", "a", "b", "dark_a", "dark_b", "bright_a", "bright_b", "hf", "flat"]
refs = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_refs.jsonl")):
    d = json.loads(line)
    if d["label"] in ("fA", "fB"):
        refs[d["label"]] = d


def row(label, d):
    return "%-26s " % label[:26] + " ".join("%7.2f" % d[k] for k in KEYS)


print("%-26s " % "" + " ".join("%7s" % k for k in KEYS))
for k, d in refs.items():
    print(row(k, d))
src = sys.argv[1]
lin = post.load(src)
base = dict(post.P)
for spec in sys.argv[2:]:
    post.P.clear()
    post.P.update(base)
    post.parse(spec.split())
    img = post.grade(lin)
    print(row(spec or "default", look_stats.stats(img)))
