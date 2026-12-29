# {{series}} • Part {{N}} • {{title}}

## This film

### Story

{{Tell the story in two sentences. What happens and what is different by the end? Give the beats in order, each causing the next. Say what the audience knows and when, if it matters.}}

### Fixed

{{Record the owner’s decisions in their words. Put exact lines in quotation marks. Include any place, outfit, object, song, ending or limit they chose, anything they ruled out and anything the film must never explain.}}

### Flexible

{{Say what production can decide. Label any suggestions for staging, sound, extra lines and a voice for each new speaker.}}

### References

{{Give the path and exact seconds of each reference and what to learn from it. Mention earlier films only when this story needs them. Write “None” if there is nothing.}}

### Unresolved

{{List open questions and the moments most likely to fail, hardest first. Suggest a small test for each one.}}

## How to work

The interview is over. Work on your own until there is a checked review movie at full quality, then stop and wait for the owner.

1. From the project root read `guides/MASTER.md` first, then `guides/CONTRACT.md` and `guides/FILMMAKING.md`. Use `gia help directing` for individual sections and `gia help helpers` for staging calls.
2. Claim it with `gia fork {{N}}` and work only in `films/{{N}}/`. Let short commands finish in one call. For builds use a long tool wait (240000 ms where supported) or `--detach` for independent work. Rejoin on `RESULT running`. After a break use `gia status {{N}} --resume --brief`, dropping `--brief` for the timeline.
3. Test what is under Unresolved first. Then get to an early cut of the whole film, with sound, as soon as you can.
4. Keep everything under Fixed as it is. The lines there are exact. Every other line is a draft. Without asking, refine dialogue, improve jokes and punchlines, adjust delivery and trim or extend so the film runs a natural 50 to 60 seconds and is funnier. Keep the premise, characters and agreed direction. Ask the owner before a substantial departure. Everything under Flexible is yours to decide. The owner's latest message replaces whatever it disagrees with, including this brief.
5. Give the owner the review movie, its full SHA-256, its running time, what you changed and what you could not judge. Then stop. Only the owner's explicit approval of that exact SHA-256 allows a release.
