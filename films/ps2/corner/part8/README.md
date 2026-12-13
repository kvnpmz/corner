# The Fourth Burger

THE CORNER 08 • Saturday at Sunbird • 1,729 frames • 57.633 s • 37 shots • 27 dialogue cues

**“Wait, mister!”** opens this edition. The line runs for 610 ms. Gus answers at frame 20. Both films use the same 50/50 red sclera and iris; from Part 9 the iris is each character's own colour. Each package restores an independent Part 8 project with its own opening, take lock, lip and head animation, captions, audio and review files.

On the production host the main edition is `out/part8.mp4` and the second is `out/part8-knitter.mp4`. The corresponding directories are `out/part8` and `out/part8-knitter`. Inside either portable archive all commands use the ordinary Part 8 paths.

Start with SCRIPT.md. The blocking plan for this edition lives in storyboard/initial.*. The conform uses storyboard/STORYBOARD.* at 30 fps, with exclusive ends. Positions in the text are the base setups, followed by the per-shot overrides and moves in play.lens. Use cameras.json for the actual position, target and vertical field of view on each frame. See storyboard/Illustrated.pdf for photographic coverage. The complete edit runs from frame 0 to 1728.

## Restore

Use a new directory. Existing takes must remain unchanged. This is an offline production snapshot. It includes the recordings, complete model sources and clips, procedural art, the current review render, original music, pinned local graphics bindings, checker and requirements. No voice generation or network access is needed on the production host. Stock builds require Linux, EGL and desktop OpenGL, Python 3.14, the packages in part8/requirements.txt, DejaVu fonts under /usr/share/fonts/TTF, FFmpeg with libx264, AAC, ebur128 and FFprobe. The original host uses Mesa on Iris Xe, CPython 3.14.10 and FFmpeg 6.1.6. For a different machine install those packages into the active environment first. The preferred host venv is /workspace/venv. The wrapper's uv fallback works from a populated local cache. The cached speech recognizer, raea engine, Blender, fonts and system runtime are external tools. The optional Blender step runs at /workspace/tools/blender/current/blender.

```sh
d=$(mktemp -d)
unzip -q out/part8/Part-8-production.zip -d "$d"
cd "$d"
python3 - <<'PY'
import hashlib,json,pathlib
P=pathlib.Path
m=json.loads(P("input-manifest.json").read_text())
assert set(m)=={str(p) for p in P(".").rglob("*") if p.is_file()}-{"input-manifest.json"}
for k,v in m.items():
    with open(k,'rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==v,k
PY
bash build_part8.sh
bash build_part8.sh promote
bash build_part8.sh verify
sh part8/run part8/smoke.py
sh part8/run part8/plates.py --captions
sh part8/run part8/plates.py
```

From an already built project, the following checks an archive in a separate, newly created scratch directory. It verifies the file list and hashes, removes the derived targets, runs the default build, promotes the re-rendered candidate and verifies, repeats the bundled preflight and compares the rebuilt files with the local release. Keep the archive and verification/reproduction.json together. The ZIP excludes its own future hash and test result. Other GPU, driver, codec or dependency versions may change exact bytes.

```sh
python3 part8/rebuild.py out/part8/Part-8-production.zip
bash build_part8.sh pack out/part8/Part-8-new.zip
```

## Working locally

Run from the project root. Wrapper modes regenerate working files. Keep the delivery copy and historical sources separate. The default build prepares the soundtrack and edit, runs fresh ordinary and deep checks, validates stems, exports meshes, renders and checks the full-resolution candidate `out/part8/candidate.mp4` at 720 × 1280 with 4× MSAA, writes `out/part8/candidate.sha256` and stops before promotion. Only `bash build_part8.sh promote` moves that hash-checked candidate to `out/part8.mp4`, writes the plates and records input/output hashes; run it only after the user approves that exact SHA-256. The verifier checks the promoted movie independently. The workprint command generates review.mp4 from the current episode.

```sh
bash build_part8.sh prep
python3 /workspace/tools/video_check.py part8 --root "$PWD" --force
python3 /workspace/tools/video_check.py part8 --root "$PWD" --deep --force
sh part8/run part8/test_preflight.py -v
sh part8/run part8/exhaustive.py
(cd /workspace && python3 -m unittest -v tools.test_video_check)
bash build_part8.sh turn
bash build_part8.sh fit
W=360 C=4 L=selects bash build_part8.sh preview 5 12 431 734 1128 1219 1319 1691
W=288 C=4 L=quick sh part8/run part8/play.py 5 432 1220 1728
bash build_part8.sh clip 0 150
bash build_part8.sh workprint
bash build_part8.sh
sh part8/run part8/inspect_edit.py out/part8/candidate.mp4
# Release gate: show candidate.mp4 and candidate.sha256 to the user and stop.
# Run the rest only after that exact hash is approved in a chat message.
bash build_part8.sh promote
bash build_part8.sh verify
sh part8/run part8/inspect_edit.py out/part8.mp4
/workspace/tools/watch-skill/bin/python part8/transcribe.py out/part8.mp4
```

A fresh extraction has out/part8/checker/tools/video_check.py for both preflights. Use the supplied root argument. Require PASS before expensive rendering. See its adjacent guide. The shared tests, status.py preservation audit and optional ASR command use the original workspace. The preview width must be divisible by 18. Clip ends are exclusive. inspect_edit.py and plates.py have selections for this edit, so retarget those when recutting.

## Editing

- board.py and cut.py read the dialogue by permanent ID. voices and approve are for changing a performance. They require the local raea 0.1.14 engine for new material. Use `bash build_part8.sh voices`, compare the recordings, edit choices and then run `bash build_part8.sh approve` to relock. The keys include the engine version, delivery text, voice and take. Labels can alias the same audio. See approved.json for the lock, out/part8/audition.json for the full mapping, analysis.txt for measured rest intervals, trimmed.txt for the replacement audition and core/sound.py for the silence edits. The original inputs never change. Regenerating the audition changes the review montage.
- Marv is jean, Gus is javert. The 48 kHz stereo mix uses 1,600 samples per frame. performance.json has the exact sample boundaries. audio/mix_part8.py derives four articulation channels per person and ducks neon_drive_bed.wav under voice. The four float stems add to premix.wav before limiting. mix.wav is 24-bit stereo. Captions use the trimmed endpoints.
- Production uses part8/core. The control copy in part8/control is for matched Part 7 turns. Keep unrelated Part 5 modules off the import path. part5/lib supplies graphics bindings. The originals in media/cast_sh2 feed the SitCar poses. Edit the wardrobe geometry in tailor.py, the grips and receipt in business.py, wheel and cabin in coupe.py, restaurant, packaging and street in diner.py and district.py. The vehicle faces +Z with Gus at +X. The scene moves inversely around the car. The initial lane bends, then the car stops at 4.85 m and again at 9.65 m. The menu and window stay on the driver's side. The final collection has a 33-frame hold on the receipt gesture in service(), with continuing facial motion. For timings up to that point convert service offsets to actual frames by subtracting the extra 33 before adding the back cue.
- Store shot and coverage decisions in board.py. The cameras, character curves, vehicle, food and inventory use play.py and the same event clock. Mesh snapshots in media/cast_part8 are for inspection. The corresponding hand props and a combined pose are under media/part8. The episode has no general collision solver. Inspect transfer frames from the reverse angle too. The service worker is a partial arm. The bag uses three wrapped proxies inside, and the single in the menu is the detailed seeded model.


## Eyes, packaging and local delivery

Both eyes of each cast rig use the same texture for that character. The function midpoint_texture in part8/core/paint.py averages the pinned Part 7 sclera and the upper colour reference per 8-bit RGB channel before lighting and rounds to the nearest byte; that red sclera is shared by the whole cast. This approved Part 8 edition keeps the same iris on every character; keep its master and comparisons unchanged. From Part 9 onward the iris is painted separately in each character's normal colour, without the saturated blend: Marv hazel, Gus light blue, Destiny green. The tests reject a pale sclera or a red iris and require the correct pupil, catchlight and maps in every export. See comparisons/eyes.jpg for the approved Part 8 comparison; use it to match the sclera. The Part 7 control belongs to the diagnostic turn only.

Keep all delivery files under this project's out/ directory. The wrapper checks the resolved output paths with part8/storage.py. It rejects archive destinations outside out/, including outward symlinks. Never mirror the delivery to /mnt. Use the actual local paths. Only the mister and knitter cuts are maintained.

To assemble a fresh delivery on a restored host with all optional review tools, use an unused production ZIP name in an empty release folder and run these commands only after the user has approved the candidate hash and the promoted master has passed verification. Run from the extracted root, where the movie and the outputs use the standard names. The archive includes the edited review documents. Some review diagnostics reference the original production host.

This block is release work: do not run it from an unapproved candidate. Pack includes the current guides, so finish the Continuity facts and the next-episode number first.

```sh
sh part8/run part8/inspect_edit.py out/part8.mp4
sh part8/run part8/plates.py
sh part8/run part8/eye_review.py
sh part8/run part8/picture_notes.py
bash build_part8.sh pack out/part8/Part-8-production.zip
python3 part8/rebuild.py out/part8/Part-8-production.zip
bash build_part8.sh deliver
(cd out/part8/delivery && sha256sum --check --quiet SHA256SUMS)
```

A new pack and restore generate fresh hashes for the new archive. Never overwrite an existing ZIP or delivery. For a routine check of the supplied package, keep its file unchanged and use the restore steps above.
