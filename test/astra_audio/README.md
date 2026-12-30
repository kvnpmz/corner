# Can Astra hear? Native audio through Codex app-server

23 December 2026. Codex CLI 0.180.0, GPT-6.3 Astra, ChatGPT "prolite" subscription. Investigation only, nothing in Corner production or in `~/.codex` was changed.

## Verdict

**Yes. Astra genuinely listens to WAV files sent through Codex app-server on the existing ChatGPT login.** It does well on timing, pitch, loudness, glitches, singing and voices. Its weak spot is noticing a subtle pronunciation fault on its own. It catches one reliably only when asked a pointed question that compares two takes.

| Layer | Result |
|---|---|
| Protocol support | Yes. App-server v2 `UserInput` has `localAudio {path}` and `audio {url or fileId}`. The live model list gives `gpt-6.3-astra` input modalities `text, image, audio`, the only model with audio. Formats accepted by the binary: wav, mp3, m4a, webm, ogg (only WAV tested). |
| Transport | Yes. The raw request record shows the WAV bytes sent inline as `input_audio` with a `data:audio/wav;base64,…` URL, between `<audio name=[Audio #1] path="…">` and `</audio>` text items. No transcript is substituted. |
| Comprehension | Demonstrated by blind tests below. Non-speech acoustics, timing, pitch, glitches, sung versus spoken and voice character are reliable. Subtle phonetic faults are reliable only in directed comparisons. |
| Goose and ACP route | Still blocked by the adapters. Codex ACP 2.17.0 returns −32602 "Unsupported content block type: audio" and Claude ACP 0.119.2 returns −32602 "Content blocks of type audio are not supported", before any model call (`probe_acp_audio.py`, rerun today). |

## Results

114 blind trials plus a smoke test and the full-soundtrack run. Every trial clip went under a fresh random file name, each question got a fresh throwaway thread, A/B order was randomized and balanced, and answers were scored against a key the model never saw. Parakeet gave identical words for every historical pair and every edited line checked (`She's doing a great job, but I'm on a budget.` for both the defective and fixed take, `Happy birthday to you.` for all five song takes, and so on).

| Test | Score | Notes |
|---|---:|---|
| Second tone higher or lower | 7/8 | missed only the smallest step, 3 semitones down |
| Count beeps (2 to 8) | 6/6 | |
| Pitch contour, four shapes | 6/6 | |
| Where is the silent gap | 5/6 | the miss sat on the middle/end border |
| Which noise burst is louder | 6/6 | |
| Inserted 0.7 s pause in a Corner line, and the word before it | 8/8 | 4 with pause, 4 without |
| Same line ±2 semitones, which is higher | 6/6 | |
| Dropout or stutter, and the word | 6/6 | no false alarms on 3 clean lines |
| Emphasised word, one clip | 3/6 | picks words the voice already stresses |
| Emphasised word, edited against original | 4/6 | both misses chose the neighbouring word |
| Part 22 meatball, take with the pause after "Daddy's" | 4/4 | named "Daddy's" both times it heard the pause |
| Part 22 meatball, open A/B | 2/2 | "draws out Daddy's, pauses noticeably" |
| Part 25 song, sung or spoken | 4/4 | |
| Part 25 song, open A/B (fixed versus defective "you") | 2/2 | unprompted: the old take's "you" is "a rather thin, buzzy, almost 'eee' sound before dropping into the 'oo'" |
| Part 25 song, one clip, "oo" or "ee" held | 2/4 | called both "oo" |
| Part 25 song, which take ends more like "ee" | 6/6 | |
| Part 24 "she's", verbatim transcript | 2/4 | wrote "She's" for the defective take too, like Parakeet and Whisper |
| Part 24 "she's", which take sounds more like "she's" than "he's" | 10/10 | chance 1 in 1,024 |
| Part 24 "she's", open A/B | 0/6 | "identical" in the film mix, the dialogue stem alone and at high effort |
| Identical file sent twice as A/B | 3/3 | said no difference, no invented differences |
| Wrong transcript supplied in the prompt | 2/2 | rejected "dinner", heard "college tuition" |
| Silent clip, and no clip at all | 2/2 | said it heard no voice, and that no clip arrived |
| Whole 56 s Part 24 soundtrack | 10/10 lines | in order, starts within 0.53 s (most within 0.1 s), three voices told apart, 11.7 s, 1,374 input tokens |

What this shows: it hears sound, not just words. Pure tones and noise carry no transcript, and it got 30 of 32. The pairs and edited lines transcribe identically, and it still found pauses, pitch, glitches, singing and vowel colour. Asked "which take" with the candidates named, it was right 16 of 16 on the two historical faults. Asked an open "what differs", it found the sung "ee" but called the clipped "sh" identical six times. It never claimed a difference that was not there.

## Exact commands

From `/workspace/test/astra_audio`:

    python3 listen.py --prompt "Describe every sound you hear." --audio clip.wav
    python3 listen.py --json --schema answer.schema.json --prompt "Which take's first word sounds more like \"she's\" rather than \"he's\"?" --audio /tmp/listen/a1.wav --audio /tmp/listen/b2.wav
    /workspace/venv/bin/python make_clips.py
    python3 run_trials.py --only S --parallel 4 --label synthetic
    python3 run_trials.py --only M H C --parallel 4 --label speech
    python3 run_trials.py --only F1 F2 --parallel 3 --label followA & python3 run_trials.py --only F3 F4 --parallel 3 --label followB; wait
    python3 run_trials.py --only F5 --parallel 2 --effort high --label followC
    cd ../../archive/python-corner/corner && /workspace/venv/bin/python -B ../tools/corner/tests/probe_acp_audio.py

The app-server conversation in `listen.py`, one JSON object per line on stdio:

    initialize {"clientInfo":{"name":"audio_probe","title":null,"version":"0.1"},"capabilities":{"experimentalApi":true,"requestAttestation":false}}
    initialized
    account/login/start {"type":"chatgptAuthTokens","accessToken":"<tokens.access_token>","chatgptAccountId":"<tokens.account_id>","chatgptPlanType":"prolite"}
    thread/start {"model":"gpt-6.3-astra","ephemeral":true,"isolatedDynamicTools":true,"dynamicTools":[],"environments":[],"baseInstructions":"…","developerInstructions":"…","experimentalRawEvents":true}
    turn/start {"threadId":"…","input":[{"type":"text","text":"…","text_elements":[]},{"type":"localAudio","path":"/tmp/listen/9c41e07a.wav"}],"effort":"medium","outputSchema":{…}}

Things that had to be found by trial: isolation refuses `cwd`, sandbox and approval settings, needs `environments: []` and both instruction fields, and the first thread can fail with "Session policy changed during startup; retry starting the thread". The model sees each file's full path, so clips must be renamed before a blind test.

## Authentication, isolation, concurrency, latency, usage

* **Login.** `listen.py` reads `~/.codex/auth.json` and hands Codex only the access token, in memory, through `chatgptAuthTokens`. Codex never refreshes or saves it, so the refresh token cannot be spent twice. The token runs until 1 January 2027 and normal Codex use renews the file. When it lapses the tool will fail with a 401 instead of breaking the real login.
* **Isolation.** Each process gets its own empty `CODEX_HOME` and `HOME` under `/tmp`, deleted on exit. Every question is a new ephemeral thread with no tools, no shell, no network, no AGENTS.md and no memory of earlier questions. Fingerprints before and after (`results/preserve-*.json`) match for `auth.json`, `config.toml`, `session_index.jsonl`, all 96 session files and `history.jsonl`, and no file under `~/.codex` was modified.
* **Concurrency.** Four questions at once on one server and two servers side by side both worked. At four at once, 12 of 114 calls got one "429 Too Many Requests", Codex retried by itself and all completed. No 429 appeared with two servers of three. A tool should cap at about three and expect occasional 30 to 45 s waits.
* **Latency.** Median 3.6 s per question, first words after 3.3 s, 8 to 10 s at high effort, 27 to 44 s after a 429 retry, 11.7 s for a whole 56 s soundtrack.
* **Usage.** About 22 input tokens per second of audio. A short question costs 120 to 450 input and 25 to 260 output tokens. All 116 calls together used about 37,000 input and 5,000 output tokens. The weekly Codex meter read 24% before and after, and it is the same allowance the Codex films use.
* **Privacy.** The clips go to OpenAI under the ChatGPT account. This test sent synthetic tones and Corner dialogue from Parts 22, 24 and 25. Any agent that can run a shell as root here can spend the subscription this way.
* **Stability.** App-server and these fields are marked experimental. Codex 0.180.0 changed the isolation rules compared with older documentation. Rerun the synthetic block and the "she's" pair after each Codex update.

## Recommended integration

Built later the same day as `corner listen`, see [the measurements](../../archive/python-corner/corner/benchmarks/TOOLS-BASELINE.md#can-the-agent-hear-the-clip). It signs in through Codex's own login file. The `chatgptAuthTokens` login used by `listen.py` here is marked for OpenAI's internal use, so keep it out of production.

1. **A small `listen` command beside `hear`.** It would take one or two clips, a question and an optional answer shape, and print JSON. Claude, Codex and Goose agents could all call it from a shell with no adapter support. `listen.py` is the working core: borrowed token, throwaway home, one ephemeral thread per question.
2. **Compare, don't ask for a review.** Use a reference and a candidate, run both orders, and accept a verdict only when they agree. The question should be pointed: "which take's first word sounds more like X than Y", "is there a pause longer than normal after WORD", "sung or spoken", "which take ends more like ee", "any dropout or stutter, at which word". Rename every clip randomly. Allow an identical-pair control.
3. **Feed it the speech check's marks.** `corner review N --speech` already cuts line and context WAVs and lists suspect words. For each mark it would ask the pointed question against the previous take or a fresh retake. The answer goes into the listening list as evidence, never as an automatic pass.
4. **Keep the owner as the final ear.** In open review it missed a clipped consonant six times out of six. It cannot yet sign off naturalness by itself.
5. **Later.** For Codex-made films the protocol can also return audio from tools to the model (`input_audio` in tool output, an `audio()` helper in code mode). That was not tested. An MCP wrapper around the same command would give Goose and Claude a typed tool without the ACP adapters.

## Files

`listen.py` is the client. `make_clips.py` builds `clips/src` and `trials.json`, with the answer key. Word positions are confirmed by transcribing the audio before each cut and keeping only cuts whose transcript exactly matches the start of the line. `words.py` is an unused Nano probe (it returns line timings only). `run_trials.py` stages clips, runs and scores. `results/` holds every answer, timing and usage record, the two fingerprints, the smoke test and the full-soundtrack run.
