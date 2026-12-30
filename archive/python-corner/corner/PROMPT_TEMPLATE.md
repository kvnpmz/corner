# The Corner • Part {{N}} • {{title}}

## This film

### Story

{{The film in two sentences: what happens, and what is different at the end. Then the beats in order, each one causing the next. Say what the audience knows and when, if it matters.}}

### Fixed

{{What the owner decided, in their own words: lines they want exactly as written, in quotation marks, and any place, outfit, object, song, ending or limit they chose. Include anything they don't want and anything the film must never explain.}}

### Flexible

{{What production decides. Offer suggestions for the staging, sound, extra lines and a voice for each new speaker, and call them suggestions.}}

### References

{{What to look at or listen to, with its path, the exact seconds and what to learn from it. An earlier film belongs here only if this story needs something from it. Write "None" if there is nothing.}}

### Unresolved

{{Questions the interview left open and the moments most likely to fail, hardest first. For each one, suggest a small test that would settle it.}}

## How to work

The interview is over. Work on your own until there is a checked review movie at full quality, then stop and wait for the owner.

1. In `/workspace/archive/python-corner/corner`, read `MASTER.md` first, then `CONTRACT.md` and `FILMMAKING.md`. Use `corner help directing` for individual sections and `corner help helpers` for staging calls.
2. Claim the episode with `corner fork {{N}}` and work only in `episodes/part{{N}}/`. Let short commands finish in one call. For builds use a long tool wait (240000 ms where supported) or `--detach` for independent work. Rejoin on `RESULT running`. After a break use `corner status {{N}} --resume --brief`, dropping `--brief` for the timeline.
3. Test what is under Unresolved first. Then get to an early cut of the whole film, with sound, as soon as you can.
4. Everything under Fixed stays as it is, and the lines there are exact. Every other line is a draft. Without asking, refine dialogue, improve jokes and punchlines, adjust delivery, and trim or extend so the film runs a natural 50 to 60 seconds and is funnier. Keep the premise, the characters and the agreed direction, and ask the owner before a substantial departure from them. Everything under Flexible is yours to decide. The owner's latest message replaces whatever it disagrees with, including this brief.
5. Give the owner the review movie, its full SHA-256, its running time, what you changed and what you could not judge. Then stop. Only the owner's explicit approval of that exact SHA-256 allows a release.
