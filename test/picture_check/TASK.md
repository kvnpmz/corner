# Catch a broken arm before the owner does

## What happened

Part 53 reached the owner four times with Gus's forearm broken in a close shot. The white sleeve ended in a hollow tube and the hand under it was bent with stiff fingers. All 12 automatic checks passed every time, and four film chats reviewed the frames without seeing it. The owner saw it at once: "his sweater sleeve looks like a weird tube, and his hand is kinked bizarrely."

## The evidence

* Broken: `/workspace/archive/corner/part53/versions/6c325eeaad90824731544b918b911d1f08e458a2a3f345296e0eba7cdfe1c194.mp4` from 3.4 to 5.2 seconds. That is the shot `charge`, frames 102 to 156. The two older movies in that folder show the same arm.
* Fixed: `/workspace/archive/python-corner/corner/films/part53.mp4` at the same time.

## The goal

Before a film is shown to the owner, something that did not build it looks at the picture for bodies and clothes that are broken, and the film chat repairs what it finds. The owner should not be needed for this.

## Done means

1. It reports the broken arm in the old movie and stays quiet on the fixed one.
2. It has looked at a few released films, for example Parts 47 to 52, and you can say how often it raises a false alarm.
3. It then runs for every new film without anyone asking, and you can say in one sentence where it lives and what it costs per film.

If step 1 or 2 fails, stop there and tell the owner what you saw. A check that cries wolf is worse than none.

## Ways to do it

These are suggestions. Measure before you choose.

* A fresh chat looks at frames of every shot with a short list of what to look for, and its findings go to the film chat as notes. This needs no change to the engine. The film chats had the frames and missed the arm, so first find out whether a viewer who is told what to look for does better.
* A measured check in the engine, such as the camera seeing the inside of a sleeve, or a wrist bent further than a wrist can bend. It costs nothing per film once built, but it changes the engine.
* A sentence in the film guide alone is probably too weak, for the reason above.

## Limits

* This job starts a few short test chats. The owner was told so with the prompt.
* Work in this folder until the check is proven.
* Films are now made in batches by Showrunner, see `/workspace/archive/python-corner/corner/PRODUCING.md` and `/workspace/archive/python-corner/tools/showrunner/README.md`. Change the engine, the tools or a guide only when no film is being made, and change a guide by the smallest sentence that does the job.
* Release, upload and delete nothing. Commit only if the owner asks.
* Report to the owner in plain English, the result first.
