# STORYBOARD - Part 3: Destiny

**54.6 s / 1638 frames, 22 shots, 720x1280 at 30 fps.** Every cut changes height or lens; no two consecutive shots share both.

Board image: `storyboard-part3.png`. Machine-readable: `storyboard.json`. Source of both, and of the renderer's `../shots.json`: `../make_shots.py`. Frames: `../stills/` (`../stills.sh`).

## Story

Inside the club. Marv announces he has found the love of his life; Gus points out it is the bouncer. Gus is throwing cash and perfectly happy, and holds Marv to the Part 2 bet: twenty says he cracks. Destiny comes over. Marv reads every word she says as fate. She charges twenty dollars a song. Marv pays, which loses him the bet, and Gus claims his twenty. Destiny is gone; Marv asks if they are coming back next week. Gus: "Sure." (the Part 2 callback).

## Rules

- Cast is static. Poses: `sit_booth` | `stand_booth` (replaces `sit_car` | `stand_door` for this part). No walking, gestures, head turns or lip-sync; any change of place happens across a cut.
- One line per shot, at about 4 words per second, with at least 0.3 s spare (checked by `make_shots.py`).
- Cast: Marv (approved q1 look), Gus (approved g3 look), Destiny (new, `characters/destiny`). Background: two seated patrons and a dancer on the stage (recoloured builds, never in focus).

## Shot table

| # | name | in | dur | f | camera | poses | what is in frame | line |
|---|---|---|---|---|---|---|---|---|
| 01 | love | 0.0 | 2.8 | 84 | EYE 40mm | marv sit_booth, gus sit_booth | Marv in booth, red booth back and purple club wall behind | MARV: I think I just found the love of my life. |
| 02 | bouncer | 2.8 | 2.0 | 60 | LOW 35mm | marv sit_booth, gus sit_booth | Gus in booth, stage truss lights and pole behind | GUS: That's the bouncer. |
| 03 | the room | 4.8 | 2.4 | 72 | HIGH 24mm | marv sit_booth, gus sit_booth | Wide: both in booth, table, stage and pole with dancer, patrons seated, bills mid-air | - |
| 04 | the bet | 7.2 | 2.0 | 60 | EYE 50mm | marv sit_booth, gus sit_booth | Gus at the table, cash bundle and bills on the table | GUS: Twenty says you crack. |
| 05 | for love | 9.2 | 2.4 | 72 | LOW 28mm | marv sit_booth, gus sit_booth | Marv in booth, stage truss and pole behind | MARV: I'm here for love, not lap dances. |
| 06 | cash | 11.6 | 2.2 | 66 | HIGH 35mm | marv sit_booth, gus sit_booth | Close: bills on table and mid-air | - |
| 07 | company | 13.8 | 2.6 | 78 | EYE 24mm | marv sit_booth, gus sit_booth, destiny stand_booth | Destiny standing across the table in the foreground, both seated facing her | DESTINY: You boys want some company? |
| 08 | forever | 16.4 | 2.0 | 60 | HIGH 40mm | marv sit_booth, gus sit_booth, destiny stand_booth | Marv, from Destiny's side of the table | MARV: Yes. Forever. |
| 09 | hello | 18.4 | 2.0 | 60 | LOW 50mm | marv sit_booth, gus sit_booth, destiny stand_booth | Gus in booth, purple club wall behind | GUS: He means hello. |
| 10 | destiny | 20.4 | 2.6 | 78 | EYE 35mm | marv sit_booth, gus sit_booth, destiny stand_booth | Destiny, standing, head and shoulders, dark club wall behind | DESTINY: I'm Destiny. |
| 11 | a sign | 23.0 | 2.4 | 72 | LOW 24mm | marv sit_booth, gus sit_booth, destiny stand_booth | Marv | MARV: Destiny. That's a sign. |
| 12 | work name | 25.4 | 2.0 | 60 | HIGH 40mm | marv sit_booth, gus sit_booth, destiny stand_booth | Gus | GUS: It's her work name. |
| 13 | first sight | 27.4 | 3.2 | 96 | EYE 35mm | marv sit_booth, gus sit_booth, destiny stand_booth | Over Destiny's shoulder onto Marv | MARV: Do you believe in love at first sight? |
| 14 | songs | 30.6 | 2.4 | 72 | LOW 50mm | marv sit_booth, gus sit_booth, destiny stand_booth | Destiny | DESTINY: I believe in twenty-dollar songs. |
| 15 | great deal | 33.0 | 2.2 | 66 | HIGH 28mm | marv sit_booth, gus sit_booth, destiny stand_booth | Gus, bills mid-air | GUS: Great deal! |
| 16 | investment | 35.2 | 3.6 | 108 | EYE 50mm | marv sit_booth, gus sit_booth, destiny stand_booth | Marv, table | MARV: If I pay, it's not love. It's an investment. |
| 17 | cash only | 38.8 | 2.4 | 72 | HIGH 35mm | marv sit_booth, gus sit_booth, destiny stand_booth | Destiny | DESTINY: Cash only, sweetie. |
| 18 | wallet | 41.2 | 2.2 | 66 | HIGH 50mm | marv sit_booth, gus sit_booth, destiny stand_booth | Close: open wallet on table, one twenty | - |
| 19 | take it | 43.4 | 2.4 | 72 | EYE 28mm | marv sit_booth, gus sit_booth, destiny stand_booth | Over Marv's shoulder onto Destiny; the twenty on the table between them | MARV: Here. Take it. |
| 20 | you cracked | 45.8 | 2.6 | 78 | LOW 35mm | marv sit_booth, gus sit_booth, destiny stand_booth | Gus in booth, stage truss lights behind | GUS: And that one's mine. You cracked. |
| 21 | gone | 48.4 | 2.8 | 84 | HIGH 24mm | marv sit_booth, gus sit_booth | Wide: booth with Destiny gone, both seated, bills on table | - |
| 22 | next week | 51.2 | 3.4 | 102 | EYE 32mm | marv sit_booth, gus sit_booth | Both in booth, table, empty wallet | MARV: Same time next week? / GUS: Sure. |

## Frame arithmetic

```
84 + 60 + 72 + 60 + 72 + 66 + 78 + 60 + 60 + 78 + 72 + 60 + 96 + 72 + 66 + 108 + 72 + 66 + 72 + 78 + 84 + 102 = 1638 frames = 54.6 s
22 shots, 2.0-3.6 s each
```

## Audio

- **Music:** `audio/music/skyline_car_song.mp3`, club PA (the Part 2 car-radio song). Diegetic, ducked under dialogue. Starts at song time 50.4 s (where Part 2's radio was cut), so it plays as the same song carrying on. Film 0.0 s to **51.2 s** (song 50.4-101.6 s). **Killed by:** hard cut into shot 22 at 51.2 s; shot 22 is room tone only.
- **Room tone:** the club's own background murmur and air under everything, from 0.0 to the end. Planned file `audio/sfx/part3/club_room_tone.wav (to make)`.
- **Effects:** room tone only. No car in this part.
- **Dialogue:** TTS only. Marv and Gus use their existing voices; **Destiny needs a new TTS voice**.

## Assets

| asset | from |
|---|---|
| `media/part3/club_set.glb` | `club/make_set.py`: room, PolyFork booth (recoloured red), table, stage risers, pole, truss, bar, back bar, stools, second booth, neon signs (made) |
| props: `cash_bundle` (PolyFork), `bills_air`, `bills_table`, `wallet_twenty`, `wallet_empty`, `twenty_table`, `drink` (made) | `club/make_set.py` |
| `marv_*`, `gus_*`, `destiny_*`, `extra1/2_sit_booth`, `dancer_stand_booth` | `club/cast_part3.sh` from `characters/*/media` |
| scene | `club.tsx`, reads `part3/shots.json` |

## Open points

1. **Destiny's look needs your approval** (turnaround `characters/destiny/v/turnaround_stand_booth.jpg`). Her hair is built from hanging locks, so close up (10, 14, 17) it reads as chunky strands, and the crown has a small notch.
2. **Sitters' hands rest in their laps under the table edge**, not on the table: the table had to sit above their knees (0.78 m).
3. **Destiny's voice and the club room tone** still have to be made.
4. **Background patrons** are recoloured Marv/Gus/Destiny builds. They are dim and out of focus, but Gus's hair shape is recognisable on `extra1`.
5. **z-fight warnings** (not errors) from abutting stage risers in `club_set.glb`; worth removing the doubled faces before the final render.

