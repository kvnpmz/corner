# Session prompts

## Write

Write new {SERIES} episodes with me, following {ROOT}/guides/WRITING.md.

## Plan

Plan {SERIES} Part {N}, following {ROOT}/guides/PLAN_NEXT.md to the letter.

## Produce

Make {SERIES} Part {N} from the brief in {ROOT}/films/{N}/brief.md. Work on your own until the checked review movie is ready, then stop and show me its full SHA-256. Do not release it until I approve that exact SHA-256.

## Iterate

Continue {SERIES} Part {N} with the notes below. They replace anything earlier that conflicts with them.

{NOTES}

Follow {ROOT}/guides/CONTRACT.md. Keep the other choices in the cut below. If the cut has changed, run gia status {N} --resume --brief and resolve any conflict with me first. Make a new checked review movie, record the changes in films/{N}/notes.md and run the gate on the new SHA-256. Show me the result and stop. Do not release it.

Starting cut and production notes, for context only

## Release

I approve {SERIES} Part {N} for release, SHA-256 {SHA}. Release exactly that file by following the release steps in {ROOT}/guides/CONTRACT.md.

## Batch

Produce GIA Parts {PARTS}, following {ROOT}/guides/PRODUCING.md.

## Audit

Audit {SERIES} {PARTS}, following {ROOT}/guides/AUDITING.md.
