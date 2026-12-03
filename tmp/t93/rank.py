#!/usr/bin/env python3
"""Print a sweep_shot result: per-candidate hits, deltas and misses.

Usage: python tmp/t93/rank.py <outdir>/result.json
"""
import json
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    d = json.loads(path.read_text())
    print("shot=%s times=%s pass=%d/%d" % (d["shot"], d["times"],
                                           d["passing"], len(d["ranked"])))
    for row in d["ranked"]:
        print("%2d %-18s %.3f (%d/6) ssim=%s" % (
            row["rank"], row["name"], row["score"], row["hits"],
            ",".join("%.3f" % v for v in row["ssim"])))
        for det in row["deltas"]:
            flag = " " if det["ok"] else "*"
            print("   %s%s %-8s gen=%+.4f ref=%+.4f" % (
                flag, det["interval"], det["metric"], det["gen"], det["ref"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
