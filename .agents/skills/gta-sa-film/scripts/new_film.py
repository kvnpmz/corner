#!/usr/bin/env python3
"""new_film.py - scaffold a new film from this skill's kit, then get out of the way.

    python3 scripts/new_film.py /workspace/films/ps2/eastside
    python3 scripts/new_film.py --check /workspace/films/ps2/eastside   # verify the layout

It copies the generators and the binding layer, writes a `build.sh` wired for this film, and
stops there. It does **not** write a street, shots, blocking or a story: those are the film, and
a scaffold that decides them is a template of one film rather than a vocabulary. See
`../STYLE_CARD.md` §2 for the list of things every film must author for itself.

What it does write is `scene.ts` — with the numeric conventions in place and the shot list empty
apart from one commented example — because the *units* of a framing are craft, not authorship.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, ".."))

BUILD = r"""#!/usr/bin/env bash
# build.sh - the whole chain, from source to out/master.mp4.  One command rebuilds the
# deliverable.  Run from anywhere; it cd's to its own folder.
#
#   1. textures.py    painted surfaces -> tex/*.png + manifest, each seam-tested
#   2. street.py      the component library -> *.forma + scene/lint.txt
#   3. cast_export.py actors -> media/cast/*.glb
#   4. forma          geometry, one .glb per material group
#   5. uvbake.py      world-scale UVs + faceted normals (forma cannot bind an image)
#   6. raea           900 frames at 540x960, silent
#   7. ffmpeg         lanczos 540 -> 720 (the era's softness)
#   8. grade_dir.py   one warm grade, <= 14 %
#   9. ffmpeg         h264 / yuv420p / faststart / -an, then verify 900 frames
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea
PY=python3
SKILL=../.agents/skills/gta-sa-film

mkdir -p media/cast media/tex out/up out/graded stills tex scene evidence

$PY kit/textures.py | tee evidence/textures.txt
cp tex/*.png media/tex/                        # raea resolves staticFile() beside edit.tsx
cp tex/manifest.json media/tex/

$PY kit/street.py | tee scene/lint.txt
$PY kit/cast_export.py | tee evidence/cast-atlas.txt

for f in *.forma; do
  n="${f%.forma}"
  $FORMA eval --scene --out "media/${n}_raw.glb" "$f" > "out/forma-${n}.txt"
done
$PY kit/uvbake.py media/*_raw.glb | tee evidence/uvbake.txt
for f in media/*_raw.glb; do mv "$f" "${f%_raw.glb}.glb"; done

rm -rf out/eng && mkdir -p out/eng
$RAEA render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 900 --quality master \
  > out/raea-render.txt 2>&1 || true
ENG=$(ls out/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "900" ] || { echo "render produced $ENG frames, expected 900"; exit 1; }

# ffmpeg's image2 muxer numbers its OUTPUT from f0001 whatever -start_number says, and raea
# writes frame-00000.png.  The whole chain is therefore written in f0001..f0900.
rm -rf out/eng2 && mkdir -p out/eng2
for i in $(seq 0 899); do
  ln -sf "../eng/frame-$(printf %05d "$i").png" "out/eng2/f$(printf %04d "$((i + 1))").png"
done
rm -f out/up/f*.png
rm -rf out/graded && mkdir -p out/graded
ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/eng2/f%04d.png \
  -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png
$PY src/grade_dir.py out/up out/graded

UP=$(ls out/up/f*.png 2>/dev/null | wc -l)
GR=$(ls out/graded/f*.png 2>/dev/null | wc -l)
[ "$UP" = "900" ] && [ "$GR" = "900" ] || { echo "frame count wrong: up=$UP graded=$GR"; exit 1; }

# deliver only once the encode decodes clean and holds all 900 frames; this encoder drops
# frames on some runs, so retry rather than ship a short file
rm -f out/master.mp4 out/master.tmp.mp4
for attempt in 1 2 3 4 5; do
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/graded/f%04d.png \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
    -movflags +faststart -an out/master.tmp.mp4 2>/dev/null
  [ -s out/master.tmp.mp4 ] || { echo "attempt $attempt: encoder wrote nothing"; continue; }
  DECODE_ERR=$(ffmpeg -v error -i out/master.tmp.mp4 -f null - 2>&1)
  NF=$(ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 out/master.tmp.mp4 2>/dev/null)
  if [ -z "$DECODE_ERR" ] && [ "$NF" = "900" ]; then
    echo "encode: complete on attempt $attempt ($NF frames, decodes clean)"; break
  fi
  echo "attempt $attempt: $NF frames, ${#DECODE_ERR} bytes of decode error - retrying"
  rm -f out/master.tmp.mp4
done
[ -s out/master.tmp.mp4 ] || { echo "no complete encode after 5 attempts"; exit 1; }
mv out/master.tmp.mp4 out/master.mp4
ffmpeg -y -loglevel error -i out/graded/f0481.png -frames:v 1 out/poster.png

$PY "$SKILL/scripts/gates.py" out/master.mp4 --json evidence/gates.json | tee evidence/measure.txt
"""


def check(dst):
    need = ["kit/textures.py", "kit/street.py", "kit/cast.py", "kit/uvbake.py",
            "src/scene.ts", "src/textures.tsx", "edit.tsx", "build.sh"]
    missing = [n for n in need if not os.path.exists(os.path.join(dst, n))]
    for n in need:
        print("%-22s %s" % (n, "ok" if n not in missing else "MISSING"))
    return 0 if not missing else 1


def main():
    ap = sys.argv[1:]
    if not ap:
        print(__doc__)
        return 2
    if ap[0] == "--check":
        return check(ap[1])
    dst = os.path.abspath(ap[0])
    if os.path.exists(os.path.join(dst, "kit")):
        print("%s already exists - refusing to overwrite a film" % dst)
        return 1

    os.makedirs(dst, exist_ok=True)
    shutil.copytree(os.path.join(SKILL, "kit"), os.path.join(dst, "kit"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    os.makedirs(os.path.join(dst, "src"), exist_ok=True)
    for n in ("scene.ts", "textures.tsx"):
        shutil.copy2(os.path.join(SKILL, "assets", n), os.path.join(dst, "src", n))
    for n in ("edit.tsx",):
        shutil.copy2(os.path.join(SKILL, "assets", n), os.path.join(dst, n))
    for n in ("grade.py", "grade_dir.py"):
        shutil.copy2(os.path.join(SKILL, "assets", n), os.path.join(dst, "src", n))

    b = os.path.join(dst, "build.sh")
    with open(b, "w") as f:
        f.write(BUILD)
    os.chmod(b, 0o755)
    for d in ("media/cast", "media/tex", "out/up", "out/graded", "stills", "tex", "scene",
              "evidence"):
        os.makedirs(os.path.join(dst, d), exist_ok=True)

    print("scaffolded %s" % dst)
    print()
    print("Next, and this is the film, not the scaffold:")
    print("  1. write kit/street.py's build() for THIS street")
    print("  2. write src/scene.ts's SHOTS for THIS blocking")
    print("  3. write edit.tsx's Sequences for THIS story")
    print()
    print("Then:  python3 kit/textures.py && bash build.sh")
    print("       python3 ../.agents/skills/gta-sa-film/scripts/gates.py out/master.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
