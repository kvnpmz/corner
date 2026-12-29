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
