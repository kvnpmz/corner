# t105 — Audio recovery: compliant mix in a fresh worktree

Worktree: `juniper-t105` (branch `agentcraft/juniper/t105-audio-recovery`, based on local
`main` at `5eeed43`). Pipeline used exactly as committed on main: `vo.py` natural-pace fit
(`SLOWEST_FIT = 0.85`), `edit.py` deterministic `-55 dBFS` room floor, local Kokoro
`am_michael` (`SHORTS_VOICES=/workspace/voices`), no network, no installs, no publish.
No reference frames were read, copied or used.

## 1. Clause actions and stems

12 audible stems were re-synthesised (`c13` at its `speed: 1.55` then trimmed); `c02` and
`c09` are `"mute": true` and are slot-length digital silence (dropped from speech).
Every stem is exactly its slot length. All 14 stems came out **byte-identical to the
committed t98 stems** (the regeneration is fully deterministic).

| id | action | slot s | file s | speech s | bytes | sha256 |
|---|---|---|---|---|---|---|
| c01 | regen | 4.300 | 4.300 | 2.933 | 412,844 | `e6c3f4c1a406891a781c2aca24b563e780683ce34fa5d8229a51067a19003312` |
| c02 | mute (kept) | 0.100 | 0.100 | — | 9,644 | `639dad0ac2923f5fe9e9ccfb99aa9b3084048e2e53317d1903e6e899a4f6296a` |
| c03 | regen | 2.800 | 2.800 | 2.224 | 268,844 | `d2aa6e3b719719b1d42a5cbbdeed86f48595db73e3f098caa4319b25b16b1ad1` |
| c04 | regen | 0.900 | 0.900 | 0.792 | 86,444 | `9e61bec249e25dd9a97e631cb0e2d12bbe5d45a365c1d9ba09adf152f5a10d02` |
| c05 | regen | 3.300 | 3.300 | 2.161 | 316,844 | `48a398fca9e4901cb8cfb92078541d5de4009eb755b2ded95cf8230f196da1c6` |
| c06 | regen | 1.300 | 1.300 | 1.108 | 124,844 | `77f09b4fd52539e52db1f168ae56c9199ac38a63f4179d8fc6579d68e26b3624` |
| c07 | regen | 9.300 | 9.300 | 2.540 | 892,844 | `62bf4872b895eea70beeb653ec7bf1297a471d818c5f1f14d169f0aa0eb4e1da` |
| c08 | regen | 3.200 | 3.200 | 2.290 | 307,244 | `8230e0131296e6ce84fa99fb4c8d4d7d06c5aed94cdd72c94e3df1d0dfd66295` |
| c09 | mute/drop | 0.400 | 0.400 | — | 38,444 | `614c6c5c9562e54eaad477e060be135ee8cf6c05b08b4e5a3ca4d73352df57ef` |
| c10 | regen | 2.300 | 2.300 | 2.142 | 220,844 | `b867425e8eb89881a4058f968e8e671c67d7414306a75ab35ae41748e0ef7dc1` |
| c11 | regen | 3.000 | 3.000 | 2.385 | 288,044 | `ae527e79c03c86c6070732e30d4964225228cbbd3513f8f8d57f9c5f60e81c5e` |
| c12 | regen | 5.700 | 5.700 | 1.719 | 547,244 | `a87f63c55278125814bb7b96e3f35c4a34a3c65dfac5f7022789666b3b227623` |
| c13 | trim | 0.400 | 0.400 | 0.328 | 38,444 | `88f6a37ec33cc9838a0c6aac94b260ea57e2b7a96e4f02df1f709a56828d04c5` |
| c14 | regen | 3.400 | 3.400 | 1.840 | 326,444 | `aba32cf78594fe6d2b73e4c2f2ffc281445940f3593df6c8d6c6de5b51301132` |

Speech rates stay natural (e.g. c01 8 words / 2.93 s = 2.7 w/s, c07 7 / 2.54 = 2.8 w/s);
the restored short texts deliberately pad their long slots instead of being stretched
(`vo.py` caps slow-fit at 15 %). `facts.py`, `textcheck.py`, `subs.py`, `seal.py` all pass
(`seal 21 files`, `subs 11 cues`).

## 2. Text / cue equality vs main (no text edits)

Every word-half file regenerated **byte-identical to `main` HEAD** (`git show HEAD:…`,
sha256 compared, all `SAME`): `project.yaml`, `story.json`, `clauses.json`, `vo/vo.json`,
`vo/words.json`, `subs/subs.srt`, `subs/subs.ass`, `facts.json`, `look.json`, `seal.json`,
`edit.jsonl`.

- `subs.srt` sha256 `78a756b958e9d2ace00d48b0a168dd42de982e9f7eef928cb8fcd2b2b52ba648` (689 B)
- `subs.ass` sha256 `f8a6d01dd50a3aa32ecfcdf928e6dc10b486dc8d0d41961be5eff665c8536dcb` (1,338 B)
- cues: **11** in both `.srt` and `.ass`
- clause texts (14) and story scene texts (14) equal to the pre-t96 originals in `tmp/t98/orig`;
  `words.json` clause texts equal, total 40.400 s.

## 3. Mix

| artefact | path | bytes | sha256 |
|---|---|---|---|
| mix | `shorts/projects/2026-12-01/008-blue-soldier-hunts/edit/mix.wav` | 3,878,478 | `decbb16b16aa971ed8f160a3739cb1c62c93808b216a0b89744c42ea567fcd9a` |

Duration **40.400 s**; rebuilt by `edit.py` with the seeded `-55 dBFS` room floor and the
static RMS gain to `-18 dBFS` / peak cap `-1.5 dBFS`. The mix is byte-identical to the
committed t98 mix (the whole audio path is reproducible).

## 4. Measurements

| metric | value | gate |
|---|---|---|
| mix duration | 40.400 s | 40.400 ± 0.05 |
| **longest exact-zero run** | **0.005125 s** | < 0.2 s |
| zero runs / total zero | 3,599 / 0.415438 s | — |
| runs > 0.2 s | **0** | 0 |
| overlap c02/c03 | **0.000000 s** | 0 |
| overlap c09/c10 | **0.000000 s** | 0 |
| overlap c13/c14 | **0.000000 s** | 0 |
| concurrent-speech pairs (all 14) | **0** | 0 |
| mix RMS | **-18.67 dBFS** | ≥ -22 |
| mix peak | **-1.50 dBFS** | true-peak cap -1.5 |
| reference video audio RMS / peak | -17.24 / -0.59 dBFS | context |

## 5. MP4 export and strict check — pending t100 frames

No accepted frame directory exists yet: the project `frames` path is a self-referential
symlink (`/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames` → itself),
and no `f_01211.png` from the accepted t94 render exists. Kit's **t100** is regenerating the
accepted 1,212-frame render. Per Root's instruction, stale t96/t97/`.pre-t98.bak` frames were
**not** used and `check.py --strict` (which needs `out/<id>.mp4` + 1,212 frames) was **not**
run. The t98 MP4 (`sha 1eaea813…`, 32,276,700 B) is a stale artefact and was not reused.

`edit.py` was run with a temporary local `frames.json` existence stub only (no pixels); the
project `frames` symlink was then restored to its committed target. No MP4 was exported and
no publish/catalog change was made. **t106 (publish) remains blocked on t100 frames**; once
t100 materialises the accepted frames, the unchanged audio can be exported and checked.

## Reproduce (audio half)

```
cd <worktree>; P=shorts/projects/2026-12-01/008-blue-soldier-hunts
SHORTS_VOICES=/workspace/voices /workspace/venv/bin/python shorts/scripts/vo.py --project $P
/workspace/venv/bin/python shorts/scripts/facts.py --project $P
/workspace/venv/bin/python shorts/scripts/textcheck.py --project $P
/workspace/venv/bin/python shorts/scripts/subs.py --project $P
/workspace/venv/bin/python shorts/scripts/seal.py --project $P
/workspace/venv/bin/python shorts/scripts/edit.py --project $P
/workspace/venv/bin/python tmp/t105/measure.py $P tmp/t98/orig
```
