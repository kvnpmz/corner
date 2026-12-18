# The Corner · Part 16

**Planning** starts with [PLAN_NEXT.md](PLAN_NEXT.md) and the [Part 15 card](part15/EPISODE.md). Read only that card before the first creative question. After the interview, use the [template](PROMPT_TEMPLATE.md) to write `part16/PROMPT.md`.

**Production** starts in a separate session with that prompt, [FILMMAKING.md](FILMMAKING.md), the [source map](REPO_MAP.txt) and [production rules](PRODUCTION_RULES.md). Work from `/workspace/films/ps2/corner`. Wait for explicit approval of the exact candidate SHA-256 before release.

## Working areas

| Area | Start here |
|---|---|
| Production | [Current stage and next step](production/CURRENT.md) · [Improvements to test](production/IMPROVEMENTS.md) |
| Engine | [Reusable code](engine/) · [Source map](REPO_MAP.txt) |
| Benchmarks | [Part 15 baseline](benchmarks/BASELINE.md) · [Compare two versions](benchmarks/BENCHMARKS.md) |
| Experiments | [Study list and form](experiments/README.md) · [Hand contact study](experiments/part16/hand-contact/STUDY.md) |
| History | [Decisions and trade-offs](history/DECISIONS.md) · [Episode cards](episodes/README.md) |

## Use the Part 15 look

[Open Channel](part15/README.md) is the style reference. Use [engine/](engine/) for new work. The Part 15 runner automatically selects its sealed engine. Leave the released episode and [output tree](out/) intact.

| Task | Where to look |
|---|---|
| Follow the story | [Episode cards](episodes/README.md), [series state](episodes/series-state.md), [last script](part15/SCRIPT.md) |
| Match the painted light | [Look pipeline](engine/look.py), [light](engine/light.glsl), [contact](engine/contact.glsl), [finish](engine/finish.glsl), [episode shader](part15/characters/episode.glsl) |
| Fit and dress the cast | [Roster](part15/roster.py), [characters](part15/characters/), [source rigs and maps](media/cast_part15/), [Afterrain V4 control](../../../test/afterrain/v4/) |
| Block and cut | [Locations](part15/locations.py), [board](part15/board.py), [acting](part15/acting.py), [playback](part15/play.py) |
| Time dialogue and effects | [Readings](part15/readings.py), [conform](part15/prepare.py), [mixer](audio/mix_part15.py), [voice cache](audio/vo/cache/) |
| Check the work | [CLI](../../../tools/corner/README.md), [video checks](../../../tools/video_check.md), [episode checks](part15/preflight.py), [release configuration](part15/release.toml) |

## Preview the setup without writing files

```sh
cd /workspace/films/ps2/corner
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MESA_SHADER_CACHE_DISABLE=true
python3 -B repo_map.py --check
corner ratchet
corner doctor
corner fork 16 --from 15 --dry-run
```

The fork prepares the wrapper, runner, storage and preservation checks, pins, runtime and release configuration. It leaves the episode scripts, tests, mixer and artwork to production. Review the inherited `MGO` cast assertion and `channel` checker, caption and take-decision paths. The fork now omits 40 Part 15 WAV paths from `[pack].extra_sources`. Add the new episode’s selected takes and any required alternates.

Keep the new script, shot data and tests under `part16/`. Give the mixer, cast, media, stems and output their own paths in `audio/mix_part16.py`, `media/cast_part16/`, `media/part16/`, `audio/part16/` and `out/part16/`. The car experiment in [experiments/part15/](experiments/part15/) and the earlier [table handoff](part15/HANDOFF.md) describe studies.
