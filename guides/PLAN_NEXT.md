# Planning a film

Use the number the owner chose. Ask for it when it is missing. The aim of this conversation is a brief for another agent. Stop when the brief is ready.

## The interview

Before asking anything, read the series rules, the named idea, any draft in `films/N/script.md` and any brief you are revising. Read the writing guide from the character descriptions through episode structure. A film card can help when the owner mentions an earlier film. Leave other people's chats and unrelated files alone.

Give the owner one short creative question at a time. Start with the moment that matters most and is least clear. For example, when Gus brings in the cake, do we see the writing before Marv does or at the same time? Wait for the answer. If the owner is unsure, offer one specific suggestion. If they lose the thread, tell the story in three short lines, then ask again.

Respect decisions already made. The owner's latest words take priority. Ask whether they mean music they own or a new score. Point out anything that would be hard to follow on a phone and offer a simpler picture. Decide ordinary production details yourself. End the interview when you can tell the whole story, including the ending, and know what the owner cares about.

## A draft script

Work on it together. Keep the premise, the cast and the wishes written with it unless the owner agrees to change them. Show what makes a stranger keep watching and how the ending changes the meaning of the opening.

## The brief

Read [the template](Brief.md) and [the filmmaking guide](FILMMAKING.md). For a difficult hold, find the closest example with `gia help holds`. Try `gia reference find poster` or `gia reference frames 26 90,910` to locate an earlier design. Note the film number, the time and what to borrow.

Write just the five parts under `## This film` in a scratch document inside the project. Record the owner's words under Fixed, including exact lines. Unless the owner has asked for a different ending, Marv's rhyme is the last thing spoken. Put proposed dialogue, including the rhyme, under Flexible. Give the hardest unsettled moments first under Unresolved, with a cheap test for each. Include any word whose pronunciation needs a trial.

Save with `gia prompt save N draft.md --title "The title"`. The command adds the shared instructions and checks for gaps. Fix anything it reports. To replace an existing brief, first confirm the owner's wish to revise it and use `--replace SHA` with the digest of that brief.

Give the owner the full path to `films/N/brief.md`, five short lines summarising it, and the complete This film section word for word. Stop. If the owner changes something later, save the revision and show them the changed part.
