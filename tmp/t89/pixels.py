#!/usr/bin/env python3
"""Pixel-level unchanged proof: base render vs final render, per still.

PNG bytes are metadata-unstable, so compare decoded pixels: identical flag,
max abs pixel delta and SSIM.  Worktree-local.

Usage: python tmp/t89/pixels.py <dir_a> <dir_b>
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
import picture_gate as pg  # noqa: E402


def main():
    a = Path(sys.argv[1]).resolve()
    b = Path(sys.argv[2]).resolve()
    rows = []
    for p in sorted(a.glob("*.png")):
        q = b / p.name
        ia = pg.load_bgr(str(p))
        ib = pg.load_bgr(str(q))
        d = np.abs(ia.astype(np.int16) - ib.astype(np.int16))
        row = {"still": p.stem, "maxdiff": int(d.max()),
               "meandiff": round(float(d.mean()), 4),
               "identical": bool(d.max() == 0),
               "ssim": round(pg.ssim(ia, ib), 6)}
        rows.append(row)
        print("%-10s maxdiff=%3d meandiff=%.4f identical=%s ssim=%.6f"
              % (row["still"], row["maxdiff"], row["meandiff"],
                 row["identical"], row["ssim"]))
    other = [r for r in rows if not r["still"].startswith(("c13", "c14"))]
    changed = [r for r in rows if r["still"].startswith(("c13", "c14"))]
    print("SUMMARY stills=%d other12=%d identical=%d changed12=%d changed_c13c14=%d"
          % (len(rows), len(other), sum(1 for r in other if r["identical"]),
             sum(1 for r in other if not r["identical"]), len(changed)))
    print("OTHER12 max over all: maxdiff=%d ssim_min=%.6f"
          % (max(r["maxdiff"] for r in other), min(r["ssim"] for r in other)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
