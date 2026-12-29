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
