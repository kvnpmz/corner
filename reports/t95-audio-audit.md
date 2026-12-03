# t95 — Read-only audio audit: silent spans, duplicate VO, stretch vs re-TTS

Project: `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts`
Worktree: `/root/.agentcraft/goose/worktrees/workspace/wren-t95` (branch `agentcraft/wren/t95-read-only-audio-audit`)
Status: **audit only — nothing applied.** `edit/mix.wav`, `out/*.mp4`, `vo/*`, `subs/*` and all media were read, never written. Scratch artifacts live in the worktree under `tmp/t95/`.

Artifacts audited (SHA-256):

| file | sha256 |
|---|---|
| `edit/mix.wav` | `99c8e64772704440def348ab4a0df982492f9bea7002b93347aad06a67e76117` |
| `subs/subs.srt` | `78a756b958e9d2ace00d48b0a168dd42de982e9f7eef928cb8fcd2b2b52ba648` |
| `out/008-blue-soldier-hunts.mp4` | `9bef5469a960f2d87f1a6a4a6a3d22d7baeda936217d114f73196eae711b1491` |

Mix properties: 48 000 Hz, mono, PCM s16le, 40.400 s exactly, full-mix RMS −24.96 dBFS, peak −1.30 dBFS, integrated loudness **−22.6 LUFS** (measured with ffmpeg `ebur128`).
Reference audio (`/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`, decoded 48 kHz mono): 40.449 s, RMS −17.24 dBFS, integrated **−17.1 LUFS**, 99.5 % of 10 ms frames above −50 dBFS, longest sub-−50 dBFS run 0.1 s — i.e. the reference has continuous programme audio, our mix does not.

How the mix is built (code evidence, `shorts/scripts/edit.py`): a 40.4 s `anullsrc` bed + **one input per scene at its `story.json` start**, `amix normalize=0`, `alimiter=0.95`, `-t 40.4`. There is no music/SFX bus, no trimming to the scene slot, and no ducking. Every VO therefore plays its full file length from the clause start; when the file is shorter than the slot the remainder is digital silence, and when it is longer it overlaps the next clause.

---

## 1. Silent spans in the publish mix

`mix.wav` contains **18.068 s of exact digital silence (all samples == 0), 44.7 % of the film**. Sample-accurate zero runs ≥ 20 ms (9 runs; the remaining 0.337 s is sub-20 ms head/tail gaps inside clips):

| # | exact zero span (s) | dur | mix RMS / peak | ref RMS / peak, same span | owning clause(s) → shot |
|---|---|---|---|---|---|
| 1 | 2.757 – 4.305 | 1.548 | −240 / −240 dBFS | −18.39 / −1.21 | c01 tail + pre-roll to c02 cut (`two`) |
| 2 | 6.496 – 7.205 | 0.709 | −240 / −240 | −13.19 / −1.08 | c03 tail (`wide`) |
| 3 | 10.132 – 11.405 | 1.273 | −240 / −240 | −17.71 / −1.04 | c05 tail (`two`) |
| 4 | **15.308 – 22.005** | **6.697** | −240 / −240 | −17.56 / −1.01 | **c07 (`two`, 12.7–22.0)**; c07 speech ends 14.950, room tone to 15.308 |
| 5 | 24.074 – 25.205 | 1.131 | −240 / −240 | −16.11 / −1.03 | c08 tail (`two`) |
| 6 | 27.824 – 27.905 | 0.081 | −240 / −240 | — | c10→c11 cut |
| 7 | 30.166 – 30.905 | 0.739 | −240 / −240 | −19.91 / −4.97 | c11 tail (`two`) |
| 8 | **32.676 – 36.605** | **3.929** | −240 / −240 | −18.50 / −1.10 | **c12 (`track`, 30.9–36.6)**; c12 speech ends 32.320, room tone to 32.676 |
| 9 | 38.776 – 40.400 | 1.624 | −240 / −240 | −20.87 / −1.93 | c14 tail (`two`), film end |

Reported spans vs exact:

| reported | exact zero span containing it | difference | mix RMS | ref RMS | ref speech-active frames |
|---|---|---|---|---|---|
| 16.0 – 22.0 (6.0 s) | 15.308 – 22.005 (6.697 s) | starts 0.692 s earlier | −240 dBFS (peak −240) | **−17.36 dBFS**, peak −1.01 | 95.3 % |
| 33.1 – 36.6 (3.5 s) | 32.676 – 36.605 (3.929 s) | starts 0.424 s earlier | −240 dBFS (peak −240) | **−18.27 dBFS**, peak −1.10 | 97.4 % |

So the two reported holes are real but understated: **10.626 s** of exact digital silence, before counting the seven other gaps. Total silence is **18.068 s**, not 8.4 s. The brief's 8.4 s is explained by `40.4 − Σ(VO file durations) = 40.4 − 31.967 = 8.433 s`; that accounting ignores the 4.163 s of file-span overlap and the per-file head/tail padding, so it is not the silence that ships.

In the shipped MP4 the same spans measure RMS −240 (16–22) and −240 (33.1–36.6) in the mix, and −128.5 dBFS after AAC (codec noise floor), i.e. perceptually silent.

"Reference" above and below means the decoded audio of the reference video `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4` (48 kHz mono), not the VO stems. For scale, the VO stems measure −25.47 … −22.63 dBFS full-file RMS and the mix runs them at unity, so the comparison is like-for-like programme audio: reference ≈ −17.2 dBFS RMS against our −24.96 dBFS, a 7.7 dB gap plus 18 s of gate.

Speaker ownership: hole #4 belongs entirely to **c07** (`shot: two`, ref 12.7–22.0, text "he's inside this little slit aimed right", only 7 words). Hole #8 belongs entirely to **c12** (`shot: track`, ref 30.9–36.6, text "that slit only looks so it", only 6 words). Both are long picture holds with a short ASR fragment attached, so the audio simply stops ~2 s into a 9.3 s / 5.7 s shot.

---

## 2. Overlapping VO pairs

Overlap definition: scene start + full VO file duration. Measured on the actual signals: "audible" = above −45 dBFS (5 ms frames), "concurrent speech" = intersection of the two audible intervals.

| pair | file / text A | file / text B | file spans | file overlap | concurrent speech | mix RMS in file overlap | ref RMS same interval |
|---|---|---|---|---|---|---|---|
| c02 / c03 | `vo/c02.wav` "the enemy's inside" (dur 1.965) | `vo/c03.wav` "the enemy's inside way in down" (dur 2.541) | 4.300–6.265 / 4.400–6.941 | 4.400–6.265 = **1.865 s** | **4.440–5.610 = 1.170 s** | −20.04 dBFS (peak −3.97) | −16.39 |
| c09 / c10 | `vo/c09.wav` "you get in when" (dur 1.645) | `vo/c10.wav` "you get in when the only way in is a" (dur 2.669) | 25.200–26.845 / 25.600–28.269 | 25.600–26.845 = **1.245 s** | **25.700–26.170 = 0.470 s** | −19.89 dBFS (peak −2.78) | −16.09 |
| c13 / c14 | `vo/c13.wav` "right in" (dur 1.453) | `vo/c14.wav` "so he dies the steps a" (dur 2.221) | 36.600–38.053 / 37.000–39.221 | 37.000–38.053 = **1.053 s** | **37.060–37.360 = 0.300 s** | −19.92 dBFS (peak −3.34) | −16.33 |

Total file-span overlap 4.163 s; total audible double-speech 1.94 s. During these intervals the mix RMS rises to ≈−20 dBFS against a ≈−25 dBFS VO-only bed — audible gain pumping / flam, and the limiter is approached but not engaged (peak −2.78 max).

Duplicate-content check (text + signal):

- **c02 ⊂ c03**: c03's first three words are byte-for-byte c02's text ("the enemy's inside"). They are two separate TTS takes (waveform NCC same-start 0.346), but the envelope correlation is 0.523 — same words, different take, spoken simultaneously for 1.17 s.
- **c09 ⊂ c10**: c10 begins with c09's four words ("you get in when"); separate takes (waveform NCC 0.144, envelope 0.259), simultaneous for 0.47 s.
- **c13 / c14**: **not a duplicate text pair.** c13 is "right in" (a 0.4 s whip-pan slot), c14 is "so he dies the steps a". They overlap only because c13's 0.66 s of audible speech runs 0.30 s into c14's onset. (Envelope NCC 0.375.) c13's "right" does repeat c07's final word, 14.6 s earlier, which is an ASR fragment artefact rather than an in-place duplicate. Worth correcting the brief's assumption; the defect is overlap, not duplication.
- c14 vs c12 (both 2.221 s, suspicious): different PCM (`pcm_equal=false`), waveform NCC 0.090, envelope NCC 0.600 — similar prosody, different text, not a copy.

Cause: `edit.py` never trims/clamps a VO to its scene slot. The three short slots (0.1 s, 0.4 s, 0.4 s) are deliberate whip/detail cuts, but the VO files were generated for the full phrase (1.965 / 1.645 / 1.453 s). `subs.py` already drops these three cues (they would be < 0.5 s), so the voice is the only element that ignores the cut.

Other overruns exist but are padding-only, not speech: c04 file tail 0.489 s into c05's slot, c06 0.601 s into c07's slot, c10 0.369 s into c11's slot (all trailing room tone below the speech threshold; no concurrent speech).

---

## 3. Available VO sources and per-clause mapping

All VO was generated by `shorts/scripts/vo.py` with **Kokoro** (`/workspace/voices/kokoro-v1.0.int8.onnx` + `voices-v1.0.bin`), voice `am_michael`, speed 1.0, lang `en-us`, native 24 kHz, ffmpeg-resampled to 48 kHz mono with `apad=pad_dur=0.45`.

Files: `vo/c01.wav` … `vo/c14.wav` (one per clause, 48 kHz mono s16le); `vo/vo.json` (per-clause `{file, dur, words}`); `vo/words.json` (absolute, slot-remapped word timings + flat word list); `clauses.json` (id, text, scene, visual prompt, ref bounds); `story.json` (scene `start/dur` used by `edit.py`); `subs/subs.srt|ass`; `edit.jsonl` (per-clip manifest).

Measured inventory and mapping (`active` = above −45 dBFS; all durations s):

| clause | shot | slot (start–end) | vo file | wav dur | audible in file | placed audible | speech rate | subtitle cue |
|---|---|---|---|---|---|---|---|---|
| c01 | two | 0.0–4.3 | `vo/c01.wav` | 3.202 | 0.130–2.610 | 0.130–2.610 | 3.2 w/s | #1 0.100–4.280 |
| c02 | two | 4.3–4.4 | `vo/c02.wav` | 1.965 | 0.050–1.310 | 4.350–5.610 | 2.4 w/s | dropped (<0.5 s) |
| c03 | wide | 4.4–7.2 | `vo/c03.wav` | 2.541 | 0.040–1.870 | 4.440–6.270 | 3.3 w/s | #2 4.500–7.180 |
| c04 | two | 7.2–8.1 | `vo/c04.wav` | 1.389 | 0.040–0.740 | 7.240–7.940 | 2.9 w/s | #3 7.300–8.080 |
| c05 | two | 8.1–11.4 | `vo/c05.wav` | 2.477 | 0.060–1.800 | 8.160–9.900 | 4.6 w/s | #4 8.200–11.380 |
| c06 | two | 11.4–12.7 | `vo/c06.wav` | 1.901 | 0.130–1.190 | 11.530–12.590 | 2.8 w/s | #5 11.500–12.680 |
| c07 | two | 12.7–22.0 | `vo/c07.wav` | 3.053 | 0.130–2.250 | 12.830–14.950 | 3.3 w/s | #6 12.800–21.980 |
| c08 | two | 22.0–25.2 | `vo/c08.wav` | 2.519 | 0.040–1.710 | 22.040–23.710 | 3.6 w/s | #7 22.100–25.180 |
| c09 | two | 25.2–25.6 | `vo/c09.wav` | 1.645 | 0.100–0.970 | 25.300–26.170 | 4.6 w/s | dropped (<0.5 s) |
| c10 | two | 25.6–27.9 | `vo/c10.wav` | 2.669 | 0.100–1.950 | 25.700–27.550 | 5.4 w/s | #8 25.700–27.644 |
| c11 | two | 27.9–30.9 | `vo/c11.wav` | 2.711 | 0.060–1.940 | 27.960–29.840 | 3.7 w/s | #9 28.000–30.880 |
| c12 | track | 30.9–36.6 | `vo/c12.wav` | 2.221 | 0.060–1.420 | 30.960–32.320 | 4.4 w/s | #10 31.000–36.580 |
| c13 | two | 36.6–37.0 | `vo/c13.wav` | 1.453 | 0.100–0.760 | 36.700–37.360 | 3.0 w/s | dropped (<0.5 s) |
| c14 | two | 37.0–40.4 | `vo/c14.wav` | 2.221 | 0.060–1.470 | 37.060–38.470 | 4.1 w/s | #11 37.100–40.380 |

Totals: **31.967 s of wav files but only 20.890 s of audible speech** (51.7 % of 40.4 s); 11.077 s of the wav data is head/tail padding/room tone. Per-file padding is roughly 0.05–0.14 s leading and 0.59–0.88 s trailing, which is why the mix's silence starts earlier than the file end and why "file duration" must not be used as the speech budget.

Word timings: `words.json` stores one absolute word list per clause, already remapped linearly onto the clause's `ref_t0..ref_t1` (see `vo.py` lines 85–98). This is why the timings do **not** describe the audio:

- c07: words span 12.700–22.001, audio speaks 12.830–14.950 (7 words over 9.3 s of timeline).
- c12: words span 30.900–36.601, audio speaks 30.960–32.320.
- c02: 3 words compressed into 4.300–4.400 (100 ms), audio actually runs to 5.610.
- c13: 2 words in 36.600–37.000, audio runs to 37.360.

The consequence is visible in the delivered subtitles: cue #6 is displayed 12.800–21.980 ("he's inside this little / slit aimed right") and cue #10 31.000–36.580 ("that slit only looks so / it") while the audio is silent for most of both windows. Captions continue over dead air — a second publishable defect beyond the silence itself.

---

## 4. Options (prepared, not applied)

### 4a. Stretch-retime

Tooling actually available (checked, no installs):

- `ffmpeg` 6.1.6 with the built-in **`atempo`** filter (WSOLA, pitch-preserving), `atrim`, `apad`, `silenceremove`, `aresample`; `libsoxr` is linked but is a resampler, not a stretcher.
- **No `rubberband`** (neither ffmpeg filter nor binary), **no `sox`**, no TTS binary on PATH (`espeak`/`piper`/`flite` absent; `piper` exists only inside `/workspace/venv/bin`). `atempo` accepts 0.5–100 per stage, so factors below 0.5 must be chained (two or three stages). Chained atempo compounds WSOLA artefacts and adds a few ms per stage (measured 0.03–0.10 s shortfall, corrected with `apad`).

Definition: to lengthen by factor *x*, use `atempo=1/x`. All commands below were dry-run in `tmp/t95/stretch/`, output durations measured; the live project was not touched.

**A1 — stretch only the two big holes, whole file, keeping the existing mix layout** (start-anchored; timeline stays 40.4 s):

```bash
P=/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts
mkdir -p retime
# c07: 3.053 -> 9.300 s (x3.047), atempo chain 0.5*0.65656
ffmpeg -y -i "$P/vo/c07.wav" \
  -af "atempo=0.5,atempo=0.65656,apad=whole_dur=9.3,atrim=0:9.3" \
  -ar 48000 -ac 1 retime/c07.wav
# c12: 2.221 -> 5.700 s (x2.566), atempo chain 0.5*0.77930
ffmpeg -y -i "$P/vo/c12.wav" \
  -af "atempo=0.5,atempo=0.77930,apad=whole_dur=5.7,atrim=0:5.7" \
  -ar 48000 -ac 1 retime/c12.wav
```

Measured: whole-file atempo gives 9.172 s and 5.598 s before padding; `apad/atrim` yields exactly 9.300 / 5.700 s. Because the trailing pad inside the wav is stretched too and remains silence, speech still stops early: c07 speech ends around 19.56 s (2.44 s of silence left before 22.0), c12 around 34.54 s (2.06 s left). Digital silence drops 18.068 → ≈11.9 s; overlap intervals are unchanged. Speech rate becomes 1.08 w/s (c07) and 1.72 w/s (c12) vs 3.3/4.4 now. Timeline: **40.4 s unchanged** (checked into the fixed anullsrc canvas; `export.py` also hard-cuts at `-t 40.4`).

**A2 — trim to audible speech first, then stretch to fill the slot exactly** (removes the holes but maximises the stretch):

```bash
# c07 active 0.130-2.250 (2.120 s) -> 9.300 s (x4.387): 0.5*0.5*0.91182
ffmpeg -y -i "$P/vo/c07.wav" \
  -af "atrim=0.130:2.250,asetpts=PTS-STARTPTS,atempo=0.5,atempo=0.5,atempo=0.91182,apad=whole_dur=9.3,atrim=0:9.3" \
  -ar 48000 -ac 1 retime/c07_fill.wav
# c12 active 0.060-1.420 (1.360 s) -> 5.700 s (x4.191): 0.5*0.5*0.95438
ffmpeg -y -i "$P/vo/c12.wav" \
  -af "atrim=0.060:1.420,asetpts=PTS-STARTPTS,atempo=0.5,atempo=0.5,atempo=0.95438,apad=whole_dur=5.7,atrim=0:5.7" \
  -ar 48000 -ac 1 retime/c12_fill.wav
```

Measured exact 9.300 / 5.700 s. After replacing only those two clips, exact digital silence is **7.44 s** (remaining gaps #1,2,3,5,6,7,9), overlaps unchanged. c07 is 7 words in 9.3 s (**0.75 w/s**), c12 6 words in 5.7 s (**1.05 w/s**) — a ~4.4× drawl; at these factors atempo produces audible smearing/phasiness and swallowed consonants, and sentence prosody is destroyed.

**A3 — fill every slot (zero digital silence)**: per-clause factor `slot / audible` and its atempo:

| clause | audible (s) | slot (s) | length factor | atempo | verdict |
|---|---|---|---|---|---|
| c01 | 2.480 | 4.3 | 1.734 | 0.577 | noticeable drawl |
| c02 | 1.260 | 0.1 | 0.079 | 12.600 | impossible — must drop/truncate |
| c03 | 1.830 | 2.8 | 1.530 | 0.654 | noticeable |
| c04 | 0.700 | 0.9 | 1.286 | 0.778 | acceptable-ish |
| c05 | 1.740 | 3.3 | 1.897 | 0.527 | bad |
| c06 | 1.060 | 1.3 | 1.226 | 0.815 | acceptable-ish |
| c07 | 2.120 | 9.3 | 4.387 | 0.228 | severe (3-stage) |
| c08 | 1.670 | 3.2 | 1.916 | 0.522 | bad |
| c09 | 0.870 | 0.4 | 0.460 | 2.175 | must drop/truncate |
| c10 | 1.850 | 2.3 | 1.243 | 0.804 | acceptable-ish |
| c11 | 1.880 | 3.0 | 1.596 | 0.627 | bad |
| c12 | 1.360 | 5.7 | 4.191 | 0.239 | severe (3-stage) |
| c13 | 0.660 | 0.4 | 0.606 | 1.650 | must drop/truncate |
| c14 | 1.410 | 3.4 | 2.411 | 0.415 | severe |

Generic command shape:

```bash
ffmpeg -y -i "vo/cXX.wav" \
  -af "atrim=<a>:<b>,asetpts=PTS-STARTPTS,atempo=<r1>[,atempo=<r2>[,atempo=<r3>]],apad=whole_dur=<slot>,atrim=0:<slot>" \
  -ar 48000 -ac 1 retime/cXX.wav
```

Timeline is still 40.4 s if each stretched clip is placed at the slot start and truncated to the slot. This option is not viable: seven clauses need ≈1.6× or more (c01 1.73, c05 1.90, c07 4.39, c08 1.92, c11 1.60, c12 4.19, c14 2.41), two of them need >4×, and three cannot be stretched down at all (c02, c09, c13); word timings in `words.json`/`subs.srt` would no longer correspond to the audio at any granularity.

### 4b. Re-TTS (existing engine, no network, no installs)

Engine present and working in the project's venv (system `python3` does **not** have it):

- `/workspace/venv/bin/python`, `kokoro-onnx 0.4.7`, `onnxruntime 1.32.0`
- model `/workspace/voices/kokoro-v1.0.int8.onnx`, voices `/workspace/voices/voices-v1.0.bin`
- **54 voices available**, including `am_michael` (the project voice), plus `am_adam`, `am_eric`, `am_liam`, `am_onyx`, `af_heart`, `af_sarah`, …; native 24 kHz, speed 1.0, lang `en-us`.
- Alternate local engine, not the pipeline voice: `piper-tts 1.8.0` in the same venv with `/workspace/voices/en_US-lessac-medium.onnx`; usable offline but would change timbre, so Kokoro `am_michael` is the right choice.

Measured cost (this machine, CPU, cold model load excluded): model load 0.58 s; "he's inside this little slit aimed right" → 2.603 s audio in 1.49 s (**RTF 0.57**); "the enemy's inside" → 1.515 s in 1.19 s (**RTF 0.79**). Full-film re-TTS of ~35 s of speech ≈ **25–35 s wall clock**, per clause ≈ 0.3–7 s. No network, no monetary cost, few MB of new wav data.

Word budget to make narration continuous at ~2.7 words/s (conservative lower bound: current 78 words / 111 target). §6.2 supersedes this with per-clause ranges and the exact rewrite/keep/drop list.

| clause | slot | current words | target words | delta |
|---|---|---|---|---|
| c01 | 4.3 | 8 | 12 | +4 |
| c02 | 0.1 | 3 | 0 | −3 (drop; duplicate of c03) |
| c03 | 2.8 | 6 | 8 | +2 |
| c04 | 0.9 | 2 | 2 | 0 |
| c05 | 3.3 | 8 | 9 | +1 |
| c06 | 1.3 | 3 | 3 | 0 (keep) |
| c07 | 9.3 | 7 | 25 | **+18** |
| c08 | 3.2 | 6 | 9 | +3 |
| c09 | 0.4 | 4 | 0 | −4 (drop; duplicate of c10) |
| c10 | 2.3 | 10 | 10 | 0 (keep) |
| c11 | 3.0 | 7 | 8 | +1 |
| c12 | 5.7 | 6 | 15 | **+9** |
| c13 | 0.4 | 2 | 1 | −1 (trim/drop) |
| c14 | 3.4 | 6 | 9 | +3 |

This is a **script/content change and needs sign-off** (it changes what is said in c07/c12 etc.). Preparation commands, run only on a scratch copy so the live project is untouched:

```bash
P=/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts
W=/root/.agentcraft/goose/worktrees/workspace/wren-t95/tmp/t95/reproject
rsync -a --exclude frames --exclude frames_raea --exclude out --exclude edit \
      --exclude preview --exclude pilot "$P/" "$W/"
mkdir -p "$W/frames" && cp "$P/frames/frames.json" "$W/frames/"   # edit.py only checks existence

# edit "$W/clauses.json" text only (keep id/scene/ref_t0/ref_t1; keep every new VO shorter than its slot)
/workspace/venv/bin/python /workspace/shorts/scripts/vo.py   --project "$W"   # ~25-35 s; rewrites vo/, vo.json, words.json
/workspace/venv/bin/python /workspace/shorts/scripts/subs.py --project "$W"   # rewrites subs.srt/.ass
/workspace/venv/bin/python /workspace/shorts/scripts/edit.py --project "$W"   # rewrites edit/mix.wav + edit.jsonl
# verify: ffprobe mix duration == 40.400; silencedetect shows no gaps > 0.6 s; overlap probe == 0
ffmpeg -hide_banner -i "$W/edit/mix.wav" -af silencedetect=noise=-60dB:d=0.6 -f null -
```

Notes/risks:

- `vo.py` overwrites `vo/*.wav`, `vo/vo.json`, `vo/words.json`; `edit.py` overwrites `edit/mix.wav`. That is why the scratch copy is mandatory before approval.
- Same voice/speed/lang gives the same timbre; the project's pipeline is text-driven and deterministic per text. Individual takes differ only where the text changes.
- `vo.py` adds `apad=pad_dur=0.45` to every clip; the padded trailing/leading silence must be counted when fitting slots (currently it causes the early silence starts).
- `subs.py` remaps words onto `ref_t0..ref_t1` and clamps to scene end. Scene windows stay fixed; the number of cues and their text change with the longer script. No cue can escape its scene.
- Because the mix canvas and every scene start are unchanged, **duration stays 40.4 s** and picture timing is untouched.
- Do not let any new VO outrun its slot: c02/c09/c13 must be trimmed or dropped; every longer clause should be verified `new_vo_dur <= slot` (or at most slot + 0.1 s of tail) before mixing, otherwise the duplicate-overlap defect returns.
- If the script is frozen, the same engine can re-render the *same* words at `speed=0.8` (c07 2.603 s → 3.25 s), which is far short of 9.3 s; re-TTS with speed alone cannot fill the holes without repeated/extra words.

### 4c. Accept as-is

What would ship (current `out/008-blue-soldier-hunts.mp4`, already encoded from this mix):

- 40.405 s, 1212 frames, H.264 720×1280 + AAC 192 kbps; audio 40.400 s, 48 kHz mono.
- **18.068 s of exact digital silence (44.7 %)**, including **6.697 s at 15.308–22.005** (c07) and **3.929 s at 32.676–36.605** (c12), plus 7 smaller gaps of 0.08–1.62 s.
- **4.163 s of overlapping VO file time / 1.94 s of concurrent speech** in c02+c03, c09+c10, c13+c14, at ≈−20 dBFS (louder than the ≈−25 dBFS single-voice bed), i.e. audible double-tracking/pumping at 4.4–5.6 s, 25.7–26.2 s and 37.06–37.36 s.
- No music, ambience or SFX: `edit.py` mixes only the VO stems, despite `STORY.md` listing a "sound hit" per beat.
- Integrated loudness **−22.6 LUFS** vs reference **−17.1 LUFS** (5.5 LU quieter), RMS −24.96 vs −17.24 dBFS.
- Captions #6 (12.800–21.980) and #10 (31.000–36.580) display over dead air because `words.json` is slot-remapped, not audio-aligned; three clauses (c02/c09/c13) have no cue at all.

This is acceptable only as an internal draft/animatic. It does not match the reference's continuous narration and would read as a broken soundtrack on publish.

---

## 5. Recommendation

**Recommended: re-TTS with an expanded script (option 4b), plus dropping/trimming the three short-slot fragments (c02, c09, c13). Do not use stretch-retime as the primary fix.**

Why:

1. The problem is missing speech content, not tempo. There are only **20.89 s of audible speech for a 40.4 s film** (51.7 %); the reference is ~95–97 % speech-active with a continuous bed and no gap longer than 0.1 s below −50 dBFS. Stretching cannot invent the ~13 s of missing words; it only slows the existing 20.89 s. Even the aggressive A2 variant (stretch c07/c12 to fill their slots) still leaves 7.44 s of digital silence; the only variant that removes all of it (A3) needs 4.4×/4.2× drawl on the two long holes and 1.6–2.4× on five more clauses, and cannot handle three short slots at all.
2. Stretch factors needed for the two real holes are **4.4×** (c07) and **4.2×** (c12) if the slot is to be filled with speech, or 3.05×/2.57× if only the file is stretched (leaving 2.4/2.1 s of silence). At those factors atempo is audibly destroyed, word timing is meaningless, and the two clauses still do not reach the cut. It also leaves all seven smaller gaps untouched.
3. Re-TTS is local, free, fast (~25–35 s), uses the existing `am_michael` voice and the existing `vo.py → subs.py → edit.py` pipeline, and can be staged on a scratch copy with no risk to the accepted picture. Adding roughly 30–55 words net (mostly c07 +18–23, c12 +9–18, c01 +4–5, c08 +3–5, c14 +3–8; §6.2 gives the per-clause ranges), dropping 7 duplicate/fragment words (c02/c09/c13) and keeping c04/c06/c10 verbatim would make narration continuous and eliminate the overlaps by construction.
4. The alternative minimal-risk subset, if a full script rewrite is too large a change: re-TTS only **c07 and c12** with expanded text (the two large holes), drop **c02 and c09** (exact textual duplicates of c03/c10) and trim **c13** to its 0.4 s slot. That removes 10.6 s of the 18.1 s silence and all 1.94 s of concurrent speech while keeping 10 of 14 lines verbatim (only c07 and c12 are rewritten; c13 keeps its words but is trimmed). The remaining sub-1.6 s gaps then read as deliberate pauses and can optionally be covered by a music/SFX bed (out of scope here).

Tradeoffs of the recommendation:

- Narration wording changes (content sign-off needed); more words ⇒ more subtitle cues inside the same scene windows; voice stays the same but the performance is new.
- Requires re-running `vo.py`, `subs.py`, `edit.py` and re-encoding; picture need not be re-rendered because scene starts/duration do not change.
- Scratch-copy workflow is required because those scripts overwrite `vo/`, `subs/`, `edit/mix.wav` in place.

Tradeoffs of the alternatives:

- **Stretch (A1/A2)**: no script change, same voice, keeps 40.4 s; but recovers at most ~10.6 s of the 18.1 s in the best case, leaves 7.4 s of digital silence, slows c07 to 0.75 w/s / c12 to 1.05 w/s, and makes word/subtitle timing fictional. Only defensible as a stopgap for a private screening if narration text is legally frozen.
- **Accept as-is (C)**: zero work, picture already rendered; ships 18.1 s of silence, 1.94 s of double speech, −22.6 LUFS, captions over silence, no bed. Not publishable against the reference.

### Duration and subtitle flags

- **Declared duration 40.4 s** (`project.yaml`, `story.json`, `min_dur 39.8`, `max_dur 41.0`) is preserved by every option described here: the mix is rendered into a fixed 40.4 s `anullsrc` canvas and `export.py` hard-cuts `-t 40.4`. Nothing above changes scene starts or the picture (1212 frames @ 30 fps).
- The only way these options could change duration is if someone lets the mix canvas grow (removing the fixed 40.4 s `anullsrc` / `-t 40.4`) or edits `story.json` scene starts. That would desync the 1212-frame render and break the declared duration; do not do it without a re-render and an explicit re-declaration.
- **Subtitle timing**: `subs.py` derives cues from `words.json` and clamps each cue to `scene.start + scene.dur − 0.02`, so cue windows can never leave their scene. Re-TTS keeps the same scene windows, but cue count/text change (more words). Stretch **does not** rewrite `words.json`, so captions would keep their current slot-remapped timings while the audio is stretched underneath them — another reason not to ship stretch. Any audio fix should be followed by `subs.py` and a caption spot-check at 15–22 s and 33–36.6 s.

---

## 6. Re-TTS handoff spec (Root has chosen re-TTS; Marlow owns the implementation task)

This section is still **read-only preparation** — no audio was changed in t95. It fixes the exact clause list, engine/voice inventory and acceptance checks for the follow-up implementation task.

### 6.1 Local engines and voices (no network, no installs)

| engine | where | voices available | status |
|---|---|---|---|
| **Kokoro (kokoro-onnx 0.4.7)** | `/workspace/venv/bin/python`; model `/workspace/voices/kokoro-v1.0.int8.onnx`; voices `/workspace/voices/voices-v1.0.bin` | **54**, all local (list below) | **the pipeline engine; project voice `am_michael`** |
| Piper (piper-tts 1.8.0) | `/workspace/venv/bin/piper`; `/workspace/voices/en_US-lessac-medium.onnx` | 1 (`en_US-lessac-medium`) | offline fallback only — different timbre, would break continuity |

Kokoro voice IDs present locally (`am_michael` is the project voice; all are usable offline):

```
af_alloy, af_aoede, af_bella, af_heart, af_jessica, af_kore, af_nicole, af_nova,
af_river, af_sarah, af_sky, am_adam, am_echo, am_eric, am_fenrir, am_liam,
am_michael, am_onyx, am_puck, am_santa, bf_alice, bf_emma, bf_isabella, bf_lily,
bm_daniel, bm_fable, bm_george, bm_lewis, ef_dora, em_alex, em_santa, ff_siwis,
hf_alpha, hf_beta, hm_omega, hm_psi, if_sara, im_nicola, jf_alpha,
jf_gongitsune, jf_nezumi, jf_tebukuro, jm_kumo, pf_dora, pm_alex, pm_santa,
zf_xiaobei, zf_xiaoni, zf_xiaoxiao, zf_xiaoyi, zm_yunjian, zm_yunxi, zm_yunxia,
zm_yunyang
```

Recommended generation settings (unchanged from the project): engine Kokoro, voice `am_michael`, speed 1.0, lang `en-us`; native 24 kHz resampled to 48 kHz mono by `vo.py`.

### 6.2 Exact clause list and required action

Targets are derived from the measured slots and the current audible durations; "words low" = `slot × 2.7`, "words prop" = `current_words × target_dur / active_dur`. Use the range as a drafting budget, then verify the synthesized duration — do not exceed the slot (max `slot + 0.05 s` before trimming).

| clause | current text (kept or changed as stated) | slot | audible | action | target dur | words now → target |
|---|---|---|---|---|---|---|
| c01 | "everyone goes down into a bunker like this" | 4.3 | 2.48 | **rewrite/expand** | 4.15 | 8 → 11–13 |
| c02 | "the enemy's inside" | 0.1 | 1.26 | **drop** (textual duplicate of c03; slot is a whip cut) | — | 3 → 0 |
| c03 | "the enemy's inside way in down" | 2.8 | 1.83 | **rewrite/expand** | 2.65 | 6 → 7–9 |
| c04 | "the steps" | 0.9 | 0.70 | **keep verbatim** (fits) | 0.75 | 2 → 2 |
| c05 | "so you creep down rifle on the door" | 3.3 | 1.74 | **rewrite/expand** | 3.15 | 8 → 9–14 |
| c06 | "inside the door" | 1.3 | 1.06 | **keep verbatim** (0.09 s short; acceptable pause) | 1.15 | 3 → 3 |
| c07 | "he's inside this little slit aimed right" | 9.3 | 2.12 | **rewrite/expand (biggest hole)** | 9.15 | 7 → 25–30 |
| c08 | "two metres of concrete he can" | 3.2 | 1.67 | **rewrite/expand** | 3.05 | 6 → 8–11 |
| c09 | "you get in when" | 0.4 | 0.87 | **drop** (textual duplicate of c10; slot is a whip cut) | — | 4 → 0 |
| c10 | "you get in when the only way in is a" | 2.3 | 1.85 | **keep verbatim** (fits; already 5.4 w/s) | 2.15 | 10 → 10 |
| c11 | "you don't take the steps climb onto" | 3.0 | 1.88 | **rewrite/expand** | 2.85 | 7 → 8–11 |
| c12 | "that slit only looks so it" | 5.7 | 1.36 | **rewrite/expand (biggest hole)** | 5.55 | 6 → 15–24 |
| c13 | "right in" | 0.4 | 0.66 | **trim to 0.4 s or drop** (0.3 s overlaps c14) | ≤0.40 | 2 → 1–2 |
| c14 | "so he dies the steps a" | 3.4 | 1.41 | **rewrite/expand** | 3.25 | 6 → 9–14 |

Net: **8 clauses rewritten** (c01, c03, c05, c07, c08, c11, c12, c14), **3 kept verbatim** (c04, c06, c10), **2 dropped** (c02, c09), **c13 trimmed or dropped**. If a smaller change is preferred, the minimum subset is c07 + c12 only (removes 10.6 s of the 18.1 s silence); the full set removes essentially all dead air and matches the reference's continuous narration. Wording is a content decision and must be signed off before `vo.py` runs; keep each new line semantically a superset of the old one.

### 6.3 Implementation commands (scratch copy; live project untouched until approved)

```bash
P=/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts
W=/root/.agentcraft/goose/worktrees/workspace/wren-t95/tmp/t95/reproject
rsync -a --exclude frames --exclude frames_raea --exclude out --exclude edit \
      --exclude preview --exclude pilot "$P/" "$W/"
mkdir -p "$W/frames" && cp "$P/frames/frames.json" "$W/frames/"

# 1. edit "$W/clauses.json": text only; keep id/scene/ref_t0/ref_t1; drop c02/c09 entries,
#    shorten c13, expand the 8 listed clauses. Do not touch ref bounds or scene order.
# 2. synthesize (writes vo/, vo.json, words.json)
/workspace/venv/bin/python /workspace/shorts/scripts/vo.py --project "$W"
# 3. subtitles (writes subs/subs.srt/.ass; cues clamped to scene bounds)
/workspace/venv/bin/python /workspace/shorts/scripts/subs.py --project "$W"
# 4. mix (writes edit/mix.wav, edit.jsonl; canvas stays 40.4 s)
/workspace/venv/bin/python /workspace/shorts/scripts/edit.py --project "$W"
```

Acceptance checks for the follow-up task (all read-only until Root approves a merge):

```bash
# exact duration must stay 40.400
ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/edit/mix.wav"
# no dead air: no silence run >= 0.6 s
ffmpeg -hide_banner -i "$W/edit/mix.wav" -af silencedetect=noise=-60dB:d=0.6 -f null -
# no concurrent speech: verify each new vo duration <= its slot, and probe the three old pairs
# (c02/c03, c09/c10, c13/c14 must no longer both be present / both audible)
# loudness: aim for the reference's -17.1 LUFS (mix is -22.6 now); measure first
ffmpeg -hide_banner -nostats -i "$W/edit/mix.wav" -af ebur128=peak=true -f null -
# if normalising, keep true peak <= -1.5 dBTP, e.g. loudnorm=I=-17:TP=-1.5:LRA=7 (audio only)
# subtitle spot-check: no cue may start/end outside its scene; re-check 15-22 s and 33-36.6 s windows
```

Do not run these against `/workspace/shorts/projects/...` directly: `vo.py`, `subs.py`, `edit.py` overwrite `vo/`, `subs/` and `edit/mix.wav` in place. Nothing in t95 has been applied; the live mix, MP4, VO, subs and all media remain at the hashes in the header.

---

## Appendix A — `vo/words.json` timings used for subtitles (absolute seconds, slot-remapped)

These are the timings `subs.py` consumes. They are remapped onto each clause's `ref_t0..ref_t1`, not measured from the wav (compare with the "audible in file" column in §3):

```
c01 everyone[0.000-0.983] goes[0.983-1.475] down[1.475-1.966] into[1.966-2.458] a[2.458-2.580] bunker[2.580-3.317] like[3.317-3.808] this[3.808-4.300]
c02 the[4.300-4.319] enemy's[4.319-4.363] inside[4.363-4.400]
c03 the[4.400-4.736] enemy's[4.736-5.520] inside[5.520-6.192] way[6.192-6.528] in[6.528-6.752] down[6.752-7.200]
c04 the[7.200-7.537] steps[7.537-8.100]
c05 so[8.100-8.336] you[8.336-8.689] creep[8.689-9.279] down[9.279-9.749] rifle[9.749-10.339] on[10.339-10.575] the[10.575-10.928] door[10.928-11.401]
c06 inside[11.400-12.000] the[12.000-12.300] door[12.300-12.700]
c07 he's[12.700-13.793] inside[13.793-15.434] this[15.434-16.531] little[16.531-18.171] slit[18.171-19.264] aimed[19.264-20.633] right[20.633-22.001]
c08 two[22.000-22.401] metres[22.401-23.200] of[23.200-23.466] concrete[23.466-24.533] he[24.533-24.801] can[24.801-25.199]
c09 you[25.200-25.300] get[25.300-25.400] in[25.400-25.467] when[25.467-25.600]
c10 you[25.600-25.856] get[25.856-26.111] in[26.111-26.281] when[26.281-26.622] the[26.622-26.878] only[26.878-27.218] way[27.218-27.474] in[27.474-27.644] is[27.644-27.814] a[27.814-27.900]
c11 you[27.900-28.210] don't[28.210-28.728] take[28.728-29.142] the[29.142-29.452] steps[29.452-29.970] climb[29.970-30.486] onto[30.486-30.900]
c12 that[30.900-31.985] slit[31.985-33.073] only[33.073-34.158] looks[34.158-35.513] so[35.513-36.057] it[36.057-36.601]
c13 right[36.600-36.886] in[36.886-37.000]
c14 so[37.000-37.399] he[37.399-37.801] dies[37.801-38.600] the[38.600-39.201] steps[39.201-40.201] a[40.201-40.401]
```

## Appendix B — Evidence files (worktree, all generated by this audit)

- `tmp/t95/audit.py`, `tmp/t95/audit.json` — silence/overlap inventory, REF vs MIX metrics
- `tmp/t95/derive.py`, `tmp/t95/derive_stdout.txt`, `tmp/t95/derived.json` — per-clause active bounds, overlap intersections, envelope NCC, ref profile
- `tmp/t95/ref_48k.wav`, `tmp/t95/out_48k.wav` — decoded reference and shipped-MP4 audio for like-for-like RMS
- `tmp/t95/stretch/` — measured atempo dry-runs (`c07_full_x3.05.wav` 9.172 s, `c12_full_x2.57.wav` 5.598 s, `c07_active_fill.wav` 9.300 s, `c12_active_fill.wav` 5.700 s)
- `tmp/t95/audit_stdout.txt`, `tmp/t95/derive_stdout.txt` — raw run logs

No project file, mix, media, threshold, gate, profile, renderer or `story.json`/`clauses.json` was modified.
