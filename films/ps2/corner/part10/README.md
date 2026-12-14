# Restoring The Corner • Part 10, Taken?

The locked edition is a 46,734,948-byte MP4. Its SHA-256 is `95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac`. The signed-off picture uses one continuous encode. The separate archive contains the editable production and the full input inventory. It deliberately omits the master and the approved candidate. Keep the delivery directory unchanged. Work in a fresh project-local directory under `out/part10/`. Never extract over an existing production.

## Check the delivery

In the delivery folder run `sha256sum --check --quiet SHA256SUMS` and `sha256sum -c Part-10-production.zip.sha256`. The exact master and the production ZIP are siblings. The ZIP’s `input-manifest.json` lists every other member with its SHA-256. The delivery’s `verification/reproduction.json` includes the archive hash, checked manifest hash, paired results and machine-local test directory. `verification/restore.log` is the run log.

## Host contract

Use Linux x86-64, CPython 3.14.10, Bash, GNU core utilities, EGL and desktop OpenGL with an Intel Iris Xe ADL GT2 and Mesa 26.2.8 for an exact match. Use FFmpeg and FFprobe 6.1.6 with libx264 and native AAC, DejaVu under `/usr/share/fonts/TTF`, and Blender 5.3.1 at `/workspace/tools/blender/current/blender` for mesh validation. A different driver, floating point library, codec build or encoder thread count may change bytes. The interpreter is on PATH, with `/workspace/venv/bin` preferred. System executables and the graphics driver are host prerequisites.

The archive supplies the runtime modules named in `part10/requirements.txt`. `part10/run` starts Python with bytecode, user packages and site initialization disabled for the build. Its explicit paths are `part10/frozen/engine`, `part10`, `part5/lib` and `part10/runtime`. The rig loader adds `kit` for GLB parsing. The original source rigs, measurement control, garden sound, all voice takes and the checker are included. Building never invokes raea, downloads packages, reads a previous episode or imports a live engine. Optional transcription and likeness studies were conducted separately on the production host. They need a cached speech model or the original private videos. Their results are included. Neither tool participates in restoration.

## Automated comparison in the original project

The checked command is `python3 -B part10/rebuild.py out/part10/Part-10-production.zip` from the project root. It runs before final delivery. It checks paths, archive identity, member types, hashes and the exact list, then creates a new isolated tree, removes derived targets, rebuilds and checks the candidate. A different movie stops before isolated promotion. After promotion it runs full verification, both bundled preflights and a further forced check, comparing the master, editorial data, PCM, stems, GLBs, board, selected pictures and render inputs. The command refuses to overwrite a completed delivery.

## Standalone rebuild from the delivery

Start from an empty local working directory outside the delivery and outside the production source. Set `ZIP` to the verified absolute archive path. The following Bash commands validate the inventory before running any packaged code. All subsequent commands run inside the fresh project. The immutable snapshot is marked read-only after extraction.

```bash
set -eu
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 -B - "$ZIP" <<'PY'
from pathlib import Path, PurePosixPath
import hashlib, json, stat, sys, zipfile
assert not any(Path().iterdir())
with zipfile.ZipFile(sys.argv[1]) as z:
    names = z.namelist()
    assert len(set(names)) == len(names)
    entries = json.loads(z.read('input-manifest.json'))
    assert set(names) == set(entries) | {'input-manifest.json'}
    for info in z.infolist():
        s = info.filename
        p = PurePosixPath(s)
        assert s == str(p) and p.parts and '..' not in p.parts
        assert not p.is_absolute() and '\\' not in s and ':' not in s
        assert stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
    z.extractall()
assert set(entries) == {str(p) for p in Path().rglob('*') if p.is_file()} - {'input-manifest.json'}
for k, h in entries.items():
    with open(k,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == h, k
from importlib import import_module
sys.path.insert(0,'part10')
release = import_module('release')
release.seal(Path('part10/frozen'))
for p in release.artifacts() + [release.S]:
    p.unlink(missing_ok=True)
PY
bash build_part10.sh
sha256sum -c out/part10/candidate.sha256
echo '95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac  out/part10/candidate.mp4' | sha256sum -c -
bash build_part10.sh promote
bash build_part10.sh verify
python3 -B out/part10/checker/tools/video_check.py part10 --root "$PWD" --force
```

The commands reproduce the already approved edition. The release guard only accepts that exact SHA-256. Check `out/part10/verification/checks.json` and `out/part10/verification/master.json`. The recorded live and frozen RGB hashes are under `verification/release`. Rebuild the illustrated board with `sh part10/run part10/plates.py`. The separate PDF booklet uses `sh part10/run out/part10/verification/release/picture-notes.py`. Those PDFs may have new creation dates.

For editing a future episode start from the root development engine in a working project. The sealed directory is historical evidence. Preserve the frozen snapshot, archive, master and delivery. The inspection GLBs in `media/cast_part10` and `media/part10` capture individual poses. Use `media/cast_sh2` and `part10/characters/skip.py` for editable characters.
