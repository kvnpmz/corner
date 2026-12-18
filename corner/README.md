# Part 17 setup and Part 15 style reference

Run `corner ratchet` to see the last delivery or compare the current candidate with it. This reads local evidence without rendering or approving anything. Record improvements, remaining problems and where to see them once in `out/partN/verification/review-notes.txt`.

**Planning** starts with [PLAN_NEXT.md](PLAN_NEXT.md) and the [Part 16 card](films/part16.md). Read only that card before the first creative question. After the interview, use the [template](PROMPT_TEMPLATE.md) to write `part17/PROMPT.md`.

**Production** starts in a separate session with that prompt, [FILMMAKING.md](FILMMAKING.md), the [source map](REPO_MAP.txt) and [production rules](PRODUCTION_RULES.md). Work from `/workspace/corner`. Wait for explicit approval of the exact candidate SHA-256 before release.

[Benchmarks](benchmarks/BENCHMARKS.md) · [Experiments](../archive/corner/experiments/README.md)

## Use the Part 15 look

[Open Channel](../archive/corner/part15/part15/README.md) is the style reference. Use [engine/](engine/) for new work. The Part 15 runner automatically selects its sealed engine. Leave the released episode and [films](films/) intact.

| Task | Where to look |
|---|---|
| Follow the story | [Episode cards](films/), [series state](films/series-state.md), [last script](../archive/corner/part15/part15/SCRIPT.md) |
| Match the painted light | [Look pipeline](engine/look.py), [light](engine/light.glsl), [contact](engine/contact.glsl), [finish](engine/finish.glsl), [episode shader](../archive/corner/part15/part15/characters/episode.glsl) |
| Fit and dress the cast | [Roster](../archive/corner/part15/part15/roster.py), [characters](../archive/corner/part15/part15/characters/), [source rigs and maps](../archive/corner/part15/media/cast_part15/), [Afterrain V4 control](../test/afterrain/v4/) |
| Block and cut | [Locations](../archive/corner/part15/part15/locations.py), [board](../archive/corner/part15/part15/board.py), [acting](../archive/corner/part15/part15/acting.py), [playback](../archive/corner/part15/part15/play.py) |
| Time dialogue and effects | [Readings](../archive/corner/part15/part15/readings.py), [conform](../archive/corner/part15/part15/prepare.py), [mixer](../archive/corner/part15/audio/mix_part15.py), [voice cache](audio/vo/cache/) |
| Check the work | [CLI](../tools/corner/README.md), [video checks](../tools/video_check.md), [episode checks](../archive/corner/part15/part15/preflight.py), [release configuration](../archive/corner/part15/part15/release.toml) |

## Preview the setup without writing files

```sh
cd /workspace/corner
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MESA_SHADER_CACHE_DISABLE=true
python3 -B repo_map.py --check
corner ratchet
corner doctor
corner fork 17 --from 16 --dry-run
```

The fork prepares seven items covering the wrapper, runner, storage and preservation checks, pins, runtime and release configuration. It identifies 19 referenced scripts to adapt. It leaves the episode scripts, tests, mixer and artwork to production. Review the inherited `MGCF` cast assertion and `night` workprint, look, checker, caption and take-decision paths. Keep the checker path in the rebuild commands consistent with the packaged copy. The fork now omits 34 Part 16 WAV paths from `[pack].extra_sources`. Add the new episode’s selected takes and any required alternates.

Keep the new script, shot data and tests under `part17/`. Give the mixer, cast, media, stems and output their own paths in `audio/mix_part17.py`, `media/cast_part17/`, `media/part17/`, `audio/part17/` and `out/part17/`. The car experiment in [experiments/part15/](../archive/corner/experiments/part15/) and the earlier [table handoff](../archive/corner/part15/part15/HANDOFF.md) describe studies.
