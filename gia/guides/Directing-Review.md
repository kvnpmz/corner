# Reviewing the cut

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

## Look at your work

| To see | Use |
|---|---|
| one shot or gesture, moving, with sound | `./gia direct N preview ID` |
| any frames of the scene as it is now | `./gia direct N rehearse 0,14,40:80:10,table` |
| compare grips or poses | `./gia direct N rehearse 75 --try 'grab={"offset":[0,-0.018,0.001]}' --contacts` compares the original v0 and a change. Repeat `--try` for independent changes to a cue ID or `props.NAME`. Each replaces the named fields. After `--try` give a cue or prop name and a JSON object, even though the file is Lua. Raw overlap in mm includes steady grips. Zero can mean a gap. Inspect the picture too |
| check a camera move | `./gia direct N rehearse wait --motion` scans a shot or `START:END` within one shot, up to 240 frames at draft size. It shows the biggest change and warns above 25 using the film's brightness test. The final encode can differ |
| lettering, props or hands behind subtitles | `./gia direct N rehearse table --captions` samples each caption and both sides of each cut |
| eye colour after encoding | `./gia direct N eyes table,reply` after a change to a flagged shot |
| the same frames through another camera | add `--lens X,Y,Z,X,Y,Z,FOV`, once for each camera to try |
| where eyes, hands and props are, and who looks at whom | `./gia direct N where 14,55` |
| the whole film early | `./gia build N workprint` |
| every shot at a glance | `./gia review N --overview --sheet` |
| the frames of one shot | `./gia review N --shot ID --sheet` |
| any run of frames, last one excluded | `./gia review N --frames 90:111:2 --sheet` |
| one frame at full size | `./gia review N --frame 105` |
| a detail | add `--crop X,Y,WIDTH,HEIGHT` to `rehearse`, `--shot` or `--frames` |
| the fastest and slowest movement | `./gia review N --motion --sheet` |
| trembling and flicker | `./gia review N --jitter --sheet` |
| what changed since the last review movie | `./gia review N --changes --compare previous --sheet` |
| broken arms, hands and clothes, with fresh eyes | `./gia look N` |

`review` looks at the review movie. For the early cut, add `--movie films/N/out/work/early/night/workprint.mp4`. A preview also writes a contact sheet and a motion report beside its movie.

The early cut is 360 pixels wide, without smoothing. Judge story, timing, staging and sound on it. Judge faces, hands, small props and anything the audience must read at full size.

Watch a pass with the sound off. At each change of speaker, see whose mouth is moving when the new subtitle appears. If a reaction shot gives the answer to the wrong person, try letting us see the speaker start the line before you cut away.

If `large_changes` names a frame inside a shot, look at the frame before it too. This check can stop a build before it writes a new movie. In that case the workprint on disk can still be the previous one. Run `./gia direct N rehearse wait --motion` with the named shot to see the current movement.

The moving thing may be steady in the centre while a patterned tablecloth races underneath it. Try tracking less and letting the thing travel through the shot. A bright sleeve filling a dark close-up can do the same. Give the movement more frames or try a wider view. Check at both sizes.

Frames can be numbers, ranges and the IDs of shots, mixed as you like. A sheet holds up to sixteen, and `--page 2` shows the next sixteen of a movie. It is never larger than about 720 by 1280 pixels, because every picture you open stays in your conversation and is paid for again at each step. So one frame is shown at full size, four at half size and sixteen small. Choose few frames when you need detail, and `--wide` only when that isn't enough. A sheet can't show movement, so for a gesture that matters look at consecutive frames too.

`./gia direct N where 14,55 --on M` prints metres and pixels, so there's no need to write a program for that. `--at X,Y,Z` shows where a point falls in the picture and by how many degrees each person looks past it. `--bone foot.L` adds a joint.

The review packet, `out/checks/review-packet.md`, puts everything GIA measured on the review movie on one page. It says whose eyes, lips, feet and props GIA checked and on which frames, what the automatic checks didn't cover, and how each earlier problem ended. Read the part about what wasn't checked before you call a problem solved. `./gia evidence N --packet` writes the packet again. `./gia evidence N --check-audio` prints the measured loudness, peaks and sync. `./gia ratchet N` compares the review movie with a released film and says which one it chose. Neither command says whether the film is good.

**Fresh eyes.** You know what your pictures should show, so a broken arm is easy to overlook. One in Part 53 reached the owner four times. `./gia look N` shows the review movie, one small picture a second, to a chat that knows nothing about the film. Look at every place it names at full size. Then repair it, or use `--fine` to say what the picture really shows. Use `./gia look N --tell` for the findings, `./gia look N --fine 1 "The wrist is behind the chair"` to explain a particular finding with your own reason, and `./gia look N --repair` to print the handoff to a repair chat. Run `./gia look N` on the new movie. The viewer can miss a fault that is gone within a second and says nothing about movement. This command sends pictures to a separate service as explained in [the rules](CONTRACT.md#the-filmmaking-agents-workspace). Record any failure to get that viewing.

**Eye warnings.** The early check puts live colour warnings through the delivery codec. Start with the encoded risks. The command above tries up to nine open-eye frames per named shot with the current subtitles and reports the median vivid red pixels in each eye. For the standard cast the median in **each** eye has to be above 15. Look closely at a narrow pass. The same nine pictures can come out differently when compressed as part of a whole movie. One reading of 16 fell to 13 that way. Give the far eye room in the frame and try the angle and light again. `trial` checks the geometry. GIA checks the finished movie across the full shot.

**Exposure warnings.** If you suspect a lighting problem, `./gia build N workprint --until drawing` shows early risks while the render continues. Check the named frame. Even a deliberate solid ending fails the movie check. If a fully decoded early cut failed, inspect it with `./gia review N --movie films/N/out/work/early/night/workprint.mp4 --frames 40,41 --sheet` using the frames at issue.

**A rejected review movie.** If `review` reports a missing `candidate.sha256` after a build, read `./gia status N --brief` and the failed check first. GIA writes that file when the movie passes. Giving `--movie` the same path still requires it. Use any pictures the failed check saved, such as `out/checks/eye-pairs.png` for eye colour. Try `./gia direct N rehearse 40,41` on the frames in question. That shows the scene as it is now. The exception for looking at a failed early cut applies only to the workprint.

## Listen to it

**The local transcriber.** Nano runs on this computer. It writes down words and their timing in each take and checks the lines in the movie. Look for a word it missed, a voice buried in the mix or a pause of a third of a second or more inside a line. The speech check treats figures and their spoken forms alike. It accepts a correct second reading with silence around the recording. Nano can miss a bare “K.” or guess a word from context. A correct transcript and a good performance are two different things.

```sh
./gia direct N take minutes
./gia review N --speech
./gia review N --line minutes,moved
./gia listen films/N/out/checks/night/0-minutes.wav --local
./gia listen films/N/out/candidate_N.mp4@12:14.5 --local --json
```

The last two commands transcribe one recording or part of one. Times after `@` are seconds. With `--json` you also see word starts on the clock of the file. A separate transcription leaves the take, checks and listener record alone.

`--line` gives you two clips. Play `ID-context.wav` first. It adds up to half a second at each end, so you may hear the start of the next word cut short. Compare `ID-line.wav` for the line alone. If the listener guesses a stray word at the edge, play through the next complete line in the movie before changing the take.

**The listening service.** Ask for a judgment about a line, a sung note, a sound or the whole soundtrack only under [the rules](CONTRACT.md#the-filmmaking-agents-workspace). The question form sends audio to OpenAI. These examples compare the first two takes and ask about a finished movie.

```sh
./gia listen films/N/out/checks/night/0-minutes.wav films/N/out/checks/night/1-minutes.wav --ask "Which recording pauses longer after the word said?"
./gia listen films/N/out/candidate_N.mp4 --ask "Where does the music make a line hard to follow? Give times."
./gia listen films/N/out/candidate_N.mp4@12:14.5 --ask "Is there a click or a dropout?" --choices yes,no
./gia review N --speech --listen
./gia review N --line minutes,moved --listen
./gia review N --line moved --ask "Which word is hardest to make out?"
```

* **Compare when you can.** “Which of these two…” is more reliable than “Is this good?” GIA plays two recordings in both orders. It reports a verdict only if the answers agree.
* **Ask one narrow question.** Avoid hinting at what you hope to hear. A clipped “she’s” or a sung “you” that drifts to “ee” is easy to miss in isolation. Put it beside a clean take.
* **Check important lines even when the transcript is right.** With `--speech --listen` only suspicious lines go to the judge. If there are none, nothing is heard. With `--line` you choose the lines.
* Leave a quarter of a second around any word you cut out. A hard edge sounds like a fault. Keep to six clips and three minutes in a question.

| What you see | What it means |
|---|---|
| A verdict or a description | The judge heard the clip. `reused` counts saved answers to the same question about the same sound. GIA sends nothing for a saved answer. `--fresh` asks again. |
| `no audible difference`, `inconclusive` or `cannot tell` | The judge heard the clip and the question remains open. Keep that uncertainty in your notes. |
| `identical samples` | The recordings are the same. GIA skipped the question. |
| Exit code 4, or `Listening unavailable` in a review | The judge did not hear the clip. The review command can still finish. Record that limitation. |

**Limits.** GIA sends mono sound. That leaves left and right for you to judge. One answer never certifies a whole mix. The judge is weak at acting, taste and the naturalness of a voice. The owner decides.

**What may go out.** Only sound made here by the film studio. GIA recognises finished films, generated audio and saved voices. Keep reference footage on this computer. The service refuses it. For sound of unknown origin, such as a scratch reading or something in `media/`, add `--ours` only if the studio made it. Never use that switch for anybody else’s sound. GIA says how much audio it is about to send. No build or automatic check sends any.

**What GIA keeps.** Each question is tied to the exact file you asked about. Under “What the listener said” the packet lists new and saved answers about this movie, open questions, times the service was unavailable and lines you did not ask about by name. An answer about an earlier cut can carry over only when the sound is identical. The packet says when that happens. If you changed the sound, ask about the new movie. The packet updates even after gate.

**The meters.** `./gia evidence N --check-audio` reports loudness, headroom and sync. Listen for what those numbers cannot tell you.

## The film's card

GIA starts `card.md` when you claim the film. Keep the number and series in that first heading. Finish the title and describe what the audience sees. Here is the final file of the Late Bus exercise.

**Sample file** `card.md`

```markdown
# Part 26 • Goon Intelligence Agency • Late Bus
Story • Two men wait so long for a bus that they move in. Then they hear that the stop has moved.
Cast • Marv (M, Pocket marv), Gus (G, Pocket javert) and the driver (D, Phonon Delia, heard only).
Wardrobe • NO PLANS TODAY shirts, black for Marv with his earpiece and white for Gus.
Ending • Neither man gets up.
Worth copying • bus stop, bench (set.lua stop); starting to speak and giving up, hesitation (scene.lua nearly)
Setting • A bus stop at dusk.
```

The title and the first five facts are required. Add up to three other facts, one per line. GIA adds the master path, SHA-256, source commit, script, frames and duration at release. The card can change without a render.

List two to five reusable details under `Worth copying`. Separate them with semicolons. Give each the words a viewer would use, a comma and another word someone might search for, then the film file and name of the function, table or cue in parentheses. Try `wanted poster, flyer (paper.lua wanted)`. Then `./gia reference find flyer` points to it. While the line is unfinished GIA suggests some of the largest new pieces. It checks the alternative words and the destination. Check that someone could guess those words.
