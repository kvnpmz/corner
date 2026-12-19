# Part 18 setup and Part 15 style reference

See [release history](history/README.md) for archived paths and gaps.

Run `corner ratchet` to see the last delivery or compare the current candidate with it. This reads local evidence without rendering or approving anything. Record improvements, remaining problems and where to see them once in `next/checks/review-notes.txt`.

**Planning** starts with [PLAN_NEXT.md](PLAN_NEXT.md) and the [Part 17 card](films/part17.md). Read only that card before the first creative question. After the interview, use the [template](PROMPT_TEMPLATE.md) to write `next/PROMPT.md`.

**Production** starts in a separate session with that prompt, [FILMMAKING.md](FILMMAKING.md), the [source map](REPO_MAP.txt) and [production rules](PRODUCTION_RULES.md). Use the [production hooks](PRODUCTION.md) and `corner status N --brief` throughout. Work from `/workspace/corner`. Wait for explicit approval of the exact candidate SHA-256 before release.

During production, `next/` holds the prompt, script, code, audio, media, candidate, versions, checks and temporary work. The first line of `next/EPISODE.md` identifies the active episode. [Library](library/) holds the shared cast, set, cars, textures and voice cache.

[Pocket TTS](../tools/pocket-tts/README.md) voices Marv and Gus, [Phonon](../tools/phonon/README.md) voices the rest of the cast and [Parakeet](../tools/parakeet/README.md) transcribes the mix and each line.

[Benchmarks](benchmarks/BENCHMARKS.md) · [Experiments](../archive/corner/experiments/README.md)

## Use the Part 15 look

[Open Channel](../archive/corner/part15/part15/README.md) is the style reference. Use [engine/](engine/) for new work. Leave the released episode and [films](films/) intact.

| Task | Where to look |
|---|---|
| Follow the story | [Episode cards](films/), [series state](films/series-state.md), [last script](../archive/corner/part17/SCRIPT.md) |
| Match the painted light | [Look pipeline](engine/look.py), [light](engine/light.glsl), [contact](engine/contact.glsl), [finish](engine/finish.glsl), [episode shader](../archive/corner/part15/part15/characters/episode.glsl) |
| Stage Marv’s pistol in Part 18 | [Painted prop, hand animation, flash and sound](library/props/marv_pistol/README.md) · [Renderer adapter](engine/marv_pistol.py) |
| Fit and dress the cast | [Series adapters](engine/ensemble/), [cast inputs](library/cast/), [Afterrain V4 control](../test/afterrain/v4/) |
| Block and cut | [Locations](../archive/corner/part15/part15/locations.py), [board](../archive/corner/part15/part15/board.py), [acting](../archive/corner/part15/part15/acting.py), [playback](../archive/corner/part15/part15/play.py) |
| Time dialogue and effects | [Voice bank](engine/voicebank.py), [mixer](engine/soundstage.py), [voice cache](library/vo/cache/) |
| Check the work | [CLI](../tools/corner/README.md), [video checks](../tools/video_check.md), [episode checks](../archive/corner/part15/part15/preflight.py), [release configuration](../archive/corner/part15/part15/release.toml) |

## Preview the setup without writing files

```sh
cd /workspace/corner
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MESA_SHADER_CACHE_DISABLE=true
python3 -B repo_map.py --check
corner ratchet
corner doctor
corner fork 18 --from 17 --dry-run
```

The fork adapts the archived wrapper, storage guard and verification and release settings, preserving existing files. From Part 18 it installs the [shared runner](../tools/corner/templates/direct/run) and the [directed workflow](DIRECTING.md) with a blank `next/cues.json`. Choose actors in cues.json and supply creative hooks in craft.py, mix.py, blocking.py and staging.py. The runner uses the workspace Python environment. Commit sources before release and record that commit on the episode card. Shipping commits the film, card and checks to `films/`, clears generated work and stills, then archives the rest of `next/` under `../archive/corner/partN/`.
