# t97 — re-TTS finalisation report (report only)

Status: **report submitted for review**. No audio was regenerated, no new pipeline added, nothing
published. The only writes on this branch are this report and the measurement scripts under
`tmp/t97/`.

Merge: `git merge --no-edit agentcraft/wren/t96-re-tts-affected-clauses` → fast-forward,
`HEAD = 0eabf52` ("t96: local re-TTS and rebuilt mix (strict check passed)").
Branch: `agentcraft/wren/t97-finalize-re-tts-report`, on top of local `main` (4dff764).

Evidence home: the audio artefacts are git-ignored, so they live in the t96 worktree project dir

```
P0 = /root/.agentcraft/goose/worktrees/workspace/wren-t96/shorts/projects/2026-12-01/008-blue-soldier-hunts
```

and a byte-identical copy was placed in the same relative path of this worktree (`wren-t97/...`) so
the strict check could be re-run here. The t96 worktree was not modified.

---

## 0. Bottom line

| item | result |
|---|---|
| timeline | **40.400 s exactly** (mix, mp4 and frames all agree) |
| digital-zero runs > 0.2 s | **none**; worst run **0.1488 s** (the dropped `c02` slot at 4.261–4.410) |
| concurrency `c02/c03`, `c09/c10`, `c13/c14` | **0.0 / 0.0 / 0.0 s** (was 1.165 / 0.470 / 0.300 s) |
| audible speech > −45 dBFS | **32.92 s (81.5 %)** — was 17.565 s (43.5 %) |
| mix level | **−18.29 dBFS RMS / −1.50 peak / −18.4 LUFS (TP −1.4)** vs reference −17.24 / −0.59 / −17.1 (TP −0.6) |
| `check.py --strict` | **EXIT=0**, `STEP ok check 40.4 s 32.3 MB 720x1280 audio=aac mbps=6.41 strict` |
| picture | 1212 frames from the t94 render, **0 hash matches** against 1212 reference frames |
| policy d1272 | **2 of 4 items match; 2 do not** — see §1 |

The applied audio is a large, measurable improvement and the strict gate passes. Four things differ
from the brief and need a decision from the lead/Root, not another render:

1. **`c09` was not dropped.** Only `c02` carries `"mute": true`; `c09` still speaks "so" (0.280 s)
   inside its 0.400 s slot.
2. **Script/subtitle text changed.** All 14 clause texts were rewritten to the full written script
   (`tmp/t96/apply_text.py`); subtitles went 11 → 24 cues and were re-sealed.
3. **All 14 VO stems were re-synthesised**, not just the affected clauses; every stem is now
   slot-exact.
4. **`check.py` gained new publish gates** (zero-run 0.2 s, RMS −22 dBFS, mix-duration ±0.05 s).

Also noted: t96's strict run rewrote `shorts/catalog.csv` to point at
`/root/.agentcraft/goose/worktrees/workspace/wren-t96/shorts/publish/...` (a worktree path). That
row is in the merged commit; this report does **not** republish and does not touch the catalog.

---

## 1. Policy confirmation (d1272)

Chosen policy: DROP duplicate VO clauses `c02` and `c09`, TRIM `c13` to its slot, **no**
script/subtitle text changes.

| policy item | applied? | evidence |
|---|---|---|
| DROP `c02` | **yes** | `clauses.json` has `"mute": true`; `vo/c02.wav` = 0.100 s of digital zeros, RMS/peak −180 dBFS; 0 % audible |
| DROP `c09` | **no** | `vo/c09.wav` = 0.400 s, audible 25.225–25.505 (0.280 s), RMS −22.73 dBFS, peak −4.84 dBFS — the duplicate "so" still plays |
| TRIM `c13` to slot | **yes** | 1.4527 s / 0.655 s speech → 0.400 s / 0.295 s speech, 10 ms linear fade at the cut |
| no script/subtitle text change | **no** | `tmp/t96/apply_text.py` rewrote all 14 texts; `subs/subs.srt` 11 → 24 cues; `seal.json` re-sealed `subs/subs.ass` and `subs/subs.srt` |

Note the two policy items that *are* met were implemented by **slot-fitting every clause**, not by
deleting clips from the timeline: `edit.jsonl` still has 14 clips (c02 is a 0.1 s silent clip), and
`edit.py` now trims each clip to its scene slot before delaying it onto the canvas. That is why the
overlaps disappear even where the duplicate word still exists.

---

## 2. Per-clause result (regenerated / kept / dropped)

All 14 stems re-synthesised on 2026-12-03 08:04–08:05 (Kokoro `am_michael`, 48 kHz mono 16-bit),
each exactly its slot length. **No stem is byte-identical to the pre-t96 file** (old files measured
from `/workspace/.../vo`, Dec 2).

| clause | action | old dur / speech (s) | new dur / speech (s) | words | new speech rate | bytes | sha256 |
|---|---|---|---|---|---|---|---|
| c01 | regen | 3.202 / 2.475 | 4.300 / 4.145 | 11 | 2.65 w/s | 412,844 | `0e43da6db176720c71ee28ff0688c2f5640fe808d0ef12eb733d0d18e5f6a5f2` |
| c02 | **dropped (mute)** | 1.9647 / 1.255 | 0.100 / 0.000 | — | — | 9,644 | `639dad0ac2923f5fe9e9ccfb99aa9b3084048e2e53317d1903e6e899a4f6296a` |
| c03 | regen | 2.5407 / 1.825 | 2.800 / 2.705 | 8 | 2.96 w/s | 268,844 | `725c6bc53942cd5ecabb8d5359e3ca5e25fea8af7cd9a92766fa222cbc97a751` |
| c04 | regen | 1.3887 / 0.695 | 0.900 / 0.760 | 2 | 2.63 w/s | 86,444 | `b4af7d6549573f4e615317b261a9ef071629bc8922866f5db5f1de3cdb45a648` |
| c05 | regen | 2.4767 / 1.750 | 3.300 / 3.160 | 10 | 3.16 w/s | 316,844 | `f6a49b4162f166fc12b808d9e54a2907b459dfce6ec271ce2c79641ddd30adc8` |
| c06 | regen | 1.9007 / 1.055 | 1.300 / 1.125 | 4 | 3.56 w/s | 124,844 | `f51c0ee03aa580fca3d1f688c3885ca1667af1b27fbfbcdec5164dd79eee0b6b` |
| c07 | regen | 3.0527 / 2.110 | 9.300 / 9.120 | 24 | 2.63 w/s | 892,844 | `e49f11266843f5b852855aa65580bd7861baaf05ee1aab9e47ffe2d1b7c48079` |
| c08 | regen | 2.5193 / 1.665 | 3.200 / 3.040 | 10 | 3.29 w/s | 307,244 | `b6da5fd409b1365beb291db733953892137dd720f15a59ca80c38ebb89d8b422` |
| c09 | **kept, slot-fitted** | 1.6447 / 0.870 | 0.400 / 0.280 | 1 | 3.57 w/s | 38,444 | `3bcd61565a95fc2f935cadbb9a482af66abf98d677f1259f05d948d86111d77b` |
| c10 | regen | 2.6687 / 1.850 | 2.300 / 2.185 | 9 | 4.12 w/s | 220,844 | `be505c75e139e78967d32d48f85e168473da9b7afbe79f9dc9dfb62ce6e781d2` |
| c11 | regen | 2.7113 / 1.940 | 3.000 / 2.860 | 10 | 3.50 w/s | 288,044 | `6dcb35a14aac2ad42fda621d187b5797ed1cf5e3a5d3920735ae4857c989bd4a` |
| c12 | regen | 2.2207 / 1.365 | 5.700 / 5.530 | 19 | 3.44 w/s | 547,244 | `64e755ab67c78ef90b97013f08cb7d142dd00e090c3c6c19001a8f7b5c7733c8` |
| c13 | **trimmed to slot** | 1.4527 / 0.655 | 0.400 / 0.295 | 1 | 3.39 w/s | 38,444 | `94509345d27c616d7bddefd2f34cdb7ec37f26287fac521e0dd092b046b1997a` |
| c14 | regen | 2.2207 / 1.415 | 3.400 / 3.250 | 11 | 3.38 w/s | 326,444 | `18e90ebb96e81c54881c016d6aa7b78f6739e7757c0390d9c3f22206b1c23098` |

Totals: old 31.964 s of file / 20.925 s of speech → new 40.400 s of file / 38.455 s of speech.
Speech rates land in 2.6–4.1 w/s for every clause: no clause is audibly time-stretched.
`speed: 1.55` is set on `c09` and `c13` only, and their durations were capped by the slot.

Paths (identical under `P0` and under this worktree):
`shorts/projects/2026-12-01/008-blue-soldier-hunts/vo/cNN.wav`

## 3. Mix / export artefacts

| artefact | path | bytes | sha256 |
|---|---|---|---|
| mix | `.../edit/mix.wav` | 3,878,478 | `c2f8d9781ce93027bbc0d481033c5d280c372f81877754312b8b789d00e5f5fb` |
| out MP4 | `.../out/008-blue-soldier-hunts.mp4` | 32,349,550 | `adbcee776d9390487fbc154acf761e606eb9ba903d80ad9d6e84957982477e2e` |

MP4: 720x1280 h264, 30/1 fps, **1212 frames, 40.400 s**, AAC 48 kHz mono 40.400 s, 6.41 Mbps.
Pre-t96 MP4 for comparison: 31,908,193 B, `9bef5469a960f2d87f1a6a4a6a3d22d7baeda936217d114f73196eae711b1491`.
Reference: `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`, 16,133,541 B,
`25da3f136ba5ccfd60414f03da43babdee8ac78124259ff3d94ea07f315f332b`, 1080x1920 vp9,
video 40.400 s / audio 40.449 s.

Mix construction was verified against the stems: mix ≈ clip × **+5.26 dB** with a **10 ms**
limiter look-ahead, per-clause fit residual 1.1e-2 (limiter only). No other source is in the mix.

---

## 4. Silence

Digital-zero analysis of `edit/mix.wav` (48 kHz, mono):

| | old | new |
|---|---|---|
| exact-zero total | 18.068 s (44.7 %) | **1.815 s (4.5 %)** |
| zero runs | 9,972 | 19,865 (mostly sub-ms samples inside speech) |
| longest zero run | **6.697 s** @15.308–22.005 | **0.1488 s** @4.261–4.410 |
| runs > 0.2 s | 8 | **0** |

The single worst zero run is the dropped `c02` slot (4.300–4.400) plus 39 ms of `c01` tail — the
policy's own 0.1 s hole, comfortably inside the 0.2 s gate.

At the −45 dBFS speech threshold the longest quiet span is **0.62 s @16.82–17.44** (a sentence pause
mid-`c07`). It is **not** digital silence: 31.5 % exact zeros, peak −40.6 dBFS, RMS −59.4 dBFS — a
low-level residue left by the limiter, not an audible hole. Next: 0.435 s @33.27 (11 % zeros,
peak −38.5 dBFS) and 0.335 s @14.685.

Audible coverage (> −45 dBFS, 5 ms frames): **32.92 s / 40.4 s = 81.5 %** (old 17.565 s = 43.5 %,
reference 39.84 s = 98.5 %). The remaining 7.5 s are the natural gaps between utterances plus the
c02 slot: the mix is still "VO over digital silence", while the reference carries a continuous
bed. That is a texture difference, not a defect the gates can see.

Every one of the nine holes the t95 audit listed is now filled:

| window | old mix (exact zeros) | new mix RMS / peak / zeros | reference RMS / peak |
|---|---|---|---|
| 2.757–4.305 | 100 % (2 edge samples) | −20.03 / −1.5 / 5.9 % | −18.39 / −1.21 |
| 6.496–7.205 | 100 % | −18.66 / −2.33 / 4.5 % | −13.19 / −1.08 |
| 15.308–22.005 | 100 % (1 edge sample) | −19.96 / −1.5 / 5.2 % | −17.56 / −1.01 |
| 24.074–25.205 | 100 % | −17.28 / −1.5 / 5.6 % | −16.11 / −1.03 |
| 30.166–30.905 | 100 % | −20.17 / −4.4 / 8.2 % | −19.91 / −4.97 |
| 32.676–36.605 | 100 % | −19.15 / −1.5 / 3.2 % | −18.50 / −1.10 |
| 38.776–40.400 | 100 % | −18.10 / −1.5 / 4.3 % | −20.86 / −1.93 |

## 5. Levels vs reference

| | old mix | new mix | reference |
|---|---|---|---|
| RMS | −24.96 dBFS | **−18.29 dBFS** | −17.24 dBFS |
| peak | −1.30 dBFS | −1.50 dBFS | −0.59 dBFS |
| integrated | −22.6 LUFS | **−18.4 LUFS** | −17.1 LUFS |
| LRA | 6.2 LU | **2.5 LU** | 2.9 LU |
| true peak | −1.3 dBFS | −1.4 dBFS | −0.6 dBFS |

The 7.7 dB gap to the reference is closed to **1.05 dB RMS / 1.3 LU**; dynamic range now matches the
reference (2.5 vs 2.9 LU) instead of being a mostly-silent canvas. Gain comes from
`story.audio.target_rms_dbfs = -18.0` / `true_peak_dbfs = -1.5` applied in `edit.py`
(`volume=` + `alimiter=level=disabled`).

## 6. Overlap (post-re-TTS)

Concurrent speech = intersection of the two clauses' audible intervals (> −45 dBFS), placed on the
mix timeline from `edit.jsonl`:

| pair | old spans → concurrent | new spans → concurrent | verdict |
|---|---|---|---|
| c02/c03 | 4.350–5.605 ∩ 4.440–6.265 = **1.165 s** | c02 silent; c03 4.415–7.120 | **gone** (dropped clause) |
| c09/c10 | 25.300–26.170 ∩ 25.700–27.550 = **0.470 s** | 25.225–25.505 ∩ 25.610–27.795 = **0.0 s** | **gone**, 105 ms margin |
| c13/c14 | 36.705–37.360 ∩ 37.060–38.475 = **0.300 s** | 36.610–36.905 ∩ 37.030–40.280 = **0.0 s** | **gone**, 125 ms margin |

Residual: `c09`'s word "so" is still spoken (0.280 s). It no longer collides with `c10`, so the
"two voices at once" defect is fixed, but the duplicate word survives in the soundtrack. If the
DROP policy is literal, `c09` needs `"mute": true` and one re-render of `vo/c09.wav` + `edit/mix.wav`
+ export — a ~1 min job, deliberately **not** done here.

---

## 7. Strict check evidence

Re-run in this worktree against the merged project (audio copied in, same bytes as t96):

```
$ /workspace/venv/bin/python shorts/scripts/check.py \
    --project shorts/projects/2026-12-01/008-blue-soldier-hunts --strict
STEP ok check 40.4 s 32.3 MB 720x1280 audio=aac mbps=6.41 strict
EXIT=0
```

Use the venv interpreter: `audio_fill()` swallows `ImportError`, so system `python3` (no numpy)
silently skips the audio gates and would report a false pass.

Gate coverage exercised: duration 40.400 within 39.8–41.0; 1212 frames == 40.4 × 30; bitrate
6.41 ≥ 4.0 Mbps; 720x1280 matches `publish.res`; mix 40.400 ± 0.05 s of story dur; max zero run
0.149 s ≤ 0.2 s; mix RMS −18.3 ≥ −22.0 dBFS; `guard.py` seal OK.

Side effects of the re-run, and how they were handled: `check.py` copies the MP4 to
`shorts/publish/2026-12-01/` (git-ignored) and rewrites the `008-blue-soldier-hunts` row of
`shorts/catalog.csv`. I restored `catalog.csv` with `git checkout --` afterwards, so the merged
catalog row is exactly as t96 left it. **No publish was performed for t97.**

## 8. Subtitles and picture

Subtitles (`subs/subs.srt`, `subs/subs.ass`, both sealed): **24 cues** (was 11), word-split every
1–2 s, first cue 0.100–3.010, last 38.615–40.380. Cue boundaries are derived from
`vo/words.json`, whose times are uniform within each slot, so the worst offset between a cue edge
and a word boundary is **0.10 s** (mean 0.05 s). Because every stem now fills its slot, captions are
no longer shown over dead air — the t95 finding ("caption continues over silence for cue 6 and 10")
is resolved.

The text itself is the full written script, e.g. cue 2 "single file.", cues 11–14 for `c07`, cues
20–22 for `c12`. This is the change flagged in §1/§0: the pre-t96 build spoke the truncated ASR
text ("he's inside this little slit aimed right", 7 words); the new build speaks the script.

Picture: unchanged from the accepted t94 render.

- `frames/` is a symlink to `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames`,
  1212 PNGs, `f_00000`…`f_01211`, mtimes 2026-12-02 00:58–01:01 (t94 render). No frames were
  rendered or copied by t96/t97.
- **No reference frame copied**: decoded all 1212 reference frames at 30 fps, scaled to 720x1280,
  hashed → **0 identical SHA-256 matches** with our 1212 frames.
- The export really is those frames: decoded MP4 frame 600 vs `f_00600.png` gives SSIM 0.983
  (AAC-free PNG vs H.264), i.e. encoder loss only.
- `look.json`, `scene/spec.json`, `reference.json` are byte-identical to the pre-t96 copies;
  `project.yaml` differs **only** in the 14 `text:` lines; renderer `raea`, `res: hd`,
  `duration: 40.4`, `runtime: reference` unchanged. No renderer, profile or res change.
- `check.py` **did** change: two new constants and `audio_fill()` (see §1 item 4). Existing
  thresholds (`MIN_MBPS`, gate drift, picture gate) untouched — the change only tightens.

## 9. Reproduce

```
# from wren-t97 worktree, with /workspace/venv/bin/python
python tmp/t97/measure.py  <project>            # per-stem duration/speech/sha/zero runs
python tmp/t97/mix.py      <new> <old> <ref>    # mix, levels, LUFS, overlap matrices
python tmp/t97/verify.py   <project>            # silence runs, speech total, cues, mp4 probes
python tmp/t97/verify2.py  <project> <ref>      # frame equity, frame counts, cue drift
python shorts/scripts/check.py --project <project> --strict
```

Raw outputs kept in `tmp/t97/{new_vo,old_vo,mix,verify,verify2}.json`.

## 10. Open items for the lead / Root

1. **`c09` duplicate word** still audible — decide literal DROP (mute + one-clause re-render) or
   accept the slot-fitted 0.28 s.
2. **Script text change** was made despite d1272. Accept (it restores the written script and fixes
   captions-over-silence) or revert to the truncated text (would re-open the caption defect and
   require a full re-TTS again).
3. **`catalog.csv`** in the merge points at a `wren-t96` worktree publish path; the real publish
   should re-point it when Root approves.
4. Optional texture gap: our mix is still VO-over-digital-silence (81.5 % audible vs 98.5 % for the
   reference). A room-tone/music bed is a separate, unscoped change.
