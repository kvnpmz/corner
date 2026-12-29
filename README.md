# GIA

GIA is the Goon Intelligence Agency. Marv and Gus make one-minute comedies. This is the new, local studio for them. The original studio and all its films stay in place.

Start with [House Rules](masters/56-House-Rules.mp4). Corner plays on the left and GIA on the right. Both soundtracks are there. Your player starts on GIA’s. The other pairs are [Scheduling Conflicts](masters/31-Scheduling-Conflicts.mp4), [Wrong Bank](masters/47-Wrong-Bank.mp4) and [In Your Area](masters/53-In-Your-Area.mp4). None is a new release.

The four films and their checks work here. GIA can also learn from the saved results and plan a batch. The desktop reader works on the saved reports. Only you can try the signed-in collection. The audit, film search and rehearsal commands are also ready. The studio can dress and draw a new guest from a film’s own files. The guides and fresh film are next. [Progress](PROGRESS.md) says what has been tested.

## Try it

From this folder, run

```sh
./gia bootstrap
./gia doctor
./gia help
./gia test
```

The first command builds the application, native library, tests and Linux desktop package. It needs .NET 10, Zig 0.17.0, NuGet and the Linux graphics and movie tools on this computer. The doctor draws a small lit triangle and puts a one-second movie in `.build/doctor/triangle.mp4`. The tests run the 171 original scenarios about the software. Another 46 describe decisions or observations and stay as reading.

Keep [PLAN.md](PLAN.md) and [TASK.md](TASK.md) with this copy. The command lives here. Nothing needs installation in the original studio.

## Your video numbers

Run `./gia numbers history` or `./gia numbers report` for the saved readings. On your usual desktop, in this same folder, run `./gia numbers` for the first collection. **Leave the desktop free. It replaces the clipboard.** The reader comes with its own runtime and uses your signed-in Firefox. See [what to expect](guides/Desktop.md).

Use `./gia publish-numbers` to make just the desktop build and its private archive in `.exports/gia-numbers-linux-x64.tar.gz`. The shared folder here is ready to use. Four small files stay in JavaScript because Firefox runs them on the dashboard pages. They are `scripts/calendar.js`, `instagram.js`, `panels.js` and `tiktok.js`.

## Read the results so far

```sh
./gia batch status
./gia batch learn
./gia batch ask "goon_first <= 5"
./gia batch film 37
```

These use the readings already on this computer. Open `realkevbase_analytics/learning/DAILY_BRIEF.md` for the short version and `LEARNINGS.md` for the evidence. That whole folder stays private. A comparison can suggest a change to you. It cannot change a writing rule without your say.

Use `./gia help batch` for the rest. A batch needs the numbers you choose. Starting one opens writing and production chats. They stop at review. Approval is still yours.

## Look back at a batch

```sh
./gia metrics --audit 42-46
./gia index status
./gia index find fern
./gia index film 56
./gia index frames 56 0,276,1543
```

The audit compares five films with the five before them. It uses the private records saved for those two batches. Other dates need their own records. The four remakes have their own folders. An unfinished film never replaces the released one in search.

The film files and their history are the permanent record. `./gia index refill` recreates search and the private tables of video numbers together, without opening a browser. If the index is missing you can still see a movie’s frames.

## Rehearse a scene

```sh
./gia direct actions
./gia direct 56 check
./gia direct 56 shot shoe
./gia direct 56 actor G --json
```

The translated film lives in `films/56`. On this computer it already has its chosen recordings and timing. If you check out the sources without the generated files, `./gia convert 56 --records` restores just those choices and times. The original recordings stay in the old library. The full converter is a starting point for a different translation. It refuses to replace an edited file.

Edit `scene.lua` for the shots and gestures, and `voices.lua` for the reading choices. The film can load more Lua from its own folder, like `blocking.lua` here. Run `check` to try an edit in memory. Run `compile` to keep the edit, sampled cameras, speech and gestures in `out`. A changed source or damaged track invalidates that saved performance. The notes distinguish the original film from the new review.

## Hear the film

After writing the script and setting up a new film’s voice choices, use its number in place of `N`. The four remakes already have the chosen readings.

```sh
./gia build N voices
./gia direct N takes --timing
./gia build N approve
./gia build N prep
```

The first command asks Pocket TTS or Phonon for the alternatives that have no recording yet. It saves new takes in GIA’s library. Pick your readings in `voices.lua`. Approval here locks those recordings. The owner still decides whether to release the film.

Prep makes the performance, subtitles and sound layers. `sound.lua` says when to place each sound and how to mix it. Use `house.audio` for the shared effects. `checks.lua` can call for silence, a sound on a particular frame or conditions on the individual layers.

The local listener hears both the words and their times. The doctor reports which chip it uses. On a machine without working Vulkan you can explicitly change the setting in `gia.toml` to `cpu`. If a word sounds wrong, the check listens again with a little silence on each side. [The listening comparison](guides/Listening.md) names every change in the old films.

## Inspect a figure

```sh
./gia geometry --cast M
./gia geometry --cast D --path legacy
./gia direct 56 geometry 665 --json
```

The first two dress one actor in the current or earlier wardrobe. The last command uses the actual film, with its props, body movement, shadows, surfaces and any view through a window. Geometry here is measured before lighting and subtitles. The shared drawings read copies of the cast, car and props in `library`. The lettering includes Aileron for the shop signs and Inter for captions. Both licences sit in `library/fonts`.

## See a shot

```sh
./gia direct 56 rehearse 0,39,ride
./gia direct 56 rehearse terms --captions
./gia direct 56 rehearse ride --motion
./gia direct 56 where 39 --on G
./gia direct 56 eyes terms,safe
./gia direct 56 levels
./gia direct 56 preview ride
./gia build 56 workprint
./gia build 56 look
```

Rehearsal reads the current files, even during a build. A preview includes sound, a sheet of labelled frames and a motion check. These are in `films/56/out/work/detail`. The early cut is `out/work/early/night/workprint.mp4`. The full-size test movie is `out/work/look/night.mp4`. A test movie needs no outside viewer.

For a figure from the early films, `./gia geometry --cast D --path legacy --portrait --glb` draws a portrait and writes a model in `.build/geometry`. See the [shot comparisons](guides/Pictures.md) for the newer studio.

## Check the film

```sh
./gia direct 56 trial offer,terms,665,985,995,1724
./gia direct 56 rehearse terms --contacts
./gia build 56 fit 270 0 39 1550
./gia check 56
./gia check 56 --replay
./gia check 56 --deep
./gia build 56 gates
./gia build 56 models
```

The trial collects problems with a shot, including faces, sight lines and bodies touching props. Use rehearsal to see the contact points. The board command draws the frame numbers you give it at the width you choose. Run it after preparation.

The scene test changes the timing, tries small invented scenes and looks at real frames. It keeps failing examples for the next check. Use `--replay` for those alone and `--deep` for a bigger set of trials. The gates check the film’s own rules and the mix. The models test opens the actors’ exported poses in Blender. That import is in `scripts/import_poses.py` because it runs inside Blender’s Python environment.

The full review movie needs a checked early cut. GIA tests the encoded pictures, captions, clock, mix and performances and keeps the records in `out/checks`. The owner decides what to do with the result.

## Keep the workshop up to date

Use `./gia workshop map --check` to check [the shared map](REPO_MAP.txt) and `./gia workshop map 56` to include that film’s functions on screen. After changing the shared tools, run `./gia workshop map` to save a new copy. Making or releasing a film leaves it alone.

Run `./gia workshop cycle 56` between films. It makes a temporary copy from the sources and the chosen recordings, builds both cuts, then checks the repeat. It leaves the original and its approvals alone. You can give it `--with FOLDER` to try changes to the film from a folder here. The workshop needs a GIA version of the film.

## What still runs outside GIA

The small command launcher and desktop packager are shell scripts. The five files that still use Python or JavaScript have to run inside their host programs. Blender reads the poses with `scripts/import_poses.py`. Firefox uses `scripts/calendar.js`, `scripts/instagram.js`, `scripts/panels.js` and `scripts/tiktok.js` to read the signed-in pages. The comparison scripts under `.golden` are test equipment. The studio works without them.

Pocket TTS and Phonon still speak. FFmpeg still encodes. The optional external reviews and batch chats use the existing clients. GIA reads the earlier recordings from the original library and puts new takes in this copy. Back up the library, masters and private numbers separately. Those large or personal files stay out of Git.

## Which workshop files stayed behind

I checked all 36 Python files in the old kit. The engine still needs the first one’s work. The other 35 are earlier experiments, measurements and asset builders. No current guide asks a filmmaker to run them. They remain in place for reference.

| Use | Files under kit | Purpose |
|---|---|---|
| Shared | `glb.py` | Read binary glTF and its data arrays, write textures, materials, meshes and the file. GIA uses app/Model/Glb.cs and GlbWriter.cs. |
| Study | `_accept.py`, `_r3.py` | Check the old street scene against geometric targets and measure distant buildings against the sky. |
| Study | `_detect.py`, `_detect2.py`, `_horizon.py` | Try out subject and horizon detectors, diagnose rejected regions and test horizon measures at different aspect ratios. |
| Study | `_diag.py`, `_diag2.py` | Find inconsistent GLB vertex counts and explain failed sky and subject tests on old masters. |
| Study | `_skyref.py`, `_skysteps.py`, `_tilesheet.py` | Sample the reference sky, test brightness steps and inspect texture seams in a sheet. |
| Study | `cast.py`, `cast_rig.py`, `animate.py` | Build early parametric figures and atlases, measure that skeleton and compose its walk and seat clips. |
| Study | `cast_export.py`, `cast_export_local.py` | Export the older animated cast and an alternate version with different arm keys. |
| Study | `head_mh.py`, `head_paint.py`, `preview.py` | Shape a MakeHuman head, paint that layout and inspect faces in the old software renderer. |
| Study | `bake_hand.py`, `cast_sh2_manifest.py` | Blender utilities for the Part 4 dial insert and a clip measurement sheet for the SH2 cast. Neither is part of today’s Blender pose check. |
| Study | `car_audit.py`, `coupe_landmarks.py`, `glbmesh.py` | Inspect an old car shell, compare its silhouette and recover welded triangles for those tests. The current coupe comes ready-made. |
| Study | `seat_fit.py`, `seat_margin.py` | Fit a rider to the old cabin, then study headroom with the silhouette model. |
| Study | `composition.py`, `palette.py`, `measure.py` | Measure subject height and regional colour against early reference pictures for their acceptance table. |
| Study | `gate.py`, `repro_check.py` | Apply the old 900-frame picture checks and compare two runs of its build script. |
| Study | `street.py`, `textures.py`, `uvbake.py` | Construct an early crossroads, paint its tiles and project textures onto sculta meshes. |
| Study | `texel_tex.py`, `texel_uv.py` | Generate the blocky Part 4 tiles and prepare a mesh for tiling in the earlier renderer. |
