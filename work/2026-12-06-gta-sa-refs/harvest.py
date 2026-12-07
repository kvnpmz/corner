#!/usr/bin/env python3
"""Harvest image candidates from Bing Images for the GTA:SA PS2 reference set.

Read-only w.r.t. the rest of the repo: everything lands under
work/2026-12-06-gta-sa-refs/raw/. Candidates are unfiltered; curation is manual.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
QUERIES = [
    "gta san andreas ps2 screenshot cutscene",
    "gta san andreas ps2 cutscene 2004 screenshot",
    "gta san andreas cutscene car ps2",
    "gta san andreas cutscene close up face ps2",
    "gta san andreas ps2 night street screenshot",
    "gta san andreas countryside ps2 screenshot",
    "gta san andreas interior cutscene ps2",
    "gta san andreas pedestrian model ps2",
    "gta vice city ps2 cutscene screenshot",
    "gta san andreas original ps2 480i screenshot",
]


def fetch(url: str, out: Path) -> bool:
    if out.exists() and out.stat().st_size > 2000:
        return True
    r = subprocess.run(
        ["curl", "-sSL", "--max-time", "40", "-A", UA, "-o", str(out), url],
        capture_output=True,
        text=True,
    )
    return r.returncode == 0 and out.exists() and out.stat().st_size > 2000


def parse(page: str):
    out = []
    for m in re.finditer(r'm="(\{[^"]*?\})"', page):
        blob = html.unescape(m.group(1))
        try:
            d = json.loads(blob)
        except Exception:
            continue
        murl = d.get("murl")
        if not murl:
            continue
        out.append(
            {"murl": murl, "purl": d.get("purl", ""), "t": (d.get("t") or "")[:120]}
        )
    return out


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "thumb").mkdir(exist_ok=True)
    cand = []
    for qi, q in enumerate(QUERIES):
        for page in (1, 36, 71):
            url = (
                "https://www.bing.com/images/search?q="
                + re.sub(r"\s+", "+", q)
                + f"&first={page}&form=HDRSC2"
            )
            f = RAW / f"bing_q{qi:02d}_p{page:03d}.html"
            if not fetch(url, f):
                print(f"skip {q} p{page}", file=sys.stderr)
                continue
            rows = parse(f.read_text(encoding="utf-8", errors="ignore"))
            for r in rows:
                r["query"] = q
            cand.extend(rows)
            print(f"{q} p{page}: {len(rows)}")
    seen, uniq = set(), []
    for c in cand:
        if c["murl"] in seen:
            continue
        seen.add(c["murl"])
        uniq.append(c)
    (RAW / "candidates.json").write_text(json.dumps(uniq, indent=1), encoding="utf-8")
    print("unique candidates:", len(uniq))

    manifest = []
    for i, c in enumerate(uniq):
        ext = re.sub(r"[?#].*$", "", c["murl"]).rsplit(".", 1)
        ext = ext[-1].lower() if len(ext) == 2 else "jpg"
        if ext not in {"jpg", "jpeg", "png", "webp", "bmp", "gif"}:
            ext = "jpg"
        name = f"c{i:03d}.{ext}"
        out = RAW / "thumb" / name
        if not fetch(c["murl"], out):
            continue
        h = hashlib.sha1(out.read_bytes()).hexdigest()
        c = dict(c)
        c["file"] = str(out.relative_to(ROOT))
        c["sha1"] = h
        c["bytes"] = out.stat().st_size
        manifest.append(c)
    uniq_hashes, deduped = set(), []
    for c in manifest:
        if c["sha1"] in uniq_hashes:
            (ROOT / c["file"]).unlink(missing_ok=True)
            continue
        uniq_hashes.add(c["sha1"])
        deduped.append(c)
    (RAW / "downloaded.json").write_text(json.dumps(deduped, indent=1), encoding="utf-8")
    print("downloaded unique:", len(deduped))


if __name__ == "__main__":
    main()
