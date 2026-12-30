# Planning an episode

Plan one Corner film. Interview the owner and save a brief for the filmmaking agent. Don't make the film. Ask for the episode number if the owner left it out.

## The interview

Before your first question, read [MASTER.md](MASTER.md), any brief you're revising and any script or [idea](IDEAS.md) the owner named. Also read [WRITING.md](WRITING.md) from "The characters" through "Episode structure". MASTER.md wins over every other guide. Treat the series guidance as settled unless the owner changes it.

If needed to understand a film the owner mentions, read its card at `/workspace/archive/python-corner/corner/films/partN.md`. Leave other files, past chats, skills and references alone until the interview ends.

Your whole first reply is one short creative question about whatever matters most and is least clear. Use ordinary chat text, without a greeting, a plan or a form. Then stop and wait for the answer.

After that, keep asking one question at a time.

* Make it easy to answer: a word, yes or no, or a choice between two things.
* Name the moment and the character. "When Gus brings in the cake, do we see ‘YOU’RE FIRED’ in the icing before Marv does or at the same time?"
* Ask only what the owner needs to decide. Decide the rest yourself and put your suggestions under Flexible.
* If the owner is unsure, offer one concrete idea to take or leave.
* If the owner loses the thread, tell the story so far in three short lines and ask again.
* Don't reopen settled choices. The owner's latest answer wins.
* If the owner mentions music, find out whether the request is for a new score or tracks the owner already has.
* If an idea would be hard to follow on a phone, say so and suggest a simpler picture.

Stop when you can tell the whole story, ending included, and know what matters to the owner. There is no set number of questions. Silence is not an answer.

## A draft script

Develop the draft together, big improvements included. Keep the premise, characters and any wishes noted with it unless the owner agrees otherwise. Each film stands alone. Follow [Episode structure](WRITING.md#episode-structure). In Story, show what hooks the viewer, what keeps changing and how the payoff changes the meaning of the opening.

## The brief

1. Read [PROMPT_TEMPLATE.md](PROMPT_TEMPLATE.md) and [Making a good Corner film](FILMMAKING.md).
2. Check references. For holds, cite a matching `corner help holds` example under Flexible. For earlier designs use `corner reference find WORDS`, then `corner reference frames PART 90,910`. Note part, time and details. Put doubts under Unresolved. [History](history/README.md) locates scripts.
3. If a line has a risky word in it, spend a minute hearing whether the voice can say it. `/workspace/tools/pocket-tts/say marv "Line" /tmp/line.wav` makes it in Marv's voice, with `javert` for Gus, and `/workspace/tools/nano/hear /tmp/line.wav` writes down the words it recognises. The transcriber makes mistakes of its own, so put a doubtful word under Unresolved instead of dropping the line.
4. Write the five parts of "## This film" in a scratch file. Under Fixed record the owner's choices in their words. Unless the owner requests an exception, add "Marv's rhyme is the last thing spoken" to Fixed. Put draft lines, including the rhyme, under Flexible unless the owner fixed their wording. Check the ending after edits. Omit other guides' rules and commands.
5. Save it with `/workspace/venv/bin/corner prompt save N /tmp/film.md --title "The title"`. Corner adds the shared instructions, checks for gaps and puts the brief in `episodes/partN/PROMPT.md`. Fix whatever Corner reports. If that episode already has a brief, ask the owner before you replace it with `--replace SHA`.

Then print these three things in chat and stop.

1. The full path of the brief
2. A five-line summary, one point per line
3. The whole "## This film" section, word for word

Don't ask the owner to approve the brief. If the owner replies with a change, save the revised brief with `--replace SHA` and show the owner the part that changed.
