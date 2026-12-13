# The Corner 07 • Dress Code

The final edit has 1,798 frames, 42 shots and 29 reads. It runs 59.933 seconds. Follow this file, SCRIPT.md and shots.json for the current cut. The series guide describes an earlier edit.

At eight Marv shouts Destiny awake, ends the call at frame 119 and leaves the phone face down on the table. The cat arrives at frame 146 and settles on his chest by frame 170. The clock pushes in from 180 through 243. At 244 we return to the two sleepers at noon. The phone stays down until frame 263. He calls Gus for lunch. The coupe arrives at 413. Destiny rings in the car at 453. Gus says four o'clock. The shop starts at 1212. The jacket and ring stay in the locked trunk. Marv answers Gus at 1557, his tie is revealed at 1633 and both men appear at 1666. The last frame is 1797.

The project root contains `build_part7.sh`. Run all commands there. Restore the production ZIP into an empty directory. Keep your verified release and its archive separate from the working copy. A checkout alone lacks the cache, models and textures.

## Rebuild

```sh
d=$(mktemp -d)
unzip -q out/part7/Part-7-production.zip -d "$d"
cd "$d"
python3 - <<'PY'
import json, hashlib, pathlib
for p,h in json.load(open("input-manifest.json")).items():
    assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h,p
PY
bash build_part7.sh
bash build_part7.sh verify
sh part7/run part7/smoke.py
sh part7/run part7/plates.py --captions
sh part7/run part7/plates.py
```

The default mode validates the inputs and take lock, conforms the board, mixes, checks the stems, exports six GLBs, uses Blender if available, renders and checks a candidate, and promotes the verified movie to `out/part7.mp4`. A failed rebuild can update derived files. Use verify on the finished tree. It rejects drift from the recorded source and output hashes. The smoke test writes a separate miniature episode under a temporary path and exercises positive and negative controls. The plates tool uses the included reference stills, controls, first workprint and the newly built MP4. Its frame numbers are specific to this cut. Update selections after recutting.

## Fast preflight

Run these commands after prep. The checker is independent of the delivery verification. Its Hypothesis and EGL dependencies are pinned in the [checker guide](../out/part7/checker/tools/video_check.md) and tools/video_check.requirements.txt. The pass cache is outside the project. The optional part7/preflight.py exercises both suits, tie map coverage, orientation, Marv's budget and important action frames.

```sh
python3 /workspace/tools/video_check.py part7 --root "$PWD" --force
python3 /workspace/tools/video_check.py part7 --root "$PWD" --deep --force
(cd /workspace && python3 -m unittest -v tools.test_video_check)
PATH=/workspace/venv/bin:$PATH sh part7/run part7/test_preflight.py -v
PATH=/workspace/venv/bin:$PATH sh part7/run out/part7/comparisons/check_wedding.py
```

A copy of the checker and its guide is in the archive. From a fresh extraction with the pinned packages installed, run `PATH=/workspace/venv/bin:$PATH python3 out/part7/checker/tools/video_check.py part7 --root "$PWD" --force`. Use `--replay` only to investigate saved failures. A normal check after replay tests the full profile.

## Editing and tests

```sh
bash build_part7.sh voices
bash build_part7.sh approve
bash build_part7.sh prep
bash build_part7.sh turn
bash build_part7.sh fit
W=360 C=4 L=selects bash build_part7.sh preview 0 30 90 150
W=288 C=4 L=quick sh part7/run part7/play.py 0 31 119 141 204 241 253 262 281 467 779 1125 1559 1657 1797
bash build_part7.sh clip 0 150
bash build_part7.sh workprint
bash build_part7.sh
bash build_part7.sh verify
```

Each dialogue row in SCRIPT.md has ID, actor, words and direction. Preserve IDs when moving beats. `board.py` has gaps before each read in script order, anchor offsets, planned blocking and camera setups. The historical diagrams and shot metadata are in `storyboard/initial.*`. Running board.py directly replaces those diagrams. The conformed files are `storyboard/STORYBOARD.*`. Time is 30 fps, 48 kHz and 1,600 samples per frame with exclusive ends. Performance lengths come from trimmed audio, captions end on the last sample boundary. `play.py` authors the pose curves and action offsets. `cameras.json` stores the final moving lenses. `animation.json` includes pose, face, steering, hanger, bedside handset and cat motion. The ginger cat is built by tabby.py. The handset follows its own trajectory in play.py while the grip opens and closes. Articulation comes from the mixer. The shot's visible list describes subjects, including insert details. Destiny is entirely on the speaker.

The sound mixer reads the supplied stereo source audio/music/neon_drive_bed.wav for the car radio and reduces it during dialogue. The shout and the new single-word response use delivery punctuation under their respective cache keys. The fresh-4 take of “Yeah.” is logged with the alternatives in out/part7/yeah-reads.json. Word timing and the SRT follow the edited waveforms. The rests removed in core/sound.py refer to specific source filenames and leave the original recordings unchanged.

Use voices for auditions and approve only to lock a chosen edit. Restore needs neither operation. The local raea 0.1.14 engine and models are needed for new text or take labels. The cache in `audio/vo/cache` is keyed by engine version, voice, words and take label. A different label can produce an identical delivery. Preserve the original WAVs and approved.json. Optional local transcription uses `/workspace/tools/watch-skill/bin/python part7/transcribe.py out/part7.mp4` with a cached faster-whisper base.en model. It is independent of rendering.

Use widths divisible by 18. The clip command excludes the end frame. The workprint command renders `out/part7/review.mp4`. The first audiovisual workprint for this correction remains `workprint.mp4`. Its episode source and mixer are in `out/part7/wp_source` with unchanged binary inputs shared from the archive. For historical rendering only, in another copy replace part7, build_part7.sh and audio/mix_part7.py with that snapshot and use `bash build_part7.sh workprint`. Use the final wrapper for delivery.

Production code imports `part7/core` before the episode and graphics bindings. Only the controlled Part 6 turn tests put the frozen `shared` first. Both characters use the rigged source GLBs. Their legs, hands, clothes, gestures and grips are constructed explicitly. The body clip supplies a starting pose. Do not import Part 5 scene modules. The car and district ports live in `part7/coupe.py` and `part7/district.py`. The controls run on the locked edit after prep.

## For Part 8

Start with the formal branch of `person` in play.py and the full `tailor.py` module. `bolts` registers the silk textures, `suit` builds shirt, lapels, neck, knot and continuous UV blade, `sleeve` supplies the cuffs and `legs` makes the trousers and shoes. Update foot anchors when changing staging. Use the last frame for the pose reference. Do not draw the casual torso or shirt print beneath these suits. `media/cast_part7/*.glb` are posed inspection exports. Keep `media/cast_sh2` as the editable cast with `part7/core/{players,paint,locks,stage}.py`. Marv's hair uses 61 angular samples, 10 surface rows and the return edge. The close-set temple samples, interpolated root positions, eight swept meshes and painted map are coupled. The wedding exports have 7,832 triangles for Marv and 7,490 for Gus. Read the count from media/cast_part7/triangles.json and check Blender's independent count in out/part7/blender_import.json after each rebuild.

## Package and compare

```sh
bash build_part7.sh pack out/part7/Part-7-new.zip
python3 part7/rebuild.py out/part7/Part-7-production.zip
```

The first command packs a new version. The second tests the release archive. To test a newly packed version, give its path to the same command. Pack creates a new archive. Use a different filename for a new version. The rebuild command runs from an already built project, validates every archived input, strips derived files in a new temporary extraction, runs the stock wrapper and verify in a reset environment and compares seven SHA-256 digests. It keeps restore.log and the scratch directory. See `out/part7/verification/reproduction.json` and the separate delivery copy. The archive does not contain its own subsequent test result.

Linux x86-64, Python 3.14.10, FFmpeg/FFprobe 6.1.6 with libx264, AAC and ebur128, system DejaVu fonts in /usr/share/fonts/TTF and Intel Iris Xe Mesa EGL were used here. Exact packages are listed in requirements.txt. The archive includes CPython graphics bindings in part5/lib. The wrapper has a uv fallback if Python dependencies are missing. Optional Blender 5.3.1 is at /workspace/tools/blender/current/blender. Same-host bitwise results may differ on other GPUs, drivers or encoders. See media/part7/README.md for materials and credits.
