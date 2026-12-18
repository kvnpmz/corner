Make The Corner Part 17 in /workspace/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 17

## Episode specifics

**Working title** • Four Stars

Marv is a real secret agent who drives rideshare on the side. On the ride home from the airport he interrogates Gus about yesterday’s rating. Each question makes a better case for the missing star. Play the espionage straight and let the rating hurt. Give Instagram viewers a fast, slightly wicked two-hander that also plays cleanly on YouTube and TikTok. The darkest joke is reported speech. No threats, weapons, distress, explicit language or dangerous driving stunt.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

Frame 0, already flying down a clear airport expressway. Tight through the pink coupe’s windshield on Marv at the wheel, a stripe of sunlight moving across his lapel. Eyes on the road, he exclaims **“Four!”** One controlled, raised, wounded word, clean onset and headroom. As it dies, widen just enough to catch Gus looking over. No card, pickup breath or other sound.

Through frame 59, samples 0–95,999 per channel, only that word, its natural decay and deliberate silence. Keep all other stems at digital zero. Allow AAC guard time beyond frame 60 / sample 96,000 before the next cue. Check picture, captions, events, isolated take, stems, float sum, 24-bit PCM and decoded AAC across both sides of the boundary. Compare attack, active level, tail and true peak with normal speech.

### Story and performance

Keep the hook, “One.” and the exchange from “quiet ride” through the last word exact. Elsewhere trim for the actors’ rhythm. Say “stars” as a rating, Prague as “Prahg” and “rideshare” as one word. If Prague trips the voice, drop “in Prague.” Timing below is a starting point.

1. **2–10 s.** G “Four what?” M “Stars, Gus. I got you to the airport in eleven minutes yesterday. You gave me four stars?” G “I thought reviews were anonymous.” Bring up tire hiss and a spare original spy groove under the exchange.
2. **10–20 s.** M “I found a double agent in Prague with half a fingerprint.” G “How many rides did you give yesterday?” Stay on the driver as the road slides past. His jaw works once. M “One.” Let the bass miss a beat.
3. **20–31 s.** G “You’re a secret agent. Why are you driving rideshare?” M “The agency pays for the car.” Swing low alongside the whole pink fastback as it pulls through a broad bend. Let the engine climb, then cut inside. M “I pay for gas.”
4. **31–41 s.** G “You really wanna know?” Two discreet tones in Marv’s earpiece. His face goes utterly calm. M “Control, the ambassador’s clear. Pull the decoys.” Click. In the same breath, suddenly vulnerable, M “Was it the mints?” Give Gus time to decide to tell him.
5. **41 s to cut.** Drop the score. G “Marv, I picked ‘quiet ride.’” M “Oh, God. Was it the guy in the trunk?” G “No. He texted me.” M “What’d he say?” Gus turns just his eyes toward Marv and quotes the text in his own tired voice. G **“Does this guy ever shut up?”**

End in a windshield two-shot. Marv starts to answer, catches himself and closes his mouth. For once Gus gets a quiet ride. Hold just long enough to see his shoulders ease over the road sound. Hard cut. No extra line, phone insert, trunk reveal or mission cliffhanger. Time the quoted message to Gus’s delivery in the separate captions.

Write next/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `films/part16.md` and `/workspace/archive/corner/part16/part16/SCRIPT.md` and verify `films/part16.mp4` against its recorded SHA-256 `b30ceb25d219a039100949eab08886147ed829e88288dd84f5381e5f1dd08bf8`. Watch frames 1288–1547 with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

Claire is still in Marv’s arms when she says “We’ll take the stairs” and smiles. Study the nod, reply and hold for comic timing only. Start fresh. No campus, romantic, wedding, car or earlier agent plot carries over. Yesterday’s fare exists entirely within this sketch. Today only the two men occupy the car. The hatch stays shut and silent.

### Cast and reference direction

- Marv (M, Pocket `jean`) wears a midnight-blue suit, white shirt and discreet earpiece. Gus (G, Pocket `javert`) wears plum check over cream. Both wear seat belts. No third voice. Let Marv’s precise professional delivery collapse into customer-service anxiety. Gus barely moves until he has the upper hand.
- Study `/workspace/ref/profiles/cornfake_ai/` first. In the `cornfake_ai - ` files use Venezuela `Dg3MiBPyK3M.mp4` at 7.7–9.3 s for layered gestures and 9.4–10.5 s for moving road depth, Spain `DgstsqTSXoO.mp4` at 7.3–8.8 s for leafy framing and Brazil `Dg2YB_LIGn8.mp4` at 5–6 s for warm faces under trees.
- Review all six `/workspace/ref/ps2_refstyle*.mp4` clips. Prioritize 3 at 21–23 s for cabin to exterior, 5 at 38–40 s for the blink before the sideways look and 6 at 4.2, 6 and 10.9 s for hairline, locks, cloth and mouth shapes. Keep the performances original.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

**Car and acting.** Use the supplied `next/media/coupe.py`, `rig.json` and baked car assets. Read `next/media/README.md`. Watch `next/media/checks/motion.mp4` at frames 0–73 for roll, 74–127 for steering and 128–180 for glass. Preserve the pink paint, round lamps, brown stitching and low silhouette. The proof seats Gus at the wheel in a fixed pose. Pass `cast=""` to `coupe.layers` and add live rigs from `library/cast/`. Adapt `next/media/seat_cast.py` so Marv drives at local X +0.370 m, Gus rides at −0.370 m and +Z is forward. Refit both bodies. Feed the same live poses to both passes of `through_glass`. Derive spin from distance travelled, translate the root separately and keep hands planted through steering. Prove tire contact, grips, belts, feet, knees, roof clearance and gaze through the bend from multiple angles. Sell speed with close hedges sweeping past a slow skyline, a steady travel direction and moving reflections clear of the eyes.

**Faces.** Compare Gus at Part 16 frames 1358–1404 and Claire at 1493–1528. Both used the portrait wash in `/workspace/archive/corner/part16/part16/characters/gus.py`. In the episode-local adaptation reduce Gus’s wash amplitude 15% by changing the multiplier on `marks - 1` from 1.28 to 1.088. Keep seed and underlying paint fixed. Compare matched moving close-ups in sun and shade, including through glass. Tune within 10–20% if needed. Preserve brows, lips, cheek planes, hair and cloth. Leave Marv’s stubble intact.

**Foliage.** Under `/workspace/archive/corner/early/characters/marv/` study `media/tex/hedge_card.png`, `kit/hedgepaint.py` and `Hedge()` in `edit.tsx`. Recreate the broken olive edge, chunky brushwork and 0.5 alpha cutout in ModernGL. A hedge may use one card. Every tree needs crossed, two-sided painted cards in an X or T/plus arrangement, distinct leaf silhouettes, sky gaps and painted 2D trunk and branches. No balls, single-plane trees or solid trunks. `engine/look.py` uploads RGB via `plain`. Supply a separate mask or an RGBA path and respect the cutout in depth as well as colour. Check the prepass, card orientation and windshield. Review a fast pass and a slow angle change for shimmer, popping, seams and false rectangular shadows.

**Production checks.** Use only `/workspace/corner/engine/` live. From the project root with the workspace venv first, `corner fork 17 --from 16 --dry-run` previews five missing wiring files. Use `corner fork 17 --from 16` for that wiring and adapt the cast and tests. A skipped suite is a gap. Preserve the existing coupe and `next/listen.py`. Require both forced probes and actual episode tests in `corner verify 17 --only standard,episode`. Check the encoded punchline, final silent mouth closure and matched proofs at phone size and full resolution.

**Sole release gate.** Follow `PRODUCTION_RULES.md`. Stop at the checked candidate and show both paths and the full SHA-256. Only explicit user approval in chat naming that exact full SHA-256 unlocks release. A new render needs a fresh hash and approval. Until then leave the card, series state and both guides unchanged. After rechecking the approved bytes and verifying the promoted master, at exit 10 before delivery, finish `next/EPISODE.md`, update `films/series-state.md` and the Continuity facts block in `FILMMAKING.md` with Part 17, `../archive/corner/part17/SCRIPT.md`, master SHA-256, ending, standalone story state and source commit. Advance only the number in the first sentence of `PLAN_NEXT.md` to 18. Resume the same release command.

## Reusable production instructions

Use `next/` for this episode and `library/` for shared assets. Check `next/EPISODE.md` for the episode number. Follow `/workspace/corner/PRODUCTION_RULES.md` to the letter for the shared process, commands, waiting rules, evidence, the Tier 1 SHA gate and Tier 2 release.
