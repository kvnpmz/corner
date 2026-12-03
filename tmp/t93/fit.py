#!/usr/bin/env python3
"""Ridge-fit gen two-time deltas against camera key values; predict knobs.

Usage: python tmp/t93/fit.py <params.json> <shot> <outdir>...
Loads every sweep result.json, builds features from each candidate's camera
key overrides (missing channels from the params file), fits the 6 deltas and
prints coefficients plus the best grid points under the gate's own rule.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

CH = ("yaw", "pitch", "rad", "lift")


def load(params, shot, dirs):
    cur = (params["shots"][shot].get("camera") or {})
    rows = []
    for d in dirs:
        res = json.loads((Path(d) / "result.json").read_text())
        for row in res["ranked"]:
            keys = dict((c, [float(v) for v in cur.get(c, [0, 0, 0])])
                        for c in CH)
            ov = row.get("override") or {}
            for c, v in ((ov.get("camera") or {}).get("keys") or {}).items():
                if c in keys and isinstance(v, list) and len(v) == 3:
                    keys[c] = [float(x) for x in v]
            x = []
            for c in CH:
                x.extend(keys[c])
            y = []
            for det in row["deltas"]:
                y.append(det["gen"])
            rows.append((np.array(x), np.array(y), row["name"], keys,
                         [d["ref"] for d in row["deltas"]]))
    return rows


def main():
    params = json.loads(Path(sys.argv[1]).read_text())
    shot = sys.argv[2]
    rows = load(params, shot, sys.argv[3:])
    X = np.array([r[0] for r in rows])
    Y = np.array([r[1] for r in rows])
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Xn = (X - mu) / sd
    lam = 0.5
    A = Xn.T @ Xn + lam * np.eye(Xn.shape[1])
    W = np.linalg.solve(A, Xn.T @ Y)
    resid = Y - Xn @ W
    print("n=%d rms per metric: %s" % (
        len(rows), " ".join("%.4f" % v for v in np.sqrt((resid ** 2).mean(0)))))
    names = ["%s%d" % (c[0], i) for c in CH for i in range(3)]
    for i, m in enumerate(["0-1cov", "0-1cx", "0-1cy", "1-2cov", "1-2cx",
                           "1-2cy"]):
        top = sorted(zip(names, W[:, i]), key=lambda t: -abs(t[1]))[:4]
        print("%-8s %s" % (m, "  ".join("%s=%+.4f" % t for t in top)))
    ref = rows[0][4]
    print("ref deltas:", ["%+.4f" % v for v in ref])


if __name__ == "__main__":
    main()
