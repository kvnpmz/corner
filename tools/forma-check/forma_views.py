#!/usr/bin/env python3
"""Four-view review sheet for a `.forma` scene, without Blender.

This is the Forma replacement for `blender-modeler/scripts/render_views.py`.
It is deliberately a wrapper, not a port: Forma has its own zero-GPU studio
renderer behind `forma render`, so there is no camera rig, no lighting rig and
no shading backends to reimplement here.

    python3 forma_views.py model.forma --out renders/iter_01
    python3 forma_views.py model.forma --out renders/iter_01 --size 768
    python3 forma_views.py model.forma --out renders/iter_01 --views front,right,top,iso

Default: one `forma render --scene --view quad` call writes `<out>/sheet.png`
(Front / Right / Top / Iso tiled by Forma). With `--views`, each named view is
rendered on its own at `--size` and tiled 2x2 by this script, which is how you
get a sharper sheet than Forma's built-in quad.

Exit codes: 0 ok, 1 forma failed or wrote no image, 2 usage error.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

DEFAULT_FORMA = "/workspace/tools/forma/target/release/forma"
VIEWS = ("front", "right", "back", "top", "iso")
DEFAULT_VIEWS = ("front", "right", "top", "iso")
PAD = 6
BG = (31, 31, 34)


def find_forma() -> str | None:
    """FORMA_BIN, then the built binary, then PATH — same order as forma_check."""
    for cand in (os.environ.get("FORMA_BIN"), DEFAULT_FORMA, shutil.which("forma")):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    on_path = shutil.which("forma")
    return on_path or None


def _run(forma: str, script: str, out_png: str, view: str, size: int, scene: bool) -> None:
    cmd = [forma, "render"]
    if scene:
        cmd.append("--scene")
    cmd += ["--size", str(size), "--view", view, "--out", out_png, script]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"forma render failed for view {view!r} (exit {proc.returncode})\n"
            f"{proc.stderr.strip() or proc.stdout.strip()}"
        )
    if not os.path.isfile(out_png) or os.path.getsize(out_png) == 0:
        raise RuntimeError(f"forma render wrote no image for view {view!r} -> {out_png}")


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
        prog="forma_views.py",
        description="Four-view review sheet for a .forma scene (Forma-native, no Blender).",
        epilog="Exit codes: 0 ok, 1 forma failed, 2 usage error.",
    )
    ap.add_argument("file", help=".forma script to render")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--size", type=int, default=512, help="pixels per view (default 512)")
    ap.add_argument(
        "--views",
        help=f"comma-separated views to tile: {','.join(VIEWS)} "
        f"(default: Forma's built-in quad)",
    )
    ap.add_argument("--name", default="sheet.png", help="output file name (default sheet.png)")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.file):
        print(f"USAGE ERROR: no such .forma file: {args.file}", file=sys.stderr)
        return 2
    if args.size < 16:
        print("USAGE ERROR: --size must be >= 16", file=sys.stderr)
        return 2

    forma = find_forma()
    if not forma:
        print(
            "TOOL ERROR: forma binary not found. Set FORMA_BIN or build "
            f"{DEFAULT_FORMA}",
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
                    _run(forma, args.file, p, v, args.size, scene=True)
                    tiles.append(p)
                w, h = _tile(tiles, sheet)
            print(f"RENDER: {sheet} ({len(views)} views, {w}x{h})")
        else:
            _run(forma, args.file, sheet, "quad", args.size, scene=True)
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
