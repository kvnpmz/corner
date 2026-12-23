Make The Corner Part 25 in /workspace/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 25

## Episode specifics

**Working title** • Feel the Burn

Special agent Marv is home on his birthday, doing push-ups in full black tie to a personal trainer's video on a laptop on his bedroom floor. When the trainer rips his client's clothes off, which we only hear, Marv says “Okay” and gets out the lotion. Gus walks in singing with a cake, then shows him the target. It's the same trainer. That evening, parked outside the client's house, the same move in her window brings the lotion straight back out. The pistol on the dash gets no reaction from Gus. The lotion does. Marv plays every beat in total earnest and Gus is flat and unshockable. Nobody ever says what the lotion is for. Keep it YouTube and TikTok safe. The video and the window stay unseen and the joke stays implied.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

From frame 0, low on the bedroom carpet behind the open laptop. Its lid faces us and its screen faces Marv, so all we ever get is cool, flickering light on his face. Marv, in his tux and polished shoes, locks out the top of his first push-up and announces it like a personal best.

**M / one** One!

One clear, raised word at frame zero, strained and proud. Hold him at the top, arms trembling, through the silence.

Only that word, its natural decay and silence in frames 0–59, samples 0–95,999 per channel at 48 kHz. No pickup, breath, grunt, laptop audio, rustle, title or score. All other stems digital zero. Frame 60, sample 96,000 is the earliest entry. Target 64 for codec margin. Check picture, caption, events, isolated take, stems, float sum, 24-bit PCM and decoded AAC for attack, tail and leakage across both edges. Compare active level and true peak with normal speech. In planning, three Pocket `jean` readings of “One!” all came back from Parakeet as “One”.

### Story and performance

Keep these exact: “One!”, Marv's narration “I'm a special agent. I need to stay in shape. So I'm working out.”, both of Marv's “Okay.”, his thought “He's doing the same move from that video.” and Gus's last line “Put the lotion down, Marv.” Gus sings the first line of the public-domain “Happy Birthday to You”. The rest is working dialogue. Trim setup first and protect the waits. The narration and the thought in the car are Marv's inner voice, close and dry, lips still. Everything else is spoken aloud. Nobody plays for a laugh.

Pocket TTS speaks but does not sing. Build the sung line locally in `episodes/part25/` from Gus's own `javert` takes by tuning each syllable to the melody. The engine has no pitch tool, the venv has numpy and scipy but no librosa, pyworld or rubberband, and ffmpeg offers only asetrate and atempo. If the tuned line sounds robotic or stops sounding like Gus, he speak-sings it slow and flat, which suits him. Either way the song dies on “you”.

1. **Workout, roughly 2–13 s.** Marv lowers himself very slowly while his inner voice explains, “I'm a special agent. I need to stay in shape. So I'm working out.” From the laptop's small speaker, over a tinny aerobics loop, the trainer, “Feel the burn!” Marv grits his teeth and obeys. The trainer again, “Now let's lose the layers!” A long fabric rip. The client, delighted, “Ooh!” Marv freezes halfway down as the light on his face changes.
2. **Okay, 13–20 s.** He considers the screen. “Okay.” Down on one knee, he takes a small unlabelled white lotion bottle from his trouser pocket, flicks the cap and shakes it upside down over his open palm. Nothing. Harder. One wet splutter and a dollop lands. The laptop plays on.
3. **Birthday, 20–28 s.** The door swings open. Gus stands in the hall light with a small iced cake, one lit candle under his chin, singing, “Happy birthday to you.” Marv springs straight to his feet, lotion hand whipped behind his back. The song dies. The flame leans in the draught and recovers. Hold the look between them.
4. **Mission, 28–37 s.** Gus, as if nothing happened, “We've got a mission. Right now.” Cake balanced on one palm, he holds up his phone with the other. A grinning man in a lime tank top gives a thumbs up. “This is the target.” Marv's eyes go to the photo, down to the laptop at his feet and back. “Never seen him before.” From the floor the same voice, “Feel the burn!” Gus looks down at the laptop. Marv closes the lid with the toe of his shoe. Cut.
5. **Stakeout, 37–50 s.** Blue-hour evening on a narrow old-town street. The pink NO PLNS coupe is parked across from the client's house, both men belted, Marv at the wheel. A ground-floor window glows behind a sheer curtain. Two silhouettes, the trainer and his client, are stretching. Marv watches, very professional. His inner voice, “He's doing the same move from that video.” The trainer's silhouette reaches for her top. Cut to Marv before anything comes off. “Okay.” His right hand slips inside his jacket and comes out with his pistol. He sets it on the dash with a solid clack. Gus doesn't react at all, eyes on the window. The hand goes back inside the jacket and comes out with the lotion bottle. Flick of the cap. He tips it over his palm for one shake.

Gus, still watching the window, doesn't turn his head. “Put the lotion down, Marv.” Hard cut just after “Marv”. No reply, rip or sting. Leave open what the trainer has done, whether Marv puts the bottle down and what happened to the cake.

Write episodes/part25/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `films/part22.md` and `../archive/corner/part22/SCRIPT.md` and verify `films/part22.mp4` against its recorded SHA-256. Watch frames 1280–1561 with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

The recorded SHA-256 is `e64249bdc9cbd78a62389835450534a6cbdbd037021a5e6218406c26b53eef1c`. Part 22 was the latest release at planning. Parts 23 and 24 were working slots staged for review. Check for intervening releases at production. Part 22 ends in Marv's kitchen. The seal breaks, the ginger tabby lands perfectly at the bowl, Marv sits on his backside with the tin upright and the cat ignores “Kitty?” until the lid ticks. This is a separate day, Marv's real birthday, in the same rented flat. Rebuild his bedroom from the `bed` and `quilt` views in `../archive/corner/part22/house.py`, with the teal quilt, terracotta plaster and warm ribbed carpet, and add a door to a lit hall for Gus's entrance. Leave Meatball out of shot. No callback to the made-up photo birthdays of Part 14. This is a fresh assignment, so leave earlier missions alone.

Use only root `engine/` live. Marv keeps his midnight-blue tux, satin lapels, white shirt, black bow, red square, polished shoes and quiet right earpiece via `engine/ensemble/tux.py` and `tux.earpiece(mesh, pose)`. He works out fully dressed. Gus wears plum check over cream via `engine/ensemble/gus.py` and is on screen in both places. The pistol is the painted prop in `library/props/marv_pistol/` through `engine/marv_pistol.py`. It comes out once, lies on the dash with its muzzle toward Marv's door and is never aimed or fired. The coupe is `engine/pink_coupe/` with `library/vehicles/pink_coupe/`. One lotion bottle serves both scenes. By the stakeout it lives inside his jacket with the pistol. The cake stays in the bedroom.

For the jacket reach watch `films/part20.mp4` frames 1406–1431, where Marv's right hand slips inside his jacket and comes out with the pistol. For seating, belts and dash contact watch `films/part18.mp4` frames 1351–1671, with Gus on the left and Marv on the right in the front view.

### Cast and reference direction

M uses Pocket `jean` and G uses `javert`. T, the personal trainer, uses English Phonon Russell, all pushy encouragement through a small laptop speaker. He appears only as a still photo on Gus's phone and as a silhouette in the window. Give him a huge white grin, a deep tan, a slick black quiff, a tight lime tank top and a whistle on a cord so the silhouette reads as him. C, his client, uses Phonon Zoey for one delighted “Ooh!” and appears only as a silhouette, in a loose sweatshirt with her hair up. Register both designs locally. Prove the trainer's photo and both silhouettes at phone size in matched neutral and evening light. In planning Phonon Russell read “Feel the burn!” and Parakeet heard it exactly. Gus's “Put the lotion down, Marv.” came back exact twice from `javert`.

Study `/workspace/ref/profiles/cornfake_ai/` first. In the filenames beginning `cornfake_ai - `, use `Dg2vaxRIGXs.mp4` at 5.1–6 s for seated shoulders framing a lit stage, here both men framing the window. Use `Dg3MiBPyK3M.mp4` at 7.7–9.3 s for a hand rising against live faces and `Dg2YB_LIGn8.mp4` at 5–6 s for foreground depth in broken light, here the laptop on the carpet. Then study `/workspace/ref/ps2_refstyle.mp4` and siblings 2–6. Use the first at 13.4–15.2 s for floor contact, 5 at 38–40 s for the blink before a sideways glance and 6 at 4.2, 6 and 10.9 s for hairline, cloth and a seated man handling a prop while talking.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

Keep the approved painted style-1 look in `STYLE.md` and `reference/manifest.json`. Match `films/part18.mp4` frames 112–215 for the leads' faces and 410–490 for hand contact. Light the bedroom by the laptop's cool flicker from below and one warm lamp. In the doorway let the hall light and the candle warm Gus's face from below. Outside, make it a cool blue evening with the curtained window as the only warm stage. We never see the video. We see the trainer's face only in Gus's photo. The window holds only soft silhouettes behind the sheer, and we leave before anything comes off. No nudity, no body crops and no hand anywhere near Marv's belt. Write an original tinny aerobics loop for the laptop that dies when the lid shuts and a small original spy pulse for the stakeout that drops out before the last “Okay.”

Carry the user's four look notes.
- Paint every new character, including the trainer's photo and both silhouettes, in the same hand-painted, grainy, textured style as Marv and Gus. Part 18's egg man looked too modern and 3D because `../archive/corner/part18/characters/eggman.py` blurred the head map, lowered the portrait strength and gave the face its own pale tag. Avoid all three.
- Fill the street with low-poly extras and props such as parked cars, a passing cyclist or dog walker, bins and lit windows upstairs, all with the same painted, textured, slightly pixelated finish.
- Give the pink coupe more pixelated, hand-painted texture like the men's clothing. It must not look clean and smooth.
- Make the street Episode 1's established, dense European city with character and atmosphere. Start from `library/set.glb`, `library/tex/` and the rigged walkers in `library/cast_old/`, and compare `films/part1.mp4` frames 330–899 and 900–1349.

Test early the slow push-up and the spring to standing with the hidden hand, the bottle's cap, shake and splutter against the palm, the candle flame through the door swing and the jump, the phone photo at phone size, the toe closing the lid, the jacket reach, the pistol settling on the dash and the bottle coming out of the same jacket. Check contact frames against Foley and prop ownership through cuts, with one bottle, one pistol and one phone. Watch the whole film muted at phone size. Gus's stillness while the pistol comes out must read with the sound off. Log workprint and candidate evidence by frame and sample, and any monitoring limits, in `episodes/part25/checks/review-notes.txt`.

Apply the single `CONTRACT.md` release gate. Stop at the checked candidate until the user explicitly approves its exact full SHA-256 in chat. Draft in `episodes/part25/checks/guide-draft.md` only. An unapproved candidate changes neither guide nor the episode stub. After approved master verification, at exit 10 before delivery, complete `episodes/part25/EPISODE.md` beginning `# Part 25` and update Continuity facts in `FILMMAKING.md` with the latest episode, `../archive/corner/part25/SCRIPT.md`, master SHA-256, ending, story state and source commit. Keep the series index and planning number separate.

## Reusable production instructions

Use the directed workflow from shot one. After the required reads and Git check, run `corner fork 25` and read `DIRECTING.md` and `CONTRACT.md`. Write `episodes/part25/cues.json`, keep custom blocking in `episodes/part25/blocking.py` and draw the compiled performance in `episodes/part25/staging.py`. The CLI runs the parallel movie pipeline automatically. Open the graphics context in `stage` and pass `readback` through `draw`. Use `**actor / id** Caption` in SCRIPT.md, voices.json, the shared cast and the mix.py and craft.py hooks. Run `corner build 25 voices`, audition with `corner direct 25 take ID` and lock with `corner build 25 approve`. After locking takes use `corner build 25 prep` and `corner direct 25 preview ID`. Keep all independent checks. Review the workprint before the automatic candidate verification. Inspect `corner evidence 25 --check-audio`, `corner ratchet 25` and the full movie.

Use `episodes/part25/` for this episode and `library/` for shared assets. Check `episodes/part25/EPISODE.md` for the episode number. Follow `/workspace/corner/CONTRACT.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
