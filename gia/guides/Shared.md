# Which films use what

I chose four remakes for the different jobs they give the studio. The films use the same crew, clock, drawing, sound, checks and movie writer as a new film. Their saved voices and word starts come from the originals. No film can import a different film.

| Film | What to look for | Files to open in its folder |
|---|---|---|
| [31 · Scheduling Conflicts](../films/31) | Seated agents, paper moving on a surface, fingertips, clock ticks and a timed silence. Two streets of traffic outside. An earlier pair of shirts. | `scene.lua`, `office.lua`, `agency.lua` and `sound.lua` |
| [47 · Wrong Bank](../films/47) | A guest voice and face, a two-handed tray, a fifty disappearing into a pocket, walking to a mark, people on the street, a door, driver and passenger. | `set.lua`, `street.lua`, `blocking.lua` and `voices.lua` |
| [53 · In Your Area](../films/53) | A seated actor and three others, a portrait painted onto screens, two hands on one pistol, the flash, linked arms, a moving camera and a car radio changing rooms. | `duet.lua`, `profiles.lua`, `operations.lua`, `dates.lua`, `checks.lua` and `sound.lua` |
| [56 · House Rules](../films/56) | A film that directs movement entirely with its own functions. Separate hands, a hinged sign, phone filtering, reflections, a lighting switch, a plant riding in a seat belt. | `blocking.lua`, `things.lua`, `set.lua` and `sound.lua` |

## Shared pieces

* The four films go through the same Lua reader and time resolver. Parts 31, 47 and 53 use 48, 68 and 75 actions. Watch the timed turns in 31, the moving props in 47 and the camera following the cast in 53. Part 56 uses timed moments, sampled poses and one camera function with no actions in its table.
* The regular standing, walking and seated poses, grips, two-hand holds, contact with furniture and carried props, the older and newer shirts, the women’s designs and the street walkers all appear. So do the shared pistol, the ready-made coupe, its controls and glass, lettering, the room and street materials, shadow pass, lights and finishing shader. The early cut and review exercise both picture sizes and the native path with readbacks and workers.
* The saved performances include both voice programs, two different voices for Marv across the four, a guest, and the same takes on every run. The four use the six-layer mixer, printed captions, footsteps, effects, music, stereo placement, levels, cross-checks of the mix and the GPU listener. The phone and room voices use different processing in Part 56. Part 53 checks its music and the two error sounds inside the movie’s own tests.
* In production each film also ran the drawing and sound checks, posed imports in Blender, property trials, clearance, independent decoding, face and stillness checks, verification, a packet and the release preflight. No remake was approved for release.

## Which choices are unused

Here are the names in the shared tables. These are choices by name in the action and cast tables and the lighting selections, including the default turn and daylight. A hand drawn by a custom function can make a fist without using the named pose. A walk with the stroll gait uses the walk action. A body target here is one named explicitly as part of a target path.

| Kind | Selected | Unused in these films |
|---|---|---|
| Looking | turn, snap, slow, sidelong | eyes, whole |
| Mood | neutral, warm, amused, grin, proud, cold, glare, affront, hurt, worry, alarm, doubt, quizzical | strain |
| Idle motion | calm, still | tense, lively |
| Short gestures | blink, turn, nod, lean, settle, almost | glance, expression, bend |
| Grip | touch, tap, tray, card, pistol, brace | flat, rim, pinch, wrap, over, under, utensil, handset |
| Free hand | open | stop, fist, point, show, ready |
| Body targets | pocket | mouth, chin, nose, brow, cheek, temple, ear, chest, front, belly, shoulder, back, lap |
| Gait | stroll | walk, hurry, creep |
| Lighting | day, evening, night, inside | street |

None of the four uses the early cast and stage, the snapshot writer, the crown, tie and formal outfits, the study figure, the crowd counter or the speech repair hook. The films also leave out the tools for making a new car body or cabin, trucks, trams and other road vehicles. The cars parked in 31 and 47 use `house/street.lua`. The pink coupe loads the verified parts. The old cap, suit and vehicle studies, model checks, snapshot and drawing tests exercise more of the library. A film with locked voices does not show a new audition, the voice queue, a fresh word measurement or voice replacement. The optional CPU and portable drawing settings, broken inputs, repair and delivery steps have their own tests. Live online reviews were not used in these comparisons.

## Checking the list

I also measured which C# files were actually reached by two tests. They compile all four films, compare all six sound layers and draw frames from every shot at both widths. This narrower count uses warm painted materials. It stops before encoding, release checks and reports, so those functions do not appear in it. A touched file means at least one line ran. It says nothing about unvisited paths within a file.

| Subject | Files reached | Files with no line run by these two tests |
|---|---:|---|
| Maths | 11 / 12 | Numbers |
| Scene | 22 / 23 | CrewCrossings |
| Lua | 14 / 16 | LuaSetChecks, LuaSource |
| Ensemble | 22 / 38 | Batch, Cast, Crown, Dye, Gus, Players, PlayersHair, PlayersLocks, PlayersPaint, PlayersSpecimen, SeriesEyes, SuitPaint, SuitPaintExtras, Tie, Wardrobe, WardrobeHands |
| Model | 19 / 31 | CabinInterior, CarClearance, CarMaterial, GlbWriter, Maps, Shell, ShellCut, ShellLamps, ShellPanels, ShellWheels, StreetCrowd, StreetVehicles |
| Picture | 16 / 39 | Encode, Eyes, EyesSamples, LegacySable, Positions, Presets, Previews, PreviewsCompare, PreviewsFlow, PreviewsMotion, Proof, Rehearsal, RehearsalMotion, RenderChecks, RenderCut, RenderRecords, Selections, Stage, StageDraw, StageMaps, StageSnapshot, StageTargets, Triangle |
| Sound | 27 / 42 | Audition, Listener, MixLevels, MixRepair, MixReview, Nano, NanoNative, NanoResample, Readings, Recognition, SpeechCheck, SubtitlesFaces, SubtitlesTrack, Takes, WordsAlignment |

To repeat that measurement on this machine, use `sh .work/Films/cover.sh >.work/Films/coverage.log`, then `python3 -B .golden/Films/coverage.py`. The run uses the .NET test kit’s coverage collector. The resulting list of methods and files is in `.work/Films/used.json`. `.work/Films/terms.json` lists the numbered films using each group of named choices. [Picture measurements](Pictures.md) include each shot.
