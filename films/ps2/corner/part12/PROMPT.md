Make The Corner Part 12 in /workspace/films/ps2/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 12

## Episode specifics

**Working title** • The Last Two Words

Marv is so in love with Destiny that hearing his name at the end of a sentence is enough to put her father through a wedding cake. He’ll risk public humiliation for the first half. Play him completely sincere. Give Destiny real choices, a wicked sense of timing and no obligation to tell us how she feels.

**Required runtime • 50–60 seconds inclusive.** At 30 fps the finished film must have 1,500–1,800 frames. Hard cap 1,800 frames including the entire ending. Target 59 seconds, 1,770 frames. Tell the complete story in one film. Let performance set the cut and shot count within those limits.

### Opening

**0–4 s · Kiss** — Start on Marv surging up beside the saved chair. One jubilant shout at sample zero. Cut on his eyeline past the priest’s raised hand. Destiny’s sister in white grabs her husband by both lapels and kisses him on the lips. See both profiles approach, meet and part in one clear view across the sound boundary. Gus answers under the applause. With the lunch bag over his forearm Marv lifts the empty chair. Match its moving pink ribbon into the reception by 4 s. Vows elapse between episodes. No recap or return to the ceremony.

**Marv** “KISS!”\
**Gus** “He was getting to it.”

Frames 0–59, samples [0, 96000) per channel belong to that single word, its decay and silence. All other stems digital zero. Start applause just beyond frame 60 with a short measured AAC guard, then turn the claps into the party beat. Check the take, captions, mouths, stems, float sum, PCM and decoded AAC for onset, tail, pre-echo and peak. Aim 2–5 dB above median active dialogue. Remove Part 11’s extra two seconds *after* the word and its frame-90 reveal test.

### Story and performance

Write `part12/SCRIPT.md` before final blocking. Use these lines in order. Assign stable IDs to every line and action, board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently. These are elapsed targets for a 59-second cut. Slide internal boundaries to fit real reads within 50–60 seconds. Preserve the wording of both quotes, “son” and the final line. Elsewhere allow contractions and small breath trims. Say Marv in one syllable, Destiny in three. Keep alternate delivery spellings out of captions.

**4–12 s · The toast** — At dusk a dance line parts. Marv plants the ribboned chair under Destiny as she takes the weight off her sore heel. She finally gets her first sit and immediately spots Mom at the mic. On “man” the beaming groom rises, glass up. Mom waves him back down on “sweetheart.” The bride takes his glass. Marv offers Mom a hand. She takes it mid-toast.

**Destiny** “Marv, stop my mother.”\
**Mom** “To the man who took my daughter’s virginity—”\
**Mom** “Sit down, sweetheart.”\
**Marv** “Dance?”

**12–20 s · The bait** — Mom spins Marv away from the mic. He starts to wave at Destiny, misses a step on “marry” and leans in to hear the rest. Mom takes that as a cue to pull him into a scandalously close hip roll. His feet scramble to keep up.

**Mom** “Destiny mentioned you in the car.”\
**Marv** “What’d she say?”\
**Mom** “Last two words? ‘Marry Marv.’”\
**Marv** “What came first?”

**20–28 s · An eyewitness** — Gus ducks under their joined arms to interrogate his friend. Marv answers with total sincerity over Mom’s shoulder. Dad taps in. Frame his open hand so we expect him to reclaim Mom. He sweeps Marv into a faultless tango instead. Mom releases on the beat.

**Gus** “You’re grinding on her mother!”\
**Marv** “I’m getting information!”\
**Gus** “Here comes her father.”\
**Marv** “Does he know?”\
**Dad** “I was driving.”

**28–35 s · The deal** — Mid-tango, Dad sees the groom scoop the bride sideways off her feet. His eyes follow her shoes. He goes wistful. Marv jumps at the chance to trade a lift for the missing words. He does a little practice hop, assuming he’ll be the one in the air. Dad hands Gus his glasses and starts backing up.

**Dad** “I’ve always wanted to do that.”\
**Marv** “Tell me the rest. I’ll do it.”

**35–41 s · The runway** — Gus puts the glasses on. Reveal Dad crouching at the far end of a lane through the guests and the cake two stumbling steps behind Marv. Destiny stands. Marv looks to her for help. She whips the chair clear and coaches Dad instead. He takes off on “toes.”

**Marv** “How much do you weigh?”\
**Dad** “Bend your knees.”\
**Destiny** “Daddy, point your toes!”

**41–49 s · Son** — Track the run into a successful two-arm catch. Dad jumps, knees folded, toes beautifully pointed. For one count they look magnificent. On “son” Marv looks up at Dad, melts and misses his recovery step. His saving pivot swings Dad backside-first through the cake. Dad sits in the bottom tier, Marv drops to one knee, the middle tier folds over his shoulder. The priest catches the top tier on his plate. The bride immediately takes his fork.

**Marv** “I got you!”\
**Dad** “I know, son.”\
**Marv** “You called me son.”\
**Gus** “Marv, the fucking cake!”

**49–54 s · The whole sentence** — Still seated in sponge, Dad pays up. Stress YOU, looking at Mom. She gives Marv a tiny bridal wave. Destiny bends to wipe icing from his eyebrow and opens a second mystery.

**Dad** “She said, ‘Mom, why don’t YOU marry Marv?’”\
**Destiny** “That’s the short version.”

**54–59 s · The good news** — Gus peers over Dad’s glasses at Marv’s grin. Marv confides the miracle to his best friend. They think about him when he isn’t there. Behind Gus, Destiny starts backing up just like Dad. Keep her in frame with Marv. His knees reflexively bend. Cut on that bend with the band still playing. No jump, answer, kiss between them or trailing reaction.

**Gus** “Why’re you smiling?”\
**Marv** “Gus, I come up in the car.”

### Continuity to inspect and honour

Read `part11/EPISODE.md` and `part11/SCRIPT.md`. Verify `out/part11.mp4` against `b6a899559c0ba8560b09b2365e6b896d9003e914ac82885154b243febd7b4544`. Watch 1116–1499 with sound, then 1255–1499 silently. Compare frame 1499 in `part11/animation.json` and `part11/cameras.json` with `part11/acting.py`, `business.py` and `sightlines.py` in that directory. Viewing ranges are zero-based inclusive, JSON ends exclusive. Use the same geography and gaze across the time jump. Pick up Marv looking toward Destiny and Gus smiling, empty hand on knee.

- Saturday at Villa Rosa. From the aisle, the ribboned chair at X 0.813, Z 14.66 m, then Marv, Gus, Tanner and his girlfriend. Watch `out/part10.mp4` 1120–1461 with `part10/SCRIPT.md` for Destiny’s sore heel, “Save it for me” and the sisters. Extract the unique `i == -1` chair from the static row when it moves. Use `part11/villa.py` for its ribbon, flowers and 0.50 m seat.
- Across the match cut establish the Sunbird bag with two singles at Marv’s place, Destiny’s wrapped single and bouquet beside her chair on a side table, Tanner’s partly unwrapped seedless double at his place. Keep the receipt in Marv’s jacket, the borrowed navy jacket and engraved ring locked in the pink coupe. No food recap, eating claim, affair, new deal or breakup. Tanner remains beside his girlfriend. The toast concerns the bride. Leave the old rumour about Destiny unsubstantiated.
- Keep petrol pinstripes on Marv, plum check on Gus, white collars, gold squares, fitted trousers, dark shoes and NO / PLANS / TODAY ties. Keep Destiny in teal and gold, her sister in white, Tanner in ivory over clove with red boutonnière, his girlfriend in blue and gold. Guard the difference between Marv’s hopes and what Destiny has actually said. No imagined wedding, proposal, commitment, rejection or confirming music cue.

### Cast and reference direction

Keep M Marv on jean, G Gus on javert and D Destiny on eponine. Reserve Tanner’s jean-derived tanner, his girlfriend’s fantine and Skip’s marius. All three stay silent here. B is the bride, P the priest. Add three original adult relatives via `part12/roster.py` and `part12/characters/`, following `part11/roster.py` and `part11/characters/ex.py`. H is the silent husband, black tux, white rose, neat cropped hair. Y is Mom, sculpted silver waves, berry satin, Destiny’s amused eyes, immaculate timing. Q is Dad, broad, silver temples, square glasses, burgundy braces and a surprisingly elegant toe point. Audition azelma and cosette for Mom, a separately keyed, lower and more relaxed marius-derived register for Dad. Choose distinct mature voices by ear against the trio. Keep raea 0.1.14. Prove family resemblance, distinct silhouettes and full turns under party light.

Use the moving meals in `/workspace/ref/profiles/cornfake_ai/` first. Use filenames of the form `cornfake_ai - ID.mp4`. Take foreground depth from Venezuela `Dg3MiBPyK3M` 7.7–9.3 s, hands crossing a shared table from Spain `DgstsqTSXoO` 7.3–8.8 and life above and below the table from Brazil `Dg2YB_LIGn8` 5–6. Then study `/workspace/ref/ps2_refstyle.mp4` and numbered siblings 2–6 in order. Use 5 at 38–40 for Destiny’s eyes moving before her smile, 6 at 4.2, 6 and 10.9 for hairline, cloth, light and the shift from a hand prop to a face. Keep the vertical frame. Study complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

Build a new reception floor under the limestone arches at dusk. Use warm bulbs against cool garden depth, parquet, crowded dressed tables and a live band. Plant the cake, priest with plate, mic and newlyweds in the first party sweep. Keep dancers on offset phrases, with real steps, turns and partner changes. Carry dialogue across moving two-shots. Cut for a change of power or a reveal. Keep one clear line of travel from Dad to the cake. Give the kiss, partner switch, lift and impact each an unbroken readable view. No reaction montage hiding the hard parts.

- Start with `media/cast_sh2/` rigs and Walk, Turn, Reach, SitDown and StandUp. Author the dance and catch contacts. Check `out/part10/comparisons/eyes.png` and `out/part11/comparisons/matched.jpg` against matched party views. Preserve the red sclera midpoint moved 28% toward control before rounding, individual irises, glints, Marv’s eight swept locks, Gus’s warm skin and both lip repairs.
- Before full animation test the kiss, seat load, lead changes and the run through impact from front, side and final camera. Pin lips without facial penetration, plant shoes, constrain joined hands, then support Dad under knees and upper back. Show compression, two recovery steps and the pivot. Use a low broad cake stand, separately moving tiers, keyed crumbs, persistent frosting and a credible plate intercept. Keep the plate and priest in reach. Shorten the run or lower the catch if necessary. Preserve visible contact and consequence.

### Pace, sound and episode checks

- Part 11’s ten takes occupied 14.53 s of 50, with 8.24 s left after speech. Replace its gap list and tail entirely. For these 28 cues, aim for 0.08–0.25 s between audible turns. Start the next thought over the preceding action. Let Marv’s “Does he know?” chase the end of “father.” Mark real cross-speaker overlaps in events and verify each isolated voice before summing. Protect consonants, the isolated “son” and the stress on “YOU.” No blanket speed-up or pause after each joke.
- Write an original dance groove around 120 BPM. Fold applause into percussion, switch to clipped tango accents on Dad’s entrance and thin the band under “son.” Land the cake in soft staggered thumps with a single plate ping. Keep shoes, crowd, mic perspective and music alive under the exchanges. Duck for words. No laugh track, meme drops, extra ad-libs or recycled burger jokes.
- Log actual audible gaps including take padding, not just cue boundaries. After the opening, target median ≤0.25 s. Justify every gap over 0.5 s with a named moving payoff. Recut any over 1 s except the run, catch or cake cascade, each capped at 2 s between lines. Keep the final bend within 0.7 s of speech ending. Time all 28 cues with the moving board before final blocking. Reserve the last 10 seconds for Dad’s quote, Destiny’s tease and Marv’s answer. If over 60 seconds, move reactions under lines, retake slow reads, then shorten connective wording. If under 50 seconds, develop the dance reversals and physical saves in motion. Recheck before rendering. Never pad with staring or dead air.
- Keep the existing `1500 <= N <= 1800` duration check in `part12/preflight.py`. Test 1,499 and 1,801 as failures and both limits as passes. Apply the same range to the board, workprint, decoded candidate and release checks. Require the exact conformed frame count, 1,600 samples per frame per channel before codec padding and no extra tail. At 59 seconds that is 2,832,000 samples per channel. Confirm the final caption ends inside the film. Update inherited opening, attack, roster, captions, mix, tests, performance review and `part12/release.toml` expectations using the new edit. Preserve shared validators.
- Review the workprint and candidate full speed, muted and phone-mono. Require a clear newlywed kiss, chair payoff, Dad choosing Marv, Marv volunteering, “son” causing the stumble, readable wreck and Destiny’s echo of Dad. Listen blind for who said what to whom and why Marv is happy. Save timed gap, contact, prop and comparison evidence. Correct any beat that needs narration. Record the actual ending pose, cake damage, chair, glasses and unanswered question for the next handoff.

## Reusable production instructions

Run `python3 -B repo_map.py --check` after reading the map. If stale, refresh the generated index with `python3 -B repo_map.py` as the guide directs and recheck. Read `/workspace/.agents/skills/make-the-film/SKILL.md` for the production method. Study the profile meals and all six moving style references in FILMMAKING.md in order. Compare matched frames and motion. Preserve the approved cast, gaze, skin, hair and eye controls under final lighting. Use posed low-poly 3D geometry, roughly 7,500 triangles per character, fitted clothing, planted feet, finger contacts and motivated cameras. Stage reactions in depth.

### One live engine

Baseline protected source, assets, audio, manifests, masters, packages and deliveries read-only. Use Python -B and PYTHONDONTWRITEBYTECODE=1. Save evidence under out/part12/verification/ and recheck after changes, candidate and release.

Use root engine/ alone for live work. Verify resolved imports in all tools. Never fall back to shared/, an episode core or a frozen copy. Keep character modules, sets, staging, cameras and sound episode-local. Validate registry IDs and build, paint, dress, pose and cast before expensive work. Test failures and compare unaffected performances on matched frames. Track the exact candidate engine for an immutable, self-contained release snapshot.

### Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in FILMMAKING.md. Edit original rigs and clips in memory, use posed exports for inspection and solve clearances explicitly. Adapt the last release's episode tools, tests, IDs, paths and dependencies. Avoid imports with historical write side effects.

Apart from the generated index and authorized Tier 2 steps, keep work local to engine/, part12/, build_part12.sh, audio/mix_part12.py, audio/part12/, media/cast_part12/, media/part12/, out/part12/ and new content-addressed takes. Keep originals intact. No /mnt writes, attachments, uploads, publishing or pushes.

### Sound and edit

Retain established voices. Audition alternatives, log decisions and lock takes by content hash. Voice approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo, 1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC 48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

### Production order and commands

Use /workspace/venv/bin first on PATH, OPENBLAS_NUM_THREADS=1 and pinned dependencies. From the project root set `p=part12`, `b=build_$p.sh` and `o=out/$p`. Implement the new wrapper and runner. Create these production targets before using them. Start the shell with

    cd /workspace/films/ps2/corner
    export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
    p=part12
    b=build_$p.sh
    o=out/$p

Read the previous wrapper, runner, storage guards, prepare and release configuration as references. Inventory all inputs including pinned runtime, local carry poses, bundled checker and audio takes. Ensure the new runner imports the resolved root engine in development and only its own sealed engine in a verified release or restore. Never run the previous wrapper to create new outputs.

1. After preservation and reference study, complete the screenplay and provisional board. Test risky staging early in moving multi-angle renders.
2. Run `bash "$b" voices`, audition, then `bash "$b" approve`. Conform, mix and run `bash "$b" prep`.
3. Read /workspace/tools/video_check.md. Before expensive renders and after relevant changes run `python3 /workspace/tools/video_check.py "$p" --root "$PWD" --force` and repeat with `--deep --force`. Require exit zero and explicit PASS. Use `sh "$p/run" "$p/$test.py"` for each of `test_preflight`, `smoke`, `gates` and `exhaustive`. Fix and retest any failures.
4. Run `bash "$b" turn`, `bash "$b" fit`, `bash "$b" clip "$first" "$end"` with start and exclusive end from the board for each risky passage, and `bash "$b" workprint`. Review the whole early audiovisual cut, retain it with inputs under $o/early/, fix causes and compare matched moments.
5. Run `bash "$b"` to render $o/candidate.mp4 and refresh $o/candidate.sha256 on every iteration. Never overwrite an approved master. Run `sh "$p/run" engine/check.py "$p" "$o/candidate.mp4" --dest "$o/candidate"`, then inspect the encoded film. Run these checks in the wrapper or directly, with failures fatal.

       sh "$p/run" "$p/inspect_edit.py" "$o/candidate.mp4"
       sh "$p/run" "$p/eye_review.py"
       sh "$p/run" "$p/sightlines.py"
       sh "$p/run" "$p/performance_review.py" "$o/candidate.mp4"
       sh "$p/run" "$p/opening.py" "$o/candidate.mp4"
       sh "$p/run" "$p/captions_check.py"

Prepare the release configuration before review when commands, packaging inputs or proofs differ from standard defaults. Adapt the last verified release.toml, including real status checks, bundled preflights and the isolated frozen print command. No restore dependency on the live project or on an earlier episode. Read /workspace/tools/corner/release/README.md for the shared tool.

### Required evidence and quality gates

Tie verification/, comparisons/ and detail/ under $o to the current hash. Preserve earlier iterations separately. Fully decode, count frames and samples, verify clocks, metadata, opening and captions. Require −16.5 to −13.8 LUFS, ≤ −1 dBTP and three PCM/AAC windows with ≤1 sample lag and correlation ≥0.90.

Check every shot in motion, both sides of each cut, first and last frames, mouths, reactions, gaze, lighting, contacts, inventory and clearance. Compare live calculations with manifests. Export posed GLBs and independently import in Blender. Keep the script, boards, performances, manifests, stems, comparisons, checks and limitations.

### Tier 1 • sole release approval gate

Record findings in $o/verification/review-notes.txt. Run `sha256sum -c "$o/candidate.sha256"` and `sha256sum "$o/candidate.mp4"`. Show both paths, full digest, runtime, checks, improvements and limitations. Stop. Only explicit user approval in chat naming that exact full SHA-256 unlocks release. Feedback starts another iteration and a fresh hash. Silence, general praise, earlier approvals and voice locks never qualify.

Until then no promotion, freeze, release hashes, guide or card edits, packing, isolated rebuild or delivery.

### Tier 2 • after approval

Set the shell variable `sha` to the exact full digest the user approved in chat. Repeat both hash commands. Stop on any mismatch with the approved digest, sidecar or movie. From the project root run

    test "$(sha256sum "$o/candidate.mp4" | cut -d ' ' -f1)" = "$sha" &&
        /workspace/tools/corner/release/corner-release 12 --sha "$sha"

The steps are approve, promote, verify, guides, pack, rebuild and deliver. The tool records state in $o/release/state.json and logs under $o/release/logs/. It exclusively copies the approved master to out/part12.mp4 and seals the reviewed engine and tool under $p/frozen/. Never re-encode or overwrite a master, archive or delivery. Stop if verification fails.

Only after the approved master verifies, at the guides step before packing, expect exit 10. The tool prefills $p/EPISODE.md and advances the first sentence of PLAN_NEXT.md from Part 12 to Part 13. Verify only that number changed, with no second increment. Complete the card in at most 15 lines, one fact per line, covering title, master, SHA-256, frames, duration, script, package, delivery, cast, wardrobe, objects and owners, ending and continuation. Update FILMMAKING.md “Continuity facts” with the new latest episode, verified master and hash, script path, exact ending ranges to check, story state, production facts, build and restore pointers. Keep the current-episode pointer accurate. Finish both guides before packing. Preserve all prior history.

    /workspace/tools/corner/release/corner-release 12 --sha "$sha" --from pack --until pack

Only after a successful pack start one isolated rebuild.

    /workspace/tools/corner/release/corner-release 12 --sha "$sha" --from rebuild --until rebuild --detach
    /workspace/tools/corner/release/corner-release 12 --status

While running, wait and check status again. Never launch a duplicate. On error inspect the log and stop. Require an offline byte-identical rebuild from the fresh archive. On successful rebuild with NEXT deliver, resume once.

    /workspace/tools/corner/release/corner-release 12 --sha "$sha"
    (cd "$o/delivery" && sha256sum --check --quiet SHA256SUMS)

Check links, archive sidecar and byte-identical packed guides. A failed rebuild needs a fresh archive. Keep release logic in corner-release. Do not create release.py, package.py, rebuild.py, deliver.py, publication.py or render_proof.py.

Report local paths, the digest, runtime, checks, reproduction and limits.
