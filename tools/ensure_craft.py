#!/usr/bin/env python3
"""Unpack a Craft AppImage once, into the host-mounted folder.

Usage:
  python3 tools/ensure_craft.py --list
  python3 tools/ensure_craft.py --name soundcraft
  python3 tools/ensure_craft.py --all soundcraft effectcraft designcraft

Source  : $CRAFT_APPS/<name>-<ver>-x86_64.AppImage
Target  : $CRAFT_APPS/_extracted/<name>/   (host bind mount, survives rebuild)
          CRAFT_APPS defaults to the workspace's Applications folder.
Result  : prints the path to the unpacked cli on success.
"""
import os, shutil, stat, subprocess, sys
from pathlib import Path

APPS = Path(os.environ.get("CRAFT_APPS") or
            Path(__file__).resolve().parent.parent / "Applications").expanduser()
DEST = APPS / "_extracted"


def find_appimage(name: str) -> Path | None:
    hits = sorted(p for p in APPS.glob(name + "-*.AppImage") if p.is_file())
    return hits[-1] if hits else None


def cli_of(root: Path, name: str) -> Path | None:
    for pat in ("usr/bin/%s-cli" % name, "usr/bin/%s" % name, "AppRun"):
        p = root / pat
        if p.exists():
            return p
    return None


def ensure(name: str) -> int:
    root = DEST / name
    if root.exists():
        cli = cli_of(root, name)
        if cli:
            print("ok %s %s" % (name, cli))
            return 0
        print("warn %s exists but no cli inside; remove %s and retry" % (name, root))
        return 1
    app = find_appimage(name)
    if not app:
        print("fail %s no AppImage in %s" % (name, APPS))
        return 1
    app.chmod(app.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    tmp = DEST / "_tmp" / name
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    r = subprocess.run([str(app), "--appimage-extract"], cwd=str(tmp),
                       capture_output=True, text=True, timeout=300)
    made = tmp / "squashfs-root"
    if not made.exists():
        print("fail %s extract: %s" % (name, (r.stderr or r.stdout).strip()[-160:]))
        return 1
    DEST.mkdir(exist_ok=True)
    made.rename(root)
    shutil.rmtree(tmp)
    cli = cli_of(root, name)
    if cli:
        cli.chmod(cli.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print("ok %s %s (%d MB)" % (name, cli, sum(f.stat().st_size for f in root.rglob('*') if f.is_file()) // 2**20))
    return 0


def main() -> int:
    a = sys.argv[1:]
    if "--list" in a or not a:
        have = sorted(p.name for p in DEST.iterdir() if p.is_dir() and not p.name.startswith("_")) if DEST.exists() else []
        avail = sorted({p.name.rsplit("-", 4)[0] for p in APPS.glob("*.AppImage")})
        print("unpacked:", " ".join(have) or "none")
        print("available:", " ".join(avail))
        return 0
    names = [x for x in a if not x.startswith("--")]
    bad = 0
    for n in names:
        bad += ensure(n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
