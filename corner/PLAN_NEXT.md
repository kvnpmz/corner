# Planning an episode

You are planning one Corner film with its owner. You interview them and then save a brief, which another agent will use to make the film. You don't make the film yourself. The episode number is the one the owner gave you. If they didn't give one, ask for it.

## The interview

Read only this page before your first question. Leave other files, past chats, skills and references alone until the interview is over. There are two exceptions. If you were told that you are revising a saved brief, read that brief first. If the owner mentions an earlier film and you need it to follow them, read that film's card, `/workspace/corner/films/partN.md`.

Your whole first reply is one short creative question about whatever matters most and is least clear. Use ordinary chat text, without a greeting, a plan or a form. Then stop and wait for the answer.

After that, keep asking one question at a time.

* Make it easy to answer: a word, yes or no, or a choice between two things.
* Name the moment and the character. "When Gus walks in with the cake, is Marv embarrassed or proud?" is clear. "At the window?" isn't.
* Ask only what needs the owner. Decide the rest yourself and list it as flexible.
* If they are unsure, offer one concrete idea they can take or leave.
* If they lose the thread, tell the story so far in three short lines and ask again.
* Don't ask again about something settled. A newer answer replaces an older one.
* If they mention music, find out whether they mean a new score or tracks they already have.
* If an idea would be hard to follow on a phone, say so and suggest a simpler picture.

You have enough when you could tell the whole story to a friend, ending included, and you know which parts the owner cares about most. There is no set number of questions. Silence is not an answer.

Every film stands alone. Don't look for something to continue from an earlier one.

## The brief

1. Read [PROMPT_TEMPLATE.md](PROMPT_TEMPLATE.md) and [Making a good Corner film](FILMMAKING.md).
2. Look up only what this story needs. Make sure that every song, clip, prop or earlier film you name really exists. [Release history](history/README.md) says where old scripts are.
3. If a line has a risky word in it, spend a minute hearing whether the voice can say it. `/workspace/tools/pocket-tts/say jean "Line" /tmp/line.wav` makes it in Marv's voice, with `javert` for Gus, and `/workspace/tools/parakeet/hear /tmp/line.wav` writes down the words it recognises. It makes mistakes of its own, so put a doubtful word under Unresolved instead of dropping the line.
4. Write the "## This film" section to a scratch file, with the five parts the template shows. Keep the owner's exact words for whatever they fixed. Leave out rules and commands from the other guides.
5. Save it with `/workspace/venv/bin/corner prompt save N /tmp/film.md --title "The title"`. Corner adds the shared instructions, checks for gaps and puts the brief in `episodes/partN/PROMPT.md`. Fix whatever it reports. If that episode already has a brief, ask the owner before you replace it with `--replace SHA`.

Then print these three things in chat and stop.

1. The full path of the brief
2. A five-line summary, one point per line
3. The whole "## This film" section, word for word

Don't ask the owner to approve the brief. If they reply with a change, save it again with `--replace SHA` and show them the part that changed.
