Make The Corner Part 19 in /workspace/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 19

## Episode specifics

**Working title** • Cover Me

Marv is already on a mission to collect microfilm from a florist when Control changes the handoff. Someone is photographing them. Marv has to pass for a movie star for about half a minute. Gus takes “Just back me up” very seriously.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

Frame zero, through the moving pink coupe’s windshield. Striped awning shade slips across Marv’s eyes as they snap up to a balcony. **M / duck** Duck! One clean, raised command with headroom. Gus folds down as far as his belt allows. Marv stays conspicuously upright. Glimpse a long black barrel turning their way between geraniums. Keep its owner hidden for now.

At 30 fps and 48 kHz give frames 0–59, samples 0–95,999 per channel, to “Duck!”, its natural decay and silence. No lead breath, card, road, radio, effect, music or other voice. All other stems digital zero. Earliest next sound at frame 60, sample 96,000. Allow extra codec guard. Check picture, caption, events, take, stems, float sum, 24-bit PCM and decoded AAC across both edges. Compare active level and true peak to normal speech. Report monitoring limits.

### Story and performance

Lock the hook, the recognition exchange and Gus’s final answer verbatim in speech and captions. Pronounce “microfilm” as MY-kroh-film. Repair diction with alternate takes. Keep “I do porn.” casual, in one breath, like “I sell cars.” No pause before the noun, wink, bleep or musical accent. Keep the innuendo verbal and the swearing light. Adjust supporting lines and these approximate windows to the takes.

1. **2–9 s.** The coupe settles at the flower stall. Once stopped, Marv parts his jacket. Tight on his right hand closing on the painted pistol in its holster. Control in his right ear, “It’s a camera, Marv.” Reverse to a photographer raising the long lens to his eye. Establish a clear angle through the windshield from a low balcony ahead. Marv lets go. “Shit. They’re watching the drop.”
2. **9–21 s.** Control, “Change of plan. The florist put the microfilm in a pen. She’s going to ask for your autograph.” Pick out a fat red pen clipped to her order pad as she leaves the stall. Only Marv hears Control. He looks down beside him. “Gus, I’m a movie star.” Blond hair rises into frame, then eyes. Gus, “How long was I down there?” Marv, low, “Just back me up.”
3. **21–32 s.** At the open driver’s window the florist plays a fan for the balcony. “You look familiar. Do I know you?” Marv, “I do porn.” Stay wide enough to catch Gus deciding whether he heard that right. She blinks once, looks down the length of the pink hood and recovers. “I knew I recognized the car.”
4. **32–43 s.** “Would you sign this?” She braces the pad on the sill and offers the red pen. Match Marv’s earlier reach on the pistol to his fingers taking the pen. One extravagant looping signature. She draws the pad away. He clips the pen inside his jacket. From the balcony it reads as a fan getting an autograph. From inside we see exactly who kept the pen.
5. **43–56 s.** She leans just enough to see past Marv. “And you?” Gus, perfectly helpful, “I’m his stunt double.” She looks back at Marv, genuinely curious now. “What does he need a stunt double for?” Give Gus time to meet her eye. “Anything over thirty seconds.”

End through the long lens. Gus holds a pleasant publicity smile. Marv keeps smiling for the picture while his eyes cut sideways at Gus. One shutter clack catches him there. Hard cut on live motion. The drop worked. Leave the photographer’s identity and the contents of the film alone.

After the opening, let tyres on setts, a passing scooter and market murmur place us. Give Control a close, clear handset sound. A small original plucked spy rhythm can carry the approach. Lose it when the florist asks the question. Let pen scratch and the final shutter play against ordinary street life.

Write episodes/part19/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `films/part18.md` and `../archive/corner/part18/SCRIPT.md` and verify `films/part18.mp4` against its recorded SHA-256 `40ccc192822edff24d5926ed3a064a5f2addb1c5882992f848ece7a514c9f40d`. Watch frames 1351–1671 with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

At 1558–1671 Gus peels his egg on screen left. Marv drives on screen right, left hand on wheel, two fingers at his right ear. “Control.” at 1627–1641 gets no reply before the road sound cuts. This is a later afternoon assignment. Leave the bus, egg and ticket behind. Keep both belted, Gus in plum check over cream and Marv in his midnight-blue rental tux, white shirt, black bow and red square.

Use root `engine/` as the sole live engine. Keep changes in `episodes/part19/`. Consult Part 18’s archived `layout.py`, `acting.py`, `characters/tux.py` and `staging.py` for fit, hands and glass only. Declare `{"pink_coupe":"v1"}` in `episodes/part19/assets.json`. Import `pink_coupe`, use `cast=""` and seat the live actors. The baked pair are reversed. Marv drives at car X +0.37 m, Gus at −0.37 m. Pull alongside the left curb of a one-way street. Omit only `glass_L` for the open window. Keep the brown cabin, round lamps and NO PLNS plate.

Match Part 18 frames 908–930 for cuff and gun. Use `engine/marv_pistol.py`, its `inputs()` and `upload(scope)`, and `marv_pistol.draw(batch, asset=marv_pistol.PROP)`. The pistol stays holstered throughout. No firing take, extra arm, flash or gunshot.

### Cast and reference direction

Keep M and G on Pocket `jean` and `javert`. Cast two distinct adult women. Control (K, Phonon `Hadley`) is voice only, calm and a step ahead. The florist (L, Phonon `Bryony`) has a warm, brisk delivery, blunt dark fringe, strong nose, moss-green apron and rolled ivory sleeves. She saves the cover with the car line. Declare both in `cues.json`, `craft.CAST` and `voices.json` before takes. Keep K out of the visible cast. Keep the photographer silent.

Study the moving meals first in `/workspace/ref/profiles/cornfake_ai/` under the `cornfake_ai - ` prefix. Use Venezuela `Dg3MiBPyK3M.mp4` at 7.7–9.3 s for hands against readable faces, Spain `DgstsqTSXoO.mp4` at 0–1 and 6.3–8.8 s for traffic, balconies and overlapping gestures, Brazil `Dg2YB_LIGn8.mp4` at 5–6 s for broken light. Review all six `/workspace/ref/ps2_refstyle*.mp4` clips. Prioritize 2 at 10–11.2 s for street depth, 5 at 38–40 s for the blink before the sideways glance and 6 at 4.2, 6 and 10.9 s for hairline, locks, mouth and cloth.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

- **Faces.** Match Marv and Gus on every newcomer, right down to the extras. Compare Part 18 frames 112–215 with the smoother scalp and cheeks at 216–293. Use the shared ensemble’s painted planes, broken brow and lid edges, clustered hair, grainy skin colour and coarse woven cloth. Carry the paint around the temples into shadow. Keep highlights small. Aim for roughly 7,500 triangles per principal and much simpler background figures.
- **Coupe.** Compare Part 18 frames 1161–1198 and 1351–1429 with `../archive/corner/part18/media/checks/motion.mp4` at 0–6 s for bodywork. Keep `library/vehicles/pink_coupe/v1/` read-only. In the episode shader give paint ID 40 visible, UV-locked blocks of rose and coral, dry brush edges, dusty lower panels and broken highlights. Match the scale of Gus’s weave while keeping enamel distinct. Protect the glass, trim, lamps and faces. Avoid screen noise and sliding grain.
- **City.** Study `films/part1.mp4` at 360–869 for the curb, walkers and long shopfronts, then 930–1319 for the street framed above the car. Let one moving three-quarter view show the whole pink coupe arriving. Carry the same dense European street through every window. Layer scuffed bollards and flower buckets, shoppers threading past a delivery van, a scooter overtaking, parked compacts and cross traffic. Recede through uneven shutters, balconies and patched plaster to a bend closed by older roofs and a bell tower. Keep movement going in the distance during the dialogue.

Prove the duck, belt tension, wheel grip, holster clearance, balcony sightline and pen transfer in moving multi-angle tests. Check the nib against the growing ink stroke, the pad staying with the florist and the pen staying with Marv. Compare matched full-resolution turns of all three faces in sun and shade, stock and repainted hood and door in motion, and street depth through the windshield. Inspect the encode at phone size for shimmer, skating feet, looping traffic and disappearing extras. Watch silently for the false alarm, transfer and wounded smile. Listen without picture for the timing of both punchlines.

Apply the single release gate in `CONTRACT.md`. At the checked candidate show both paths and the full SHA-256, then stop until the user explicitly approves that exact full SHA-256 in chat. Keep findings and the guide draft under `episodes/part19/checks/`. Until approval leave `FILMMAKING.md`, `PLAN_NEXT.md` and the forked episode stub untouched. Only after verifying the approved master, at exit 10 before delivery, complete `episodes/part19/EPISODE.md` and update the Continuity facts block in `FILMMAKING.md` with latest episode, `../archive/corner/part19/SCRIPT.md`, master SHA-256, ending, story state and source commit. The series index and planning number are separate from release.

## Reusable production instructions

Use the directed workflow from shot one. After the required reads and Git check, run `corner fork 19` and read `DIRECTING.md` and `CONTRACT.md`. Write `episodes/part19/cues.json`, keep custom blocking in `episodes/part19/blocking.py` and draw the compiled performance in `episodes/part19/staging.py`. The CLI runs the parallel movie pipeline automatically. Open the graphics context in `stage` and pass `readback` through `draw`. Use `**actor / id** Caption` in SCRIPT.md, voices.json, the shared cast and the mix.py and craft.py hooks. Run `corner build 19 voices`, audition with `corner direct 19 take ID` and lock with `corner build 19 approve`. After locking takes use `corner build 19 prep` and `corner direct 19 preview ID`. Keep all independent checks. Review the workprint before the automatic candidate verification. Inspect `corner evidence 19 --check-audio`, `corner ratchet 19` and the full movie.

Use `episodes/part19/` for this episode and `library/` for shared assets. Check `episodes/part19/EPISODE.md` for the episode number. Follow `/workspace/corner/CONTRACT.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
