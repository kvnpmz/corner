# GIA

GIA is the Goon Intelligence Agency. Marv and Gus make one-minute comedies. This is the new, local studio for them. The original studio and all its films stay in place.

The studio is under construction. [Progress](PROGRESS.md) says exactly what has been tested.

## Try it

From this folder, run

```sh
./gia bootstrap
./gia doctor
./gia help
./gia test
```

The first command builds the application, native library and tests. It needs .NET 10, Zig 0.17.0, NuGet and the Linux graphics and movie tools on this computer. The doctor draws a small lit triangle and puts a one-second movie in `.build/doctor/triangle.mp4`. The tests include a real command scenario. Skipped scenarios still need their steps or describe a human decision.

Keep [PLAN.md](PLAN.md) and [TASK.md](TASK.md) with this copy. The command lives here. Nothing needs installation in the original studio.

## Rehearse a scene

```sh
./gia convert 56
./gia direct actions
./gia direct 56 check
./gia direct 56 compile
./gia direct 56 shot shoe
./gia direct 56 actor G --json
```

The converter reads the original brief, script, cue sheet and voice choices. It leaves edited files alone. The translated film has its own folder in `films/56`. Old voice files stay in the original cache. The word times on this remake come from the released performance.

Edit `scene.lua` for the shots and gestures, and `voices.lua` for the reading choices. The film can load more Lua from its own folder, like `blocking.lua` here. Run `check` to try an edit in memory. Run `compile` to keep the edit, sampled cameras, speech and gestures in `out`. A changed source or damaged track invalidates that saved performance. The old review notes describe the original movie. The remake needs its own review.

## Hear the film

For a new film, use the following commands after writing the script and choosing the voices.

```sh
./gia build 56 voices
./gia direct 56 takes --timing
./gia build 56 approve
./gia build 56 prep
```

Use your own film number. A remake with saved choices can go straight to `prep`. The first command asks Pocket TTS or Phonon for the alternatives that have no recording yet. It saves new takes in GIA’s library. Pick your readings in `voices.lua`. Approval here locks those recordings. The owner still decides whether to release the film.

Prep makes the performance, subtitles and sound layers. `sound.lua` says when to place each sound and how to mix it. Use `house.audio` for the shared effects. `checks.lua` can call for silence, a sound on a particular frame or conditions on the individual layers.

The local listener hears both the words and their times. The doctor reports which chip it uses. On a machine without working Vulkan you can explicitly change the setting in `gia.toml` to `cpu`. If a word sounds wrong, the check listens again with a little silence on each side. [The listening comparison](guides/Listening.md) names every change in the old films.

## Inspect a figure

```sh
./gia geometry --cast M
./gia geometry --cast D --path legacy
./gia direct 56 geometry 665 --json
```

The first two dress one actor in the current or earlier wardrobe. The last command uses the actual film, with its props, body movement, shadows, surfaces and any view through a window. Geometry here is measured before lighting and subtitles. The shared drawings read copies of the cast, car and props in `library`. The lettering uses the supplied Aileron face. Its licence sits beside it.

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

Rehearsal reads the current files, even during a build. A preview includes sound, a sheet of labelled frames and a motion check. These are in `films/56/out/work/detail`. The early cut is `out/work/early/night/workprint.mp4`. The full-size test movie is `out/work/look/night.mp4`. A test movie needs no outside viewer. At this stage the production checks and the release steps are still being built.

For a figure from the early films, `./gia geometry --cast D --path legacy --portrait --glb` draws a portrait and writes a model in `.build/geometry`. See the [shot comparisons](guides/Pictures.md) for the newer studio.
