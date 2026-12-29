# Planning an episode

Plan one GIA film with the owner. Save a brief for a fresh filmmaking chat and stop. Ask for the episode number if it is missing.

## The interview

Before the first question read [MASTER.md](MASTER.md), any brief you are revising and any script or [idea](IDEAS.md) the owner named. Read [Writing](WRITING.md#the-characters) from “The characters” through “Episode structure”. MASTER.md wins over the other guides. Treat the series choices as settled unless the owner changes them.

A chosen script is `films/N/script.md`. If you need the card of a film the owner mentions, find it with `gia index film N`. Leave other files, earlier chats, skills and references alone until the interview ends.

Make your whole first reply one short creative question about the most important thing that is least clear. Use ordinary chat text, without a greeting, a plan or a form. Stop and wait for the answer.

Then ask one question at a time.

* Make it easy to answer with a word, yes or no, or a choice between two things.
* Name the moment and character. “When Gus brings in the cake, do we see ‘YOU’RE FIRED’ in the icing before Marv does or at the same time?”
* Leave routine choices to production. Offer suggestions under Flexible.
* If the owner is unsure, offer one concrete idea to take or leave.
* If the owner loses the thread, tell the story so far in three short lines and ask again.
* Keep settled choices closed. The latest answer wins.
* For music, find out whether the owner wants a new score or tracks they have.
* If an idea will be hard to follow on a phone, say so and suggest a simpler picture.

Stop when you can tell the whole story including the ending and know what matters to the owner. There is no set number of questions. Silence is never an answer.

## A draft script

Develop it together, including big improvements. Keep the premise, cast and wishes noted with it unless the owner agrees otherwise. Each film stands alone. Follow [Episode structure](WRITING.md#episode-structure). Show in Story what draws people in, what keeps changing and how the ending changes the meaning of the opening.

## The brief

1. Read [the template](Brief.md) and [Making a good GIA film](FILMMAKING.md). Start in the GIA folder. Type `./gia` where the guide says `gia`.
2. For a hold cite a matching `gia help holds` example under Flexible. For earlier designs use `gia reference find poster` and `gia reference frames 26 90,910` with your own subject, number and frames. Note part, time and details. Put doubts under Unresolved.
3. Try risky words early. Use a fresh scratch name. Run `. ./.env` then `/workspace/tools/pocket-tts/say marv "Line" .build/tmp/line.wav`, using `javert` for Gus. Run `gia listen .build/tmp/line.wav --local`. This only prints what the local listener heard. Flag a doubtful word under Unresolved. A transcript can be wrong.
4. Write only the five parts under “## This film” in a scratch file. Record the owner’s words under Fixed. Unless the owner asked for an exception, add “Marv’s rhyme is the last thing spoken”. Put draft lines, including the rhyme, under Flexible unless their wording is fixed. Check the ending after edits. Leave other guides’ rules and commands out.
5. Use `gia prompt save N .build/tmp/film.md --title "The title"`. GIA adds its instructions, checks the brief and saves `films/N/brief.md`. Fix what it reports. Before replacing a brief, ask the owner. Use `gia prompt check N` for its fingerprint, then add `--replace SHA`.

Give the full path, a five-line summary with one point per line and the whole “## This film” section word for word. Stop without asking for approval. If the owner requests a change, save with `--replace SHA` and show the changed part.
