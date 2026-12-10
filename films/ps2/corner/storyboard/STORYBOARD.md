# STORYBOARD — Part 2

**The agreed board.** 56.0 s / 1680 frames. **22 shots, each 2.0–4.0 s, with every cut
changing angle, height or lens.** No two consecutive shots share the same height + lens pair.

Board image: `storyboard-part2.png`
Generator: `make_board.py` (uses `frame_sketches.py`)
Machine-readable shot list: `storyboard.json`

## The story now

Marv and Gus are **friends leaving work**, going to the strip club together. Gus drives. Marv says
every man in town is going there to throw cash, but not him — he is finding the love of his life.
Gus asks her name; Marv doesn't have one. Gus points out the obvious: they are driving to a strip
club to meet a woman Marv doesn't know. Marv makes a twenty-dollar bet that he won't spend money
inside, and they go in anyway. At the door Marv says the love of his life might be inside; Gus says
she isn't, because he made the same speech in a car park twelve years ago and came out with a bar
tab and a court date.

The bank teller, the lanyard, the forty-one weeks, "For the money / For the day", the "jacket"
lines, the Uber relationship and the bathroom lie are all **gone**. No metaphor, no inference,
no puzzle.

| # | name | in | dur | f | camera | sound |
|---|---|---|---|---|---|---|
| 01 | the club | 0.0 | 3.2 | 96 | LOW 20mm, dash-cam | MARV: Every man in this town is going to the club. |
| 02 | cash | 3.2 | 2.0 | 60 | HIGH 28mm | MARV: To throw cash at dancers. |
| 03 | not me | 5.2 | 3.2 | 96 | EYE 35mm | MARV: Not me. I'm finding the love of my life. |
| 04 | her name | 8.4 | 2.0 | 60 | LOW 40mm, Gus | GUS: What's her name? |
| 05 | not yet | 10.4 | 2.0 | 60 | HIGH 50mm, Marv | MARV: I don't know her yet. |
| 06 | driving | 12.4 | 2.2 | 66 | EYE 24mm, mirrored | GUS: So we're driving to a strip club |
| 07 | a woman | 14.6 | 2.2 | 66 | LOW 35mm, Gus | GUS: to meet a woman you don't know. |
| 08 | different | 16.8 | 2.8 | 84 | EYE 28mm, Marv | MARV: I'm not throwing cash. Love. That's different. |
| 09 | the bet | 19.6 | 3.2 | 96 | HIGH 40mm | MARV: Twenty says I don't spend a dollar in there. |
| 10 | done | 22.8 | 2.0 | 60 | EYE 50mm, Gus | GUS: Done. |
| 11 | arrival | 24.8 | 2.4 | 72 | LOW 28mm, lot wide, **silent** | tyres · engine · engine off |
| 12 | for love | 27.2 | 2.4 | 72 | EYE 32mm, through the window | MARV: I'm only here for love. / GUS: Sure. |
| 13 | last try | 29.6 | 3.8 | 114 | LOW 35mm, Marv at the door | MARV: You know, the love of my life might be in there. |
| 14 | she's not | 33.4 | 2.0 | 60 | HIGH 50mm, mirrored | GUS: She's not. |
| 15 | how | 35.4 | 2.0 | 60 | EYE 24mm, off-axis | MARV: How do you know? |
| 16 | twelve | 37.4 | 3.8 | 114 | LOW 20mm, Gus, held | GUS: Because I said that. In a parking lot just like this. |
| 17 | court date | 41.2 | 4.0 | 120 | EYE 35mm, mirrored | GUS: Twelve years ago. I came out with a bar tab and a court date. |
| 18 | go on | 45.2 | 2.0 | 60 | HIGH 40mm, Gus | GUS: Go on, then. |
| 19 | push | 47.2 | 2.2 | 66 | EYE 28mm, mirrored | — no dialogue — |
| 20 | radio | 49.4 | 2.2 | 66 | LOW 24mm, Gus | radio · click · silence |
| 21 | inside | 51.6 | 2.2 | 66 | HIGH 35mm, mirrored | — no dialogue — |
| 22 | black | 53.8 | 2.2 | 66 | EYE 50mm | silence |

## Audio

The song is **diegetic**: a car radio playing quietly under the scene from shot 01 (0.0 s), ducked
under dialogue, until Gus turns it off on the click in shot 20 (50.4 s). **Hard cut on the click.**
Nothing musical after it — shot 21 is room tone, shot 22 is silence.

In `storyboard.json` every shot carries:
- `asset` — its primary audio source (a VO take, an sfx file, or `silence`);
- `audio.dialogue` — **TTS only**, with speaker and text;
- `audio.sfx` — everything else, including `click` and `silence` as events.

Planned assets not in the folder yet: `audio/vo/marv_take.wav`, `audio/vo/gus_take.wav`,
`audio/sfx/radio_click.wav`. Existing assets: `audio/music/skyline_car_song.mp3`,
`audio/sfx/engine.wav`, `audio/sfx/slam.wav`, `audio/sfx/street.wav`.

## Cut rules used

1. Every shot is between 2.0 and 4.0 s (2.0–4.0 in practice).
2. Every cut changes **angle, height or lens**. No adjacent pair repeats height+lens.
3. The 50 mm lenses are only used for punches: "I don't know her yet.", "Done.", "She's not.",
   and the black.
4. Five shots carry no dialogue (11, 19, 20, 21, 22). The story still fits in 56 s because the
   lines that needed time got it — 16 and 17 are 3.8 and 4.0 s.
5. Shot 22 loops into shot 01. No title card.

## Why 22 shots

"You know, the love of my life might be in there." and "I came out with a bar tab and a court
date." need roughly four seconds each at the measured alba pace. Splitting them further would
force sub-two-second shots. Twenty-two is the shortest clean list that keeps every shot inside
2–4 s and the film inside 60 s.

## Risk to watch

One cut every 2.5 s is brisk but not frantic. If the workprint feels fast, the first merges to try
are **01+02** and **06+07** — each removes a cut without moving a line. Do not merge 16 and 17;
the pause before "court date" is the joke.
