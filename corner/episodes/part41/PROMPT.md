# The Corner • Part 41 • The Deluxe

## This film

### Story

From the passenger seat of the pink coupe, Gus asks Marv why Accounting found forty-one car washes on his fuel card in a single month. By the time Gus understands what Marv buys with eight minutes of privacy, he's pounding on the glass for the one man who knows to leave Marv alone.

1. They're in line for another wash. Gus has the printout. Forty-one washes in thirty days? Marv can account for every one.
2. Every charge is for the Deluxe. Marv likes that it takes twice as long. Gus asks why, and Marv sells him on the privacy of triple foam. Let the audience put it together with Gus as he names Marv's habit.
3. The attendant waves to Marv. That's Terry, and he knows not to knock. Gus spots a loyalty card. Marv is proud of how much he's saving the taxpayer.
4. They roll into the tunnel. Foam crosses the windshield. It dawns on Gus that Marv plans to keep his usual appointment with Gus sitting right there. Marv suggests he look out his window.
5. Gus tries. The last gap closes. Marv takes Gus's complaint that he can't see out as proof the Deluxe works perfectly.
6. Marv recites his rhyme. Gus breaks, pounds on the passenger window and yells for Terry. Marv's only answer is to turn up the radio as the coupe rolls out gleaming pink.

### Fixed

- From the owner's draft in `/workspace/corner/scripts/part41.md` — “Here the whole scene is inside the pink coupe at a car wash.” Marv drives. Gus rides beside him.
- “The owner's song Neon Drive (`corner/audio/music/neon_drive.wav`) plays low on the radio through the scene, and Skyline (`corner/audio/music/skyline_car.mp3`) kicks in when Marv turns the radio up at the very end.”
- “There is no gunshot in this one.”
- The agreed ending replaces “This car used to be red.” After Marv's rhyme, Gus suddenly pounds on the foam-covered passenger window in genuine panic and yells “TERRY! I'M IN HERE TOO!” Marv calmly turns up Skyline. Gus gets the last words.

### Flexible

These dialogue and staging suggestions follow the draft.

- Open on Gus looking over a long printout at the wash entrance. Frame the pink hood and the waiting brushes through the windshield. Gus reads, “Accounting flagged your fuel card. Forty-one car washes last month.” Marv replies, “Government vehicle, Gus. Has to look the part.” Gus says, “There were thirty days.” Marv says, “Some days it needs two.”
- Gus follows a column down the page. “And it's always the Deluxe.” Marv says, “The Basic is four minutes. The Deluxe is eight.” Gus asks, “Why would you want it to take longer?” Marv says, “Triple foam. Every window. Nobody can see in.” A look over the paper, then Gus states the finding as flatly as the figures. “You're gooning in the car wash.” Marv replies, “And the car's never been cleaner.”
- Give Terry one unmistakable wave through the passenger window, aimed past Gus's raised page at Marv. By the time Gus lowers it, Terry's turned away. Gus says, “The attendant just waved at you.” Marv replies, “That's Terry. He knows not to knock.” Keep Terry silent. Leave the sheet on Gus's lap, freeing his hands. For the corner of the printout, adapt the pinch from “Open a hinged lid or folder” in `corner help holds` (Part 26, `../test/virtual_crew/part26/cues.json`), without the hinge.
- A punched card on the dash catches Gus's eye. “You have a loyalty card.” Marv says, “Every tenth wash is free. I'm saving the taxpayer money.” Trim the card exchange first if the ending feels rushed.
- As the brushes start, Gus says, “Marv. I'm sitting right here.” Marv answers, “Look out your window.” Return to the exact view where Terry waved. Gus says, “I can't see out my window.” Marv replies, “Now you're getting it.” Keep Marv's hands on the wheel and let Gus imagine the rest.
- Let Marv enjoy the rhythm of the brushes. “The brushes go round, the foam comes down. I'm the cleanest gooner in this whole town.” Give Gus a beat to find the spot where Terry was. Two blunt thumps on the glass, then the shout. Let “too” finish cleanly before the radio jumps up. Daylight sweeps back across Marv's face and the freshly rinsed pink hood.

### References

- `/workspace/corner/films/part17.mp4` at 3.000 s (frame 90) and 30.333 s (frame 910). Gus's passenger window and belt sit on screen left, Marv's driver window on screen right. Borrow the opposing eyelines and the pink trim around those close faces. Widen Gus's side just enough for the hand against the glass.
- `/workspace/corner/audio/music/neon_drive.wav` at 0.00–56.00 s. The opening is already audible. Start low under the figures and time the switch before the near-silent tail around 57.00 s.
- `/workspace/corner/audio/music/skyline_car.mp3` at 0.00–2.00 s. The opening comes in strong immediately. Try it on the turn of the knob.

### Unresolved

1. Will a first-time viewer know why Gus needs Terry? Play the wave, “He knows not to knock,” the disappearing view and the shout together at phone size. Try the same window angle twice versus a tighter shot on the return. See if a viewer can say who Gus is calling and why Terry would leave him there.
2. Can Gus pound on the window without his hand hiding his face or going through the glass? Try two seconds from inside with captions. Check that the paper is down, both impacts read beside his face and each thump lands on contact.
3. The voice tests transcribed “foam” as “phone” in “Triple foam” and in two reads of the rhyme. Compare fresh reads by ear over the brushes before changing either line. The words of Gus's shout came through in the test. Compare a restrained take with a panicked one against the radio change to check the sudden break in his composure.

## How to work

The interview is over. Work on your own until there is a checked review movie at full quality, then stop and wait for the owner.

1. In `/workspace/corner`, read `CONTRACT.md` and `FILMMAKING.md`. Use `corner help directing` for individual sections and `corner help helpers` for staging calls.
2. Claim the episode with `corner fork 41` and work only in `episodes/part41/`. Let short commands finish in one call. For builds use a long tool wait (240000 ms where supported) or `--detach` for independent work. Rejoin on `RESULT running`. After a break use `corner status 41 --resume --brief`, dropping `--brief` for the timeline.
3. Test what is under Unresolved first. Then get to an early cut of the whole film, with sound, as soon as you can.
4. Everything under Fixed stays as it is, and the lines there are exact. Every other line is a draft. Without asking, refine dialogue, improve jokes and punchlines, adjust delivery, and trim or extend so the film runs a natural 50 to 60 seconds and is funnier. Keep the premise, the characters and the agreed direction, and ask the owner before a substantial departure from them. Everything under Flexible is yours to decide. The owner's latest message replaces whatever it disagrees with, including this brief.
5. Give the owner the review movie, its full SHA-256, its running time, what you changed and what you could not judge. Then stop. Only the owner's explicit approval of that exact SHA-256 allows a release.

<!-- corner brief 1, shared text 0bb9bbb3ff90276554672e16faf4e71ab80879301e77e4dc7cadc6313e51c0ab -->
