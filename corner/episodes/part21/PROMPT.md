Make The Corner Part 21 in /workspace/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 21

## Episode specifics

**Working title** • Wait for the Flush

Marv has to plant a listening device without making a sound. The man on the next toilet gives him all the cover he could ever want. Play it as a competent spy doing the hardest thing he’s ever done. He can handle the noise. The smell takes a second to get there.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

Frame 0, already moving. Through the pink coupe’s windshield, Gus leans into his headset mic, eyes tracking someone past the parked car. Empty driver’s seat. Gus alone at sample 0, **“Incoming!”** One crisp, raised warning to his partner, stress on IN. No wink, windup, breath, sting or title. Let his eyes carry us to the tan case crossing the glass as the word dies away.

Keep frames 0–59 and samples 0–95,999 per channel to that one take, natural tail and silence. Digital zero on atmosphere, Foley and music. Earliest other sound at frame 60, sample 96,000. Aim for frame 64 to guard against AAC pre-echo. Set `ISOLATED_UNTIL=96000`. Check script, event, caption, picture, isolated take, stems, float sum, PCM24 and decoded AAC. Inspect the attack, tail, guard and both sides of frame 60. Compare active level with Gus’s normal speech, check true peak and preserve headroom.

### Story and performance

Keep “Incoming!”, “Gus, this thing clicks.” and “Wait for the flush.” exact. The other lines can contract for a natural read. Only Gus and Marv speak. Give the last two thirds to physical comedy. These are playing times, adjustable around the takes and the laughs.

1. **The job, 2–12 s.** A low three-quarter view past the pink hood follows a discreet hotel courier carrying a tan hard case with brass corners. Gus, back at conversational volume, “Courier. Tan case. He’s going in.” Cut to Marv’s unruffled face. “I’m in position.” Widen on the last word. He’s sitting fully dressed on a closed toilet lid, knees drawn up, polished shoes tucked out of sight. Gus in his right ear, “Bug the case. If he hears you, he walks.” Marv shows us the little spring clip on his telescoping applicator. “Gus, this thing clicks.” Gus considers it. “Wait for the flush.” Perfectly sensible advice.
2. **Next door, 12–20 s.** The restroom door swings shut. From here Marv must stay undetected. No more words, audible gasp, gag or answering grunt. At tile height, the courier’s oxblood shoes pass, turn and plant in the adjoining stall. Bolt, case set down, belt buckle settling, seat taking weight. Place the case’s metal foot just beyond the gap. Marv lowers the bug to it. Establish the loose end of the toilet roll hanging straight down beside his cheek as he leans in.
3. **Too short, 20–28 s.** A little exploratory fart. Marv starts to squeeze. It stops. So does his thumb. One startlingly heavy plop, then a much smaller one. Just his eyes move. He regains his professional expression. In the quiet the paper drifts towards him. A tiny test sniff played entirely in the face. His lower lids pinch, his throat works and his free hand seals his nose. Keep the other hand rock steady.
4. **Cover, 28–39 s.** A long, uneven, ripping fart breaks into several heavy drops hitting water. He nearly loses his grip, then uses the loudest stretch to snap the bug onto the case. Show the empty tip withdrawing and the bug staying put. Cut once to Gus pressing a headphone cup closer to hear the new feed. A second, much deeper blast makes him lift it straight off his ear. Back to Marv in the very same sound. He has nowhere to take his head.
5. **The courtesy flush, 39–55 s.** Marv’s shoulders are trembling. A flush at last. The paper settles. He lets go of his nose. Below the divider those shoes haven’t left. They shuffle a little farther apart. A tiny, exquisitely polite squeak. Hold on Marv. The paper starts to lift towards him again. He knows what that means now. With the last air in his lungs he very carefully blows it back. For one beautiful beat it works. He has to breathe in. The paper swings straight back at his nose. His eyes water, his whole torso bucks once and a hand catches the scream before it gets out. Hard cut on that silent convulsion.

Let us see the paper, lips and eyes together through the last exchange. Give the audience time to discover what he’s trying. The bug is live, his cover holds and the courier is still seated. End there. No identity reveal, phone gag, blame, explanation or line over the cut.

Write episodes/part21/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `films/part19.md` and `../archive/corner/part19/SCRIPT.md`. Verify `films/part19.mp4` against `38a316e47e375a3de3f6a989d4da570fdb98879110dc060b1b1456c86ab9fe73`. Watch frames 1473–1671 with sound, then silently. Viewing ranges are zero-based inclusive, JSON ends exclusive. Gus offers to double for “Anything over thirty seconds.” Both belted at the left curb, Gus smiling on screen left, Marv at the wheel on the right. At 1634 the lens singles out Marv. The smile stays, the eyes cut left, one shutter clack around 1653, cut on motion. Borrow the separation between mouth and eyes.

Part 19 was the latest release at planning. Part 20 was in production. If since released, check its card, archived script, master hash and ending too. Keep Part 21 a separate assignment at a hotel. Leave Part 20’s work and Git changes alone. The florist kept the signed pad, Marv pocketed the red microfilm pen and his pistol stayed holstered. Leave the photographer and film contents open. No link to this courier. Part 15’s simulated sounds and listening room stay in that story. See `films/part15.mp4` at 239–419 and `../archive/corner/part15/part15/locations.py` for porcelain and brass proportions only. Build two adjoining stalls here.

### Cast and reference direction

Marv (M, Pocket `jean`) in midnight-blue tux, white shirt, black bow, red square and right earpiece. Gus (G, Pocket `javert`) in plum check over cream, belted in the passenger seat with a monitoring headset. Silent adult courier in tobacco wool, oxblood shoes, tan case. Establish him in passing. Once inside, only shoes, hems and case below the partition. Keep all bodily business off camera.

Study the moving meals under `/workspace/ref/profiles/cornfake_ai/` first. `cornfake_ai - Dg3MiBPyK3M.mp4` at 7.7–9.3 s for a large hand below readable faces, `cornfake_ai - DgstsqTSXoO.mp4` at 7.3–8.8 s for overlapping background action and `cornfake_ai - Dg2YB_LIGn8.mp4` at 5–6 s for broken light. Review all six `/workspace/ref/ps2_refstyle*.mp4` clips. Prioritize the low shoe entrance in `ps2_refstyle.mp4` at 13.4–15.2 s, the blink before the sideways look in 5 at 38–40 s and the hairline, cloth and jaw in 6 around 4.2, 6 and 10.9 s.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

Match Part 19 in motion at 65–123, 792–885 and 1118–1169. Keep the brushed pink paint, round lamps, dark lower reflections, readable tan cabin and layered street. Declare `{"pink_coupe":"v1"}` in `episodes/part21/assets.json`. Use `engine/pink_coupe/` with `library/vehicles/pink_coupe/v1/` and `cast=""` for the car, then stage live Gus. Study `../archive/corner/part19/` files `staging.py`, `staging.glsl`, `rue.py`, `characters/dinner.py` and `characters/market.py` for glass, paint, walkers and tailoring. Use root `engine/` alone. Keep adaptations episode-local. Give even the porter and passing guest the leads’ faceted hair, painted faces, cloth, light and planted weight. Vary silhouette and pace. Compare all three supporting figures against Gus in the same light.

Warm window light on cream tile, bottle-green partitions, worn brass and a strip of light under the doors. Keep the neighbor on screen right in Marv’s frontal shots. Frame his face against a quiet panel with the white paper in profile. Hinge the loose sheet from a real roll within blowing distance. Let it curl, lag and fall under gravity. No stink graphics. Test the seated reach, concealed feet, thumb travel, single clip transfer, headphone contact and final puff in motion from two angles. Check clearances, eyelines and continuity across every cut. Use silent acting controls for the near-gag. Preserve recorded mouth channels.

Build original Foley with distinct flutter, weight, water impacts and short tile reflections. Keep it funny at ordinary playback level and in mono. Carry the click under the rip, then briefly narrow the sound to Gus’s headset before returning to full room sound. Drop any original spy score at the restroom door. Protect the quiet after the squeak. Check the click against contact within one frame and confirm no Marv vocal after entry. Compare two timings of the last breath. Watch muted for the smell, listen blind for the false finish, then review together. Planning verified decoded audio timing against the mix and captions. Playback was unavailable here. Record actual monitoring limits and comparisons in `episodes/part21/checks/review-notes.txt`.

**Sole release gate.** Follow `CONTRACT.md` Tier 1. Stop at the checked full-resolution review candidate and present its path, sidecar, exact full SHA-256, runtime, checks and limitations. Only explicit user approval in chat naming that exact full SHA-256 unlocks Tier 2. Silence, praise and take locks grant nothing. A changed candidate needs fresh review and approval. Keep the proposed card and facts in `episodes/part21/checks/guide-draft.md` only. Until approval leave the stub and both guides untouched. Recheck the approved bytes and follow Tier 2 without re-encoding. Only after master verification and before delivery, at exit 10, complete the 15-line `episodes/part21/EPISODE.md` starting with `# Part 21` and update the Continuity facts block in `FILMMAKING.md` with latest episode, `../archive/corner/part21/SCRIPT.md`, master SHA-256, ending, story state and source commit. Commit guide edits separately and resume the same release command. Leave the series index and planning number independent of release.

## Reusable production instructions

Use the directed workflow from shot one. After the required reads and Git check, run `corner fork 21` and read `DIRECTING.md` and `CONTRACT.md`. Write `episodes/part21/cues.json`, keep custom blocking in `episodes/part21/blocking.py` and draw the compiled performance in `episodes/part21/staging.py`. The CLI runs the parallel movie pipeline automatically. Open the graphics context in `stage` and pass `readback` through `draw`. Use `**actor / id** Caption` in SCRIPT.md, voices.json, the shared cast and the mix.py and craft.py hooks. Run `corner build 21 voices`, audition with `corner direct 21 take ID` and lock with `corner build 21 approve`. After locking takes use `corner build 21 prep` and `corner direct 21 preview ID`. Keep all independent checks. Review the workprint before the automatic candidate verification. Inspect `corner evidence 21 --check-audio`, `corner ratchet 21` and the full movie.

Use `episodes/part21/` for this episode and `library/` for shared assets. Check `episodes/part21/EPISODE.md` for the episode number. Follow `/workspace/corner/CONTRACT.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
