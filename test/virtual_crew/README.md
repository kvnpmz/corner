# Four released films, acted by the crew

On 24 December 2026 the scene file learned to ask for [looks, moods, hands, props and walks](../../archive/python-corner/corner/DIRECTING.md#looks-hands-props-and-walks). Four released films were staged again that way to see whether it holds up. Copy from them, and rehearse them again after a change to the engine. The releases are untouched, and nothing here may be released.

| Film | Staged again | Cues | Lines of movement code | Before and after |
|---|---|---|---|---|
| [Part 28](part28/cues.json) | All of it. Five people at a table, a dish passed across it, three forks | 94 | 151 → 12 | [sheet](sheets/part28.jpg), [film](films/part28_released_and_rebuilt.mp4) |
| [Part 27](part27/cues.json) | All of it. Two raised guns, a phone out of a pocket, a caller somewhere else | 50 | 155 → 8 | [sheet](sheets/part27.jpg), [film](films/part27_released_and_rebuilt.mp4) |
| [Part 26](part26/cues.json) | The briefcases, up to frame 1246. A dial, two latches, a lid, a bottle, a few steps. The drive is still Python | 67 | 159 → 90 | [sheet](sheets/part26.jpg), [film](films/part26_released_and_rebuilt.mp4) |
| [Part 25](part25/cues.json) | Gus and the cake, frames 591 to 795. The rest is still Python | 8 | 368 → 338 | [sheet](sheets/part25.jpg) |

Each folder holds only the files that differ from the release. The rest comes from `archive/corner/partN`. The films show the release on the left and the rebuild on the right. Sheets and films stay on this computer, out of Git.

## What to look at

* **A thing handed over.** `c_push`, `push`, `f_pull` and `pull` in Part 28. Claire pushes the dish and Nell takes it, each with fingers on the rim.
* **A tool in the fingers.** The three forks in Part 28 hang from the hands. `d_tip` tips one while `d_drop` lowers the hand.
* **Out of a pocket and to the ear.** `m_phone` and `answer` in Part 27. The hand takes the phone, then the phone travels to the ear and the hand goes with it.
* **Something that opens.** `lid`, `latch1` and `latch2` in Part 26 turn about their hinges, and Gus's fingers go along.
* **Carried while walking.** `g_enter` and `g_cake` in Part 25. Later he keeps the cake on one palm, takes out a phone with the other hand and shows it.
* **Cues beside Python.** Part 26. `blocking.base` adds to the acting before frame 1247 and drives the car after it, and `mix.py` takes the click of a latch from the scene with `directions.when`.

## What came out

Parts 26, 27 and 28 went through the whole production rehearsal, with the early cut, the review movie and the full verification. Their contact checks cover every frame. Part 25 keeps every promise of its scene and adds no contact. It is older than two of today's checks and fails them with or without the crew, over Marv's push-up shoes and the clothes of two passers-by.

Counting every file that changed, Python went from 2,447 lines to 1,938. The numbers set by hand, those in the scene file included, went from 6,788 to 4,735. Most of what is left builds the sets.

Part 25 also looks better than the release. There the jacket went 22 mm into the cake and the feet slid up to 28 mm while planted. In Part 28 Claire's eyes missed the dish by 22 degrees.

## Rehearse one again

```sh
cd /workspace && venv/bin/python3 -B archive/python-corner/tools/corner/tests/production_cycle.py 28 --with test/virtual_crew/part28
```

It works in a private folder that it deletes afterwards, and takes about four minutes.
