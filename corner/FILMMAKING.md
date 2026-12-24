# The Corner • production

Work locally in `/workspace/corner` with `/workspace/venv/bin` first on PATH. Use the Python, ModernGL, EGL and FFmpeg setup here. N is the number in the brief. Keep work in `episodes/partN/`. Protect other productions, the shared engine, kit, library and previous releases. No uploads, attachments, publishing or pushes. The one exception is `corner listen` and `review --listen`, which send clips to OpenAI on the owner's ChatGPT sign-in.

**Planning** has a separate [interview and brief](PLAN_NEXT.md). **Production** starts from that saved brief and the workspace make-the-film skill. Follow [the production contract](CONTRACT.md) for ownership, checks and approval. Use [Directing](DIRECTING.md) for the scene grammar, staging hooks and examples.

## Executable map

* Start with `REPO_MAP.txt` and check Git before claiming the episode. The map covers the engine and newest fork. Its footer explains dynamic imports, star imports and optional hooks. `corner fork N` refreshes the default. After forking, **`python3 -B repo_map.py N`** prints your slot's current map even if a different film started later. Omitted template copies live in `../tools/corner/templates/directed-v1/`.
* Use `corner inspect FILE.py --outline`, then `--symbol NAME`, `--callers NAME` or `--changed` for the relevant code. Use `corner help COMMAND` for working examples.
* After a restart or compaction, **`corner status N --resume`** shows the slot, current candidate hash, job, milestones, shot IDs, recent notes and next step when available. Check the latest owner request and the slot's `PROMPT.md`. A digest or an old note cannot grant approval.

| Question | Where to look |
|---|---|
| Cast or wardrobe | `engine/ensemble/`, `library/cast/`, episode `craft.CAST`, `staging.fit` and `details` |
| Speech or timing | `engine/voicebank.py`, `sound.py`, `directed.py`, `soundstage.py` and episode `voices.json`, `cues.json`, `mix.py` |
| Stage, lenses or lighting | Episode `blocking.py`, `staging.py`, generated `play.py`, `engine/look.py` and [scene examples](DIRECTING.md#copy-sources-for-particular-scenes) |
| Review | `engine/production.py`, `pose_checks.py`, `screening.py`, `check.py` and `presets.py` |

## What to prove on screen

Study the moving footage locally. For timing, start with the profile meals under `/workspace/ref/profiles/cornfake_ai/` (Venezuela 7.7–9.3 s, Spain 7.3–8.8, Brazil 5–6). For treatment see the six refstyle clips in `/workspace/ref`, especially 5 at 38–40 s for a 4:3 reaction and 6 at 4.2, 6 and 10.9 s for hairline, locks, light and cloth. Keep reference figures, footage and recordings out of the picture and mix. Demonstrate progress with matched renders, observed performances and honest limits.

* Aim for 50–60 seconds, at most 1,800 frames at 30 fps. Let the story determine shot count, cast and setting. Aim for roughly 7,500 triangles per character and economical props.
* **Opening** — Start on motion and exactly one spoken word by one character. Make it a controlled, raised-volume exclamation that catches attention without startling. No card or pickup. Leave the natural decay and deliberate silence alone through frame 59. All other words, breaths, music, ambience and effects wait until at least frame 60 (sample 96,000 per channel at 48 kHz). Allow for codec lookahead. Check the attack, decay, silence and transition in the stems and decoded AAC. Compare the level with ordinary speech.
* Write a complete screenplay and a provisional board with real blocking. Keep line, action and shot IDs stable. Conform reactions to the selected takes, with 1,600 samples per frame and exclusive ends. A speaker may be offscreen.
* Test risky contacts, expressions, wardrobe, eyelines, light and cuts from multiple angles. Check hidden angles, hip, knee, shoe and prop clearances on the actual furniture. The stage has no physics solver. Inspect a complete early audiovisual workprint and keep it with its sources. For each change, compare the same moment in both cuts.

## Dialogue and motion review

Audition alternate readings with `corner direct N take ID`. Compare the raw recording with the trimmed clip when a consonant sounds weak. Preserve quiet onsets and releases, including delayed stops. Re-audition and reconform after changing a take. Keep directions and intended emphasis separate from the caption.

Run **`corner review N --speech --listen`** before review. The local listening page pairs exact line clips with the surrounding decoded mix. Parakeet compares words, the checker measures correlation and GPT-6.3 Astra listens to each flag. A mismatch or long pause deserves investigation. A clean transcript cannot establish pronunciation, prosody, emphasis, naturalness or a convincing sung note. Include unusual deliveries with `--line ID`. Compare alternate takes, retime or retake where warranted, and record unresolved concerns and lines that still need the owner's ear in `checks/review-notes.txt`.

Any agent can hear with **`corner listen FILE... --ask "..."`**. Compare instead of asking for a review. Name the word or sound and put a doubtful take beside a good one, such as the locked take or the previous cut. “Which recording's first word sounds more like she's than he's?” finds a clipped consonant that “does this sound right?” misses. Takes are A, B, C in the order you list them. It asks in every order and gives a verdict only when they agree. A damaged sound can pass when one recording is judged alone, because context fills it in. Use it on audition takes, sung lines and the finished mix. The answers are advice, and opinions on performance are one listener's view.

Use `corner direct N preview ID` for a numbered sheet and motion summary. `corner review N --jitter --sheet` locates rapid reversals in an encode. Inspect those moments at speed and in adjacent frames. Camera moves, props and deliberate vibration all count. Use `--frame F` for native detail or `--changes` to compare iterations. Review the entire encode, including both sides of cuts and dialogue handoffs.

## Approval and delivery

Stop after steps 1–4 with the checked candidate path, sidecar and full SHA-256. Feedback starts another iteration. Only explicit owner approval of those exact bytes unlocks step 5. Follow [Tier 2](CONTRACT.md#tier-2--after-approval) for delivery and guide updates. Keep the current handoff below and older stories in their cards. Rebuild historical work only in a separate checkout of the recorded source commit with its local inputs.

## Continuity facts

[Earlier releases](films/) · [Parts 20–24 notes](history/continuity-20-24.md) · [Early continuity](../archive/corner/early/episodes/FILMMAKING-ARCHIVE.md)

The latest released episode is Part 25, “Feel the Burn”. See `films/part25.md`.
Master `films/part25.mp4`, SHA-256 `a787c7ea1349f59d22b1d614afa2f6327761a4e50055c6e1f80571ebde1c71de`, script `../archive/corner/part25/SCRIPT.md`.
On Marv's birthday, at home, he does push-ups in his midnight-blue tux and right earpiece to a trainer's video on a laptop on the bedroom floor. The video stays unseen. When the trainer rips the client's clothes off, Marv says “Okay”, takes a small unlabelled white bottle from his trouser pocket and shakes a dollop onto his left palm. Gus, in plum check over cream, walks in singing “Happy birthday to you” with a small iced cake and one lit candle. The song dies on “you”. Marv's lotion hand stays behind his back.
Gus shows the target on his phone: the trainer, grinning in a lime tank top, thumbs up. “Never seen him before.” The laptop calls “Feel the burn!”, Gus looks down and Marv shuts the lid with the toe of his shoe. The cake stays in the bedroom.
At blue hour the pink NO PLNS coupe is parked down a narrow old-town street, nose toward the client's house, both men belted, Marv at the wheel. Two silhouettes stretch behind a sheer curtain in the ground-floor window. “Okay.” Marv sets his pistol on the dash, muzzle toward his door. It is never aimed or fired. Then the same bottle, one shake over his palm. Gus, not turning his head: “Put the lotion down, Marv.” Hard cut.
Nobody says what the lotion is for. The trainer's name, the client and the mission's purpose remain open. The aerobics loop and the spy pulse are original, in `../archive/corner/part25/mix.py`. Gus's sung line is tuned from his own spoken take by `../archive/corner/part25/song.py`.
Part 25 source commit `b57d1b8456f2cf48a66287c09f62c641b37cb823`.
