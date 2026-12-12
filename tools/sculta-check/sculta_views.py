#!/usr/bin/env python3
"""Four-view review sheet for a `.sculta` scene, without Blender.

This is the Sculta replacement for `blender-modeler/scripts/render_views.py`.
It is deliberately a wrapper, not a port: Sculta has its own zero-GPU studio
renderer behind `sculta render`, so there is no camera rig, no lighting rig and
no shading backends to reimplement here.

    python3 sculta_views.py model.sculta --out renders/iter_01
    python3 sculta_views.py model.sculta --out renders/iter_01 --size 768
    python3 sculta_views.py model.sculta --out renders/iter_01 --views front,right,top,iso

Default: one `sculta render --scene --view quad` call writes `<out>/sheet.png`
(Front / Right / Top / Iso tiled by Sculta). With `--views`, each named view is
rendered on its own at `--size` and tiled 2x2 by this script, which is how you
get a sharper sheet than Sculta's built-in quad.

Exit codes: 0 ok, 1 sculta failed or wrote no image, 2 usage error.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

DEFAULT_SCULTA = "/workspace/tools/sculta/target/release/sculta"
VIEWS = ("front", "right", "back", "top", "iso")
DEFAULT_VIEWS = ("front", "right", "top", "iso")
PAD = 6
BG = (31, 31, 34)


def find_sculta() -> str | None:
    """SCULTA_BIN, then the built binary, then PATH — same order as sculta_check."""
    for cand in (os.environ.get("SCULTA_BIN"), DEFAULT_SCULTA, shutil.which("sculta")):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    on_path = shutil.which("sculta")
    return on_path or None


def _run(sculta: str, script: str, out_png: str, view: str, size: int, scene: bool) -> None:
    cmd = [sculta, "render"]
    if scene:
        cmd.append("--scene")
    cmd += ["--size", str(size), "--view", view, "--out", out_png, script]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"sculta render failed for view {view!r} (exit {proc.returncode})\n"
            f"{proc.stderr.strip() or proc.stdout.strip()}"
        )
    if not os.path.isfile(out_png) or os.path.getsize(out_png) == 0:
        raise RuntimeError(f"sculta render wrote no image for view {view!r} -> {out_png}")


def _tile(tiles: list[str], out_png: str, cols: int = 2) -> tuple[int, int]:
    """Tile rendered views into one sheet. Returns the sheet size."""
    from PIL import Image

    imgs = [Image.open(p).convert("RGB") for p in tiles]
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new(
        "RGB", (cols * w + (cols + 1) * PAD, rows * h + (rows + 1) * PAD), BG
    )
    for k, im in enumerate(imgs):
        r, c = divmod(k, cols)
        sheet.paste(im, (PAD + c * (w + PAD), PAD + r * (h + PAD)))
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    return sheet.size


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="sculta_views.py",
        description="Four-view review sheet for a .sculta scene (Sculta-native, no Blender).",
        epilog="Exit codes: 0 ok, 1 sculta failed, 2 usage error.",
    )
    ap.add_argument("file", help=".sculta script to render")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--size", type=int, default=512, help="pixels per view (default 512)")
    ap.add_argument(
        "--views",
        help=f"comma-separated views to tile: {','.join(VIEWS)} "
        f"(default: Sculta's built-in quad)",
    )
    ap.add_argument("--name", default="sheet.png", help="output file name (default sheet.png)")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.file):
        print(f"USAGE ERROR: no such .sculta file: {args.file}", file=sys.stderr)
        return 2
    if args.size < 16:
        print("USAGE ERROR: --size must be >= 16", file=sys.stderr)
        return 2

    sculta = find_sculta()
    if not sculta:
        print(
            "TOOL ERROR: sculta binary not found. Set SCULTA_BIN or build "
            f"{DEFAULT_SCULTA}",
            file=sys.stderr,
        )
        return 1

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    sheet = os.path.join(out_dir, args.name)

    try:
        if args.views:
            views = [v.strip() for v in args.views.split(",") if v.strip()]
            bad = [v for v in views if v not in VIEWS]
            if bad:
                print(
                    f"USAGE ERROR: unknown view(s) {bad}; choose from {list(VIEWS)}",
                    file=sys.stderr,
                )
                return 2
            tiles: list[str] = []
            with tempfile.TemporaryDirectory() as tmp:
                for v in views:
                    p = os.path.join(tmp, f"{v}.png")
                    _run(sculta, args.file, p, v, args.size, scene=True)
                    tiles.append(p)
                w, h = _tile(tiles, sheet)
            print(f"RENDER: {sheet} ({len(views)} views, {w}x{h})")
        else:
            _run(sculta, args.file, sheet, "quad", args.size, scene=True)
            from PIL import Image

            with Image.open(sheet) as im:
                w, h = im.size
            print(f"RENDER: {sheet} (quad, {w}x{h})")
    except RuntimeError as exc:
        print(f"TOOL ERROR: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"TOOL ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
