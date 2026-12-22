Make The Corner Part 24 in /workspace/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 24

## Episode specifics

**Working title** • The Drop

Special agents Marv and Gus meet their informant at the stage rail of a strip club. He has to teach them to applaud like customers. By the end Marv means every clap. The joke is how lavishly he can express his gratitude without parting with a dollar.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

Already moving along the rail toward the informant. Both agents are staring straight at him. He keeps his eyes on the stage, flicks a look sideways and snaps **“Clap!”** One controlled, raised word at frame zero, clear over an imagined band. His hands come up. Gus turns first. Marv follows a fraction late. Save the first palm contact for the return of sound.

Only that word, its natural decay and silence through frames 0–59, samples 0–95,999 per channel at 48 kHz. No pickup, breath, card, room, beat or clap. Other stems digital zero. Frame 60, sample 96,000 is the earliest entry. Target 64 for codec margin. Check picture, caption, events, isolated take, stems, float sum, PCM and decoded AAC across both edges. Compare attack, active level and true peak with normal speech.

### Story and performance

Lock the hook and both of Marv’s quoted payoff lines. Play the rest as working dialogue. Trim setup first. Keep Gus directly beside Marv throughout. From the stage, informant left, Gus centre, Marv right. All three face the same way. The dancer is a separate adult professional, unaware of the exchange.

1. **Cover, roughly 2–10 s.** Two stiff, dutiful claps. The club comes alive around them. Informant, barely moving his lips, “You two are the only guys in a strip club looking at me.” Let us see the performer setting up her finish and the bills already on the rail.
2. **The meet, 10–21 s.** Gus, eyes forward, “Did you get us into the vault?” Informant, “Key card. Under my drink.” A pale corner with a black stripe peeks out from under his heavy tumbler. Gus starts to reach. “Wait for the drop.” Marv, in absolute professional earnest, “What drop?”
3. **The drop, 21–32 s.** The bass pulls back. In a clear full figure she turns around the brass pole, suspends for a beat, then slides into a sharp, controlled low finish on the downbeat. The room erupts. On that beat the informant lifts his glass for a sip. Gus slides the card off the rail into his hand and pockets it. Glass comes down on bare wood. Marv’s hands are still apart. He forgot to clap.
4. **The tip, 32–41 s.** She rises and takes her bow. Marv starts applauding for real. Gus leans just close enough. “Marv. Tip her. She just got us into the vault.” Marv turns to Gus, quietly confiding, **“She’s doing a great job, but I’m on a budget.”** A little regret on “budget.” He reaches inside his jacket anyway. Gus watches, encouraged.
5. **The wallet, 41 s to cut.** Stay close enough to see his eyes and both hands together. Marv draws a worn oxblood bifold from his inside left pocket and opens it. Give him a real look inside. His thumb finds the edge of a bill. Wait just long enough to expect the pull. **“Wow, I mean, that was awesome.”** Start “Wow” looking down. Lift his eyes to her and let the praise bloom across the room. The thumb smooths the bill lovingly back into place.

He folds the wallet and keeps clapping, first smacking it against his open palm. On the return stroke he slips it back inside the same lapel and goes straight on applauding with empty hands. Let the room’s applause thin until we can hear just how hard he’s trying. Gus’s eyes follow the wallet home. Hold them together for two full, enthusiastic claps. Hard cut on the next contact. No tip, reply, payment joke with the informant, vault scene or sting.

Write episodes/part24/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `films/part21.md` and `../archive/corner/part21/SCRIPT.md` and verify `films/part21.mp4` against SHA-256 `de29c5c6e9281d44d7582e35472ddf745aa0f5787ba8b034d32212c4132b4502`. Watch frames 1290–1698 with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

Part 21 was the latest release at planning. Parts 22 and 23 were working slots. Check for intervening releases at production. At the hotel the unaware courier still has the bugged case. Gus monitors from the parked coupe. Paper swings in from screen right, Marv covers his mouth and bucks. Cut. Borrow the patience before that recoil. This is a fresh assignment. Leave the hotel and flower stall threads alone.

Use only root `engine/` live. Keep Marv’s midnight-blue tux, white shirt, black bow, red square and quiet right earpiece via `engine/ensemble/tux.py`. Gus wears plum check over cream via `engine/ensemble/gus.py`. No headset or drawn weapon. Keep the pass with Gus and all Marv’s cash with Marv.

### Cast and reference direction

M uses Pocket jean and G uses javert. I, the informant, uses English Phonon Preston. Give him silver temples, a short moustache, an olive knit polo and the easy timing of a regular. D, the silent dancer, wears an opaque garnet sequinned stage jumpsuit and boots, hair secured high. Give her a confident smile and a clean bow. Register both new designs locally. Prove distinct silhouettes, faces, costumes and moving poses in matched neutral and club light.

Study `/workspace/ref/profiles/cornfake_ai/` first. In the filenames beginning `cornfake_ai - `, use Venezuela `Dg3MiBPyK3M.mp4` at 7.7–9.3 s for a hand rising against live faces, Spain `DgstsqTSXoO.mp4` at 7.3–8.8 for the table reveal and Brazil `Dg2YB_LIGn8.mp4` at 5–6 for foreground depth. See `Dg2vaxRIGXs.mp4` at 5.1–6 for seated shoulders framing a stage. Then study `/workspace/ref/ps2_refstyle.mp4` and siblings 2–6. Prioritise 5 at 38–40 for the blink before a sideways glance and 6 at 4.2, 6 and 10.9 for hair, cloth and a seated man handling a prop while talking.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

Keep the approved painted style-1 look. Match `films/part18.mp4` frames 112–215 for the leads and 410–490 for hand contact against `reference/manifest.json`. Build depth with amber rail bulbs, worn lacquer, velvet and a cool rim separating dark sleeves. Keep skin warm, eyes clear and the bill readable on a phone. Use adult cabaret staging throughout. No nudity, explicit moves or isolated body crops. Write an original club groove with a break for the drop and room for leather, cloth and distinct hand strikes.

Use `engine/ensemble/furniture.py` and `hands.py` for seating and grips. Test the spin, planted landing, glass clearance, card transfer, wallet hinge, thumb, lapel entry and palm contacts in motion from two angles. Check actual contact frames against Foley, prop ownership through cuts and eye targets. Save matched proofs. Watch the payoff muted at phone size. The expected tip and its retreat must both read without a caption.

Apply the single gate in `CONTRACT.md`. Stop at the checked candidate until the user explicitly approves its exact full SHA-256 in chat. Keep guides untouched and drafts in checks. Only after approved master verification, at exit 10 before delivery, complete `episodes/part24/EPISODE.md` starting with `# Part 24` and update Continuity facts in `FILMMAKING.md` with latest episode, archived script, master SHA-256, ending, story state and source commit. Resume the same release. Series index and planning number stay separate.

## Reusable production instructions

Use the directed workflow from shot one. After the required reads and Git check, run `corner fork 24` and read `DIRECTING.md` and `CONTRACT.md`. Write `episodes/part24/cues.json`, keep custom blocking in `episodes/part24/blocking.py` and draw the compiled performance in `episodes/part24/staging.py`. The CLI runs the parallel movie pipeline automatically. Open the graphics context in `stage` and pass `readback` through `draw`. Use `**actor / id** Caption` in SCRIPT.md, voices.json, the shared cast and the mix.py and craft.py hooks. Run `corner build 24 voices`, audition with `corner direct 24 take ID` and lock with `corner build 24 approve`. After locking takes use `corner build 24 prep` and `corner direct 24 preview ID`. Keep all independent checks. Review the workprint before the automatic candidate verification. Inspect `corner evidence 24 --check-audio`, `corner ratchet 24` and the full movie.

Use `episodes/part24/` for this episode and `library/` for shared assets. Check `episodes/part24/EPISODE.md` for the episode number. Follow `/workspace/corner/CONTRACT.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
