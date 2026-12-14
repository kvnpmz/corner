# The Corner • Part 9
## Like You Always Do

Marv and Gus arrive at Villa Rosa with four burgers. Destiny takes hers, tells Gus where to look, and the plan he had for this moment goes quiet.

The approved film runs 57.033333 seconds, or 1,711 frames at 30 fps. Its SHA-256 is `172398039a25baa5296a5e92fd0718f263747edf73628d134f34b92c8c74b03d`. In the delivery folder open `INDEX.md` to watch or inspect the production. The film and the UTF-8 captions share the same clock. The movie plays without burned-in text.

## Restore an editable project

Use the production ZIP in the local delivery. The ZIP holds the editable inputs, review film and evidence. The release movie is supplied separately. Restore into a new empty folder inside the project's `out/` directory. On the original host these commands start at the project root. Each invocation creates a new restore directory.

```sh
export PATH=/workspace/venv/bin:$PATH
archive="$PWD/out/part9/Part-9-production.zip"
target=$(mktemp -d "$PWD/out/part9/manual-restore-XXXXXXXX")
unzip -q "$archive" -d "$target"
cd "$target"
python3 -B - <<'PY'
from pathlib import Path
import hashlib, json
files = json.loads(Path("input-manifest.json").read_text())
actual = {p.as_posix() for p in Path(".").rglob("*") if p.is_file()}
assert actual == set(files) | {"input-manifest.json"}
for name, expected in files.items():
    with open(name, "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, name
print(len(files), "inputs verified")
PY
bash build_part9.sh
sha256sum -c out/part9/candidate.sha256
sha256sum out/part9/candidate.mp4
```

The default command stops after the full-resolution candidate check. Compare its hash with the approved hash above. Restoration needs no voice generation, network or earlier episode tree. To repeat the automated comparison from a verified release tree with its master in place, use `python3 part9/rebuild.py out/part9/Part-9-production.zip`. The script checks the full file list, removes derived targets from the isolated copy, builds, compares the candidate before promotion, verifies that copy and repeats the bundled preflight. The delivery includes the resulting `verification/reproduction.json` and `verification/restore.log`. The archive itself predates those results.

### Host requirements

Use x86-64 Linux, CPython 3.14, Bash, FFmpeg and FFprobe with libx264, AAC and ebur128, desktop OpenGL through EGL, and DejaVu fonts under `/usr/share/fonts/TTF`. Production used CPython 3.14.10, FFmpeg 6.1.6 and Mesa on Intel Iris Xe ADL GT2. The wrapper prefers `/workspace/venv/bin` when installed. The archive supplies the pinned numerical, image and testing packages in `part9/runtime`, graphics bindings in `part5/lib`, and the tests and checker under `out/part9/checker/tools`. See `part9/requirements.txt` for versions. The optional uv fallback needs a populated local cache. The Linux graphics and codec stacks, fonts and CPU threading can affect byte identity.

Blender 5.3.1 at `/workspace/tools/blender/current/blender` validates the independent model imports. It is required to reproduce the Blender report. raea 0.1.14 is only needed to create new performances. The offline speech recognizer is a separate diagnostic tool. Neither is needed to render the locked film.

## Editing map

- `part9/SCRIPT.md`, `board.py` and `cut.py` connect stable cue IDs to the recordings, shot ranges and cast. The initial board is in `part9/storyboard/initial.md`. Production ends are exclusive. The printed boards give inclusive ranges. Frame zero is the first image. Each frame spans 1,600 stereo samples per channel.
- `part9/acting.py`, `company.py`, `tailor.py` and `business.py` supply bodies, faces, clothes, feet, hands and food contacts. Start from the rigs and clips under `media/cast_sh2`. The exported GLBs are inspection poses. Inspect `combo.glb` at the shared grip and `sightline.glb` at the final look.
- `part9/core/paint.py` makes the common red sclera and the individual irises. The colour control, accepted material settings and Marv crop travel with this episode. The small outward gaze offsets live in the head code. Preserve the common eye maps and do any targeting in the animation.
- `villa.py`, `coupe.py`, `food.py` and `play.py` own the staging and rendering. The final heart is a faceted object placed in metres. `animation.json` contains its complete transform track. `sightlines.py` compares the logged motion with live geometry and the decoded film identity.
- `audio/mix_part9.py` loads the approved score and garden prints in `part9/reference`. It uses the locked voice takes and the direct effects in `part9/foley.py`. All four float32 stems sum exactly into the premix. Mastering uses the existing 2 dB gain and limiter. The output is stereo 24-bit PCM at 48 kHz. Run `sh part9/run audio/mix_part9.py --foley-only` only in an editable copy to rebuild the effects and mixes against the other three unchanged stems. The full build recreates the same files.
- `part9/assemble.py` reconstructs the production splice. x264 used the earlier push-in to make decisions before frame 1649. The 62 frames of extra camera and actor parameters in `reference/encoder_lookahead.json` restore that context. The program discards those extra pictures, joins a newly rendered 62-frame ending on a keyframe and repeats the separate sound remux. Only the final edit enters the camera and animation logs. A single continuous encode can have a different hash.
- `out/part9/early` keeps the original workprint, source snapshot, mix and checks. The current `review.mp4` has the approved AAC packets and the full 33-shot edit. The earlier diagnostic history in `verification/iterations` identifies its own input hashes.

## Useful commands in an editable copy

```sh
bash build_part9.sh prep
python3 out/part9/checker/tools/video_check.py part9 --root "$PWD" --force
python3 out/part9/checker/tools/video_check.py part9 --root "$PWD" --deep --force
sh part9/run part9/test_preflight.py -v
sh part9/run part9/smoke.py
sh part9/run part9/exhaustive.py
sh part9/run part9/gates.py
W=288 C=4 L=quick sh part9/run part9/play.py 62 323 840 1043 1345 1695 1704 1710
bash build_part9.sh clip 1023 1077
bash build_part9.sh workprint
bash build_part9.sh
sh part9/run part9/inspect_edit.py out/part9/candidate.mp4
sh part9/run part9/eye_review.py
sh part9/run part9/sightlines.py
sh part9/run part9/performance_review.py out/part9/candidate.mp4
```

Widths must be divisible by 18. Clip ends are exclusive. The sound lock in `approved.json` covers the selected performances. The `approve` command is for takes only. Every new candidate requires its own explicit release approval in chat naming its SHA-256. Check that hash and the sidecar before promotion. Preserve the approved movie and archives. The release order is promotion, verification, both guide updates, fresh archive, isolated rebuild and local delivery.
