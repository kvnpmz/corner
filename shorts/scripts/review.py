#!/usr/bin/env python3
"""Look at the stills before paying for the render.

  review.py --project <abs>            report on frames/stills
  review.py --project <abs> --findings write pilot/findings.jsonl rows

One line per beat that looks wrong: blank, too dark, too flat, or the subject is
too small. Exit 0 even with findings: the caller decides.
"""
import json
import sys
from pathlib import Path

from PIL import Image


def die(r):
    print("STEP fail review " + r)
    sys.exit(1)


def luma(img):
    g = img.convert("L")
    px = list(g.getdata())
    n = len(px)
    mean = sum(px) / n
    var = sum((p - mean) ** 2 for p in px) / n
    return mean, var ** 0.5


def subject_share(img):
    """How much of the frame is not the flat backdrop: a crude subject measure."""
    g = img.convert("L").resize((160, 284))
    px = list(g.getdata())
    px.sort()
    bg = px[int(len(px) * 0.5)]
    hot = sum(1 for p in px if abs(p - bg) > 18)
    return hot / len(px)


def main() -> int:
    a = sys.argv[1:]
    proj = Path(a[a.index("--project") + 1]).resolve()
    spec_p = proj / "scene" / "spec.json"
    stills = sorted((proj / "frames" / "stills").glob("*.png"))
    if not stills:
        die("no stills; run frames.py --stills first")
    scenes = []
    if spec_p.exists():
        scenes = json.loads(spec_p.read_text()).get("scenes") or []
    if len(scenes) != len(stills):
        print("note: %d stills for %d scenes; pairing by order" % (len(stills), len(scenes)))

    rows = []
    for i, p in enumerate(stills):
        sc = scenes[i] if i < len(scenes) else {}
        sid = sc.get("id") or p.stem
        try:
            img = Image.open(p)
            img.load()
        except Exception as e:
            rows.append({"sev": "fail", "beat": sid, "code": "unreadable", "value": str(e)})
            continue
        mean, sd = luma(img)
        share = subject_share(img)
        if sd < 2.5:
            rows.append({"sev": "fail", "beat": sid, "code": "blank",
                         "value": round(sd, 2)})
        elif mean < 16:
            rows.append({"sev": "warn", "beat": sid, "code": "dark",
                         "value": round(mean, 1)})
        elif sd < 9:
            rows.append({"sev": "warn", "beat": sid, "code": "flat",
                         "value": round(sd, 1)})
        if share < 0.02:
            rows.append({"sev": "warn", "beat": sid, "code": "empty",
                         "value": round(share, 3)})
        print("%-8s mean=%-6.1f sd=%-6.1f subject=%-5.3f %s"
              % (sid, mean, sd, share, p.name))

    for r in rows:
        print("FIND %(sev)s role=c code=%(code)s beat=%(beat)s value=%(value)s" % r)
    out = proj / "pilot" / "findings.jsonl"
    if "--findings" in a:
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print("wrote " + str(out))
    print("STEP ok review %d stills, %d findings" % (len(stills), len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
