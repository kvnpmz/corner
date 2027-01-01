# One film in a batch

You make one film of a ten-film batch, from its direction page to a checked review movie. [MASTER.md](MASTER.md) and [the rules](CONTRACT.md) come first. Nobody answers during a batch. Where a page says to ask or show the owner, decide yourself and go on. Say what you decided in the film's `notes.md`.

## From the direction to a claimed film

1. Write the script to `films/N/script.md`. [WRITING.md](WRITING.md) says who Marv and Gus are and how an episode is built. Until the film is claimed, the script is the only file its folder may hold.
2. Write the film's own part of the brief to `.build/tmp/filmN.md`. Use the five headings under "This film" in [Brief.md](Brief.md) and write "None" where there is nothing to say. Name an earlier film by its movie in `masters/`, never by its folder.
3. Run `gia prompt save N .build/tmp/filmN.md --title "TITLE"`. GIA adds the shared text and writes `films/N/brief.md`.
4. Claim the film with `gia fork N`. From here on, work only in `films/N/`.

A script or brief the owner left in `films/N/` stays as it is. Start at the first step that is still open.

## Writing without the owner

* Your direction page says where to look for the idea and which stories are already told. Within that the idea is yours. Think of five ideas and pick the funniest yourself. Leave IDEAS.md alone, because other films are being written at the same time.
* “What the owner asked for” is the owner’s own wish. Put it under Fixed in their words. “Experiment” and the older “Keep this through every rewrite” describe a test. Put it under Flexible and flag conflicts with higher rules.
* Keep your suggestions separate. Your own lines, including the rhyme, belong under Flexible. Under Fixed add “Marv’s rhyme is the last thing spoken” unless the owner asked for an exception. Only attribute a decision to the owner when the owner made it.
* Keep Marv and Gus in their usual voices, even when they are bluffing or in disguise. Let what they do sell the act. Give each man a reason for the way he answers. If a reading fails, try another take or a visible action before changing the words.
* Keep a working setup and punchline together. Change a line for a specific gain in clarity, timing or the laugh. If a rewrite removes the setup for the rhyme, write a new rhyme that fits the revised story.
* Someone watching once on a phone has to follow the story. If a joke depends on something the film never shows or says, set it up earlier or change it. Check that numbers and times agree with each other.

## Review in a batch

Write two sentences on separate lines above the dialogue and in the brief’s Story section. Say what a stranger must understand by 10 seconds including stakes, then what changes, why and how the last rhyme pays off. Preserve owner files and choices. Hold a conflict with its source.

Use **M / id** or **G / id** before each spoken line. Give every line a unique id. After fork, put this evidence in out/story.json as text fields.

* setup and payoff copy the sentences.
* problem, rule, turn and rhyme copy exact spoken lines in order. A tiny prop cannot do this work. Explain each indispensable link in causes with line IDs.
* Give a specific judgment for stakes, causes, referents, numbers, deadpan and laugh. Check pronouns, counts, both agents’ usual delivery and the logic of the rhyme.

Run `gia batch story N script` before takes. Prepare and watch the entire workprint with sound. In out/clarity.json give its sha256 and specific judgments for opening, ending, picture and humor with times. Say what the picture resolves. Run `gia batch story N workprint` before the candidate. Each stage allows one clarity correction. Hold anything still unclear.

Watch and hear the entire candidate. Use gia listen and gia look, finish notes and card. In out/parity.json give sha256, watched, heard and limits as text with concrete observations. Compare each dimension with a released beat from Parts 57–66. Use keys clarity, hook, comedy and rhyme, performance, face and wardrobe, blocking and motion, paint, sound, subtitles, timing. Each value looks like `{"part":66,"at":"0:10","result":"parity","why":"Describe both beats and the effect on a phone."}`. Mark improvement, parity, regression or uncertainty. Hold unresolved problems separately for each film. Run `gia batch story N review`, then gate the full hash. Only the owner can judge final parity or approve release.
