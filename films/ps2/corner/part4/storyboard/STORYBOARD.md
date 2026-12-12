# STORYBOARD - Part 4: The Lift

**58.2 s / 1746 frames, 24 shots, 720x1280 at 30 fps.** Every cut changes height or lens; no two consecutive shots share both. Out of the club, into the car, one woman, two men, one favour.

Board image: `storyboard-part4.png` (schematic: figures and props projected through each shot's camera). Machine-readable: `storyboard.json`. Source of both, and of the scene's `../shots.json`: `../make_shots.py`.

## Story

Marv, alone in the booth, shouts one word at the last lights of the club: *Romance!* The room answers. Chairs are up, the pole is dark, Destiny is in her coat with a mop bucket, and both men are still sitting there. *"My shift's over. My ride's not coming."* Marv: *"I have a car."* Gus: *"It's my car."*

At the kerb Marv holds the passenger door with the seat tipped forward. It is a coupe: whoever rides in the back gets in first, and the gentleman has just given away his seat. Gus: *"She's not a door."* Marv: *"I'm being a gentleman."* Gus: *"You're being a passenger."* In the car she is up front in Marv's seat, and Marv is in the back, leaning in between them: *"Where do you live?"* *"Off the 90."* *"I meant in your soul."*

She changes the radio station. *"That was our song."* *"That was the club's song."* She asks to be dropped at her sister's: she is late for a fitting. Her sister's wedding is Saturday. She is the maid of honour. Marv, to nobody: *"We're going to a wedding."*

Then the favour. Her ex will be there with his new girlfriend. She needs someone. *"You'd be doing me a favour."* *"I'd be honoured."* *"You'd be doing me a favour."* Marv asks whether they should practise; Gus says he has been practising since the club. She gets out at the kerb: *"Saturday. Wear a jacket."* Marv, watching her go: *"I think she likes me."* Gus: *"She asked you to be a prop."* Marv, alone in the back behind her empty seat: *"A date."* Gus: *"A prop."*

## Why this and not the menu

The engine of the series is not that Marv gets upsold; it is that he is **sincere in a room built to sell the opposite of what he wants**. A laminated price list makes him a customer, and Part 3 already priced him. This part keeps him a believer and puts him in a car, where the only intimacy on offer is a lift home, and the only thing he is actually asked to do is stand next to a woman at a wedding for an afternoon, unpaid, as a prop.

That is also why the film leaves the club in the first third: the club has said everything it can say about him. The car says the rest.

## The hook: 0.0-4.8 s

A man looks straight down the lens and shouts **"Romance!"** — one word, no context, deadpan, the club's last lights behind him. Nothing tells you where he is. That is the hook: the word is absurd and you don't yet know why.

Shot 02 is the answer, and it is the laugh: chairs on tables, the pole unlit, a mop bucket, a woman in her coat — and two men still seated. It reframes the word from noble to pathetic in one cut. Then her line sets the plot going.

## Rules

- **Held poses, rigid motion.** One held pose per figure per shot: `sit_booth` | `stand_booth` (club), `sit_car` | `sit_rear_lean` | `stand_door` | `stand_kerb` (car and kerb). Each pose is a held clip on the rigged cast (see Assets). Nobody turns round: she faces front, Marv leans in from the back. No walking, no gestures, no lip-sync; every change of place happens across a cut.
- The only things that move on screen: the car (as Part 2), the door on its hinge, her hand as a rigid prop turning the dial (09), and a two-state jaw swap on Marv's lines in 01 and 24, driven by the VO envelope.
- In-car singles shoot from inside the cabin, under the 1.21 m roof; two-shots (07, 21, 23) shoot through the windscreen from the bonnet. Both are Part 2's grammar. `make_shots.py` checks this, Marv's crown against the roof, and that nobody stands in the swing of the open door.
- One exchange per shot, at about 4 words per second with 0.3 s spare. Five shots (03, 07, 21, 23, 24) carry two speakers.
- **No line is repeated inside the part** unless it is a declared motif, and none is reused from Part 3 at all (checked by `make_shots.py`).
- One silent insert (09, her hand on the radio dial). It is the only shot with no dialogue.
- 50 mm is the punch lens: *"I'm being a gentleman"*, *"Late for what?"*, *"My ex will be there"*, and *"A date."*


## Shot table

| # | name | in | dur | f | camera | poses | what is in frame | line |
|---|---|---|---|---|---|---|---|---|
| 01 | romance | 0.0 | 2.2 | 66 | EYE 40mm | marv sit_booth | Marv in the booth, deadpan, the last lights of the club behind him; he is shouting one word | MARV: Romance! |
| 02 | closing | 2.2 | 2.6 | 78 | HIGH 24mm | marv sit_booth, gus sit_booth, destiny stand_booth | The club at closing: chairs up, the pole dark, Destiny in her coat with a mop bucket, both men still seated | DESTINY: My shift's over. My ride's not coming. |
| 03 | a car | 4.8 | 2.4 | 72 | LOW 35mm | marv sit_booth, gus sit_booth, destiny stand_booth | Gus in the booth, not even looking up; his keys jingle off-screen on his line | MARV: I have a car. / GUS: It's my car. |
| 04 | the door | 7.2 | 2.2 | 66 | LOW 28mm | marv stand_door, gus stand_kerb, destiny stand_kerb | The kerb: door open, seat tipped forward, Marv in the gap holding the door, Destiny waiting behind it, Gus at the front wing | GUS: She's not a door. |
| 05 | gentleman | 9.4 | 2.0 | 60 | EYE 50mm | marv stand_door, gus stand_kerb, destiny stand_kerb | Marv in the door gap, hand on the door top, the tipped seat beside him, neon from the club behind | MARV: I'm being a gentleman. |
| 06 | passenger | 11.4 | 2.2 | 66 | HIGH 35mm | marv stand_door, gus stand_kerb, destiny stand_kerb | Gus from above, past Marv's shoulder, at the front wing, unimpressed | GUS: You're being a passenger. |
| 07 | where | 13.6 | 2.4 | 72 | EYE 35mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Through the windscreen: Destiny in Marv's seat, Gus driving, Marv in the back leaning in between them | MARV: Where do you live? / DESTINY: Off the 90. |
| 08 | soul | 16.0 | 2.4 | 72 | HIGH 40mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Marv from the dash, high, leaning in between the front seats | MARV: I meant in your soul. |
| 09 | the dial | 18.4 | 2.2 | 66 | HIGH 50mm | insert | Insert: her hand on the radio dial, one turn, the station sliding off the club's song | - |
| 10 | our song | 20.6 | 2.2 | 66 | LOW 40mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Marv in the back, low from the dash, between the seats | MARV: That was our song. |
| 11 | the club's song | 22.8 | 2.6 | 78 | EYE 32mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny in the front seat, street lights crossing the side glass behind her | DESTINY: That was the club's song. |
| 12 | sister's | 25.4 | 2.4 | 72 | LOW 24mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny, low from the dash, coat still on, Marv's face over her shoulder | DESTINY: Drop me at my sister's. I'm late. |
| 13 | fitting | 27.8 | 2.0 | 60 | EYE 50mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Marv, tight, between the headrests, genuinely puzzled | MARV: Late for what? |
| 14 | wedding | 29.8 | 2.2 | 66 | HIGH 40mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny from above the seat backs, coat buttoned, eyes on the road | DESTINY: Her wedding. Saturday. |
| 15 | maid of honour | 32.0 | 2.2 | 66 | LOW 35mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny, low, the street light rolling across the roof lining | DESTINY: I'm the maid of honour. |
| 16 | we're going | 34.2 | 2.4 | 72 | EYE 28mm | destiny sit_car, gus sit_car, marv sit_rear_lean | From the dash, wide: Marv leaning in between their two heads, to nobody | MARV: We're going to a wedding. |
| 17 | the ex | 36.6 | 2.6 | 78 | HIGH 50mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny, tight from above, eyes on the road, not looking at him | DESTINY: My ex will be there. With his new girlfriend. |
| 18 | a favour | 39.2 | 2.8 | 84 | LOW 28mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny, low and close, the offer being made | DESTINY: I need someone. You'd be doing me a favour. |
| 19 | honoured | 42.0 | 2.2 | 66 | EYE 40mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Marv between the seats, and the second he decides this is a proposal | MARV: I'd be honoured. |
| 20 | a favour | 44.2 | 2.8 | 84 | HIGH 35mm | destiny sit_car, gus sit_car, marv sit_rear_lean | Destiny from above, deadpan, the line said again | DESTINY: You'd be doing me a favour. |
| 21 | practise | 47.0 | 2.8 | 84 | LOW 40mm | destiny sit_car, gus sit_car, marv sit_rear_lean | All three through the windscreen, low: Destiny and Gus up front, Marv leaning in between them | MARV: Should we practise? / GUS: He's been practising since the club. |
| 22 | jacket | 49.8 | 2.6 | 78 | LOW 24mm | gus sit_car, marv sit_rear_lean, destiny stand_kerb | Destiny out first at the kerb, upright in the open door, coat closed, talking down into the car | DESTINY: Saturday. Wear a jacket. |
| 23 | likes me | 52.4 | 3.4 | 102 | HIGH 28mm | gus sit_car, marv sit_rear_lean | Through the windscreen, from the bonnet: Gus driving, the front passenger seat empty, Marv alone in the back | MARV: I think she likes me. / GUS: She asked you to be a prop. |
| 24 | a prop | 55.8 | 2.4 | 72 | EYE 50mm | gus sit_car, marv sit_rear_lean | Marv, close, alone in the back, past her empty seat; Gus is off-screen | MARV: A date. / GUS: A prop. |

## Frame arithmetic

```
66 + 78 + 72 + 66 + 60 + 66 + 72 + 72 + 66 + 66 + 78 + 72 + 60 + 66 + 66 + 72 + 78 + 84 + 66 + 84 + 84 + 78 + 102 + 72 = 1746 frames = 58.2 s
24 shots, 2.0-3.4 s each, 1 silent insert
```

## Sound

- **Radio A:** `audio/music/skyline_car_song.mp3` — car radio, the same station the club was playing. Diegetic, ducked under dialogue, from film 0.0 s (song 101.6 s, where Part 3's club PA left it) to **19.7 s**, where shot 09: she turns the dial, hard cut on the click (1.3 s into the shot).
- **Radio B:** `audio/music/neon_drive_bed.wav` — the next station, which the car lands on, from its head at 20.0 s to **55.8 s** (hard cut into shot 24). Two stations, one car; the song Marv calls *ours* does not survive the first ten minutes of the drive.
- **Room tone:** the club's murmur (01-03), the street at the kerb (04-06), then engine and tyre hum under the whole drive, ducked.
- **Effects:** chairs, mop, keys off-screen (01-03); a door slam on the cut into 23; a radio click and a station change 1.3 s into 09. No other sound in this part.
- **Dialogue:** TTS. Voices: jean (as Parts 1-3), javert (as Parts 1-3), eponine (as Part 3). Takes to `audio/vo/part4/sNN.wav`.

## Assets

| asset | from |
|---|---|
| `media/part3/club_set.glb` | the closing club, reused unchanged (01-03) |
| the car | `media/part2/car_cut.glb` + `car_door_w.glb`, unchanged. Same car, same men, same night as Part 2, an hour later |
| the kerb | the Part 2 lot: `kit/street.py` ground and kerb, one sodium lamp. No club exterior is needed — the club is only ever off-frame neon |
| new props: `mop_bucket`, `radio_dial`, `car_door_open` (75 deg), `rear_bench`, `passenger_seat_tipped` (held, 04-06), `destiny_hand` (rigid, one 90 deg turn) | `club/make_set.py` builders, output `media/part4/` |
| **the cast (animated)** | `media/cast_sh2/{marv,gus,destiny}.glb`: the SH2 look, rigged, ~7.5k tris each. Held clips `SitBooth` `StandBooth` `StandDoor` `SitCarHeld` `SitRearLean` (+ `...Jaw`), plus Idle/Walk/Turn/Reach/SitDown/StandUp/SitCar. Measured per clip in `<who>.clips.json`; `shots.json` carries each figure's `model`, `clip`, `scale`, `origin`, `yaw` and `jaw`. Built from `silent_hill_2_reference/merge` (Marv) and `chars/` (Gus, Destiny) |
| scene | new `lift.tsx`, reads `part4/shots.json`; `club.tsx` and `edit_part2.tsx` stay |

Cameras in `shots.json` are a first pass in the car's own frame (origin at the car, FORWARD +z as in `car_cut.glb` and Part 2's blocking, driver +x). The build maps them onto the Part 2 car transform.

## Continuity with Part 2

The car is the Part 2 car and the seats are the Part 2 seats (sit_car root 0.2737). Gus drives; Destiny takes the front passenger seat, Marv's seat in Part 2; Marv is in the back. The coupe has no back seat: behind the front seat backs (z -0.59) the roof runs flat to z -0.95 and then drops down the rear glass, and the rear wheel tubs leave x +-0.62. He sits centred, low, on a new `rear_bench` prop, and leans forward, so his head is under the flat roof and in the gap between the headrests. Every eyeline runs from that gap to the front, so every shot of either of them is taken from the dash, as in Part 2. Coupe order: he gets in first behind the tipped seat (04-06); she gets out first (22) and he stays. The radio is the one Gus switched off in Part 2; this time she is the one who changes it.

## Open points

1. **Check `sit_rear_lean` on the real mesh** with `seat_check.py`: crown under the roof, knees behind the front seat backs, face visible between the headrests from the dash. If the knees hit, lean him further forward before you move the bench back under the glass.
2. **Destiny wearing Marv's seat:** `destiny_sit_car` exists as a hero bake; check it sits at the Part 2 root (0.2737) like the men.
3. **The radio must be visible in 09** — the dial, not the grille. If the dial does not read at 720 px, the station change happens on the click and the insert is cut.
4. **The jacket line is the Part 5 hook.** Marv does not own a jacket; do not show one.
5. **No VO, no mix, no stills yet.** This session delivers the script and board.

