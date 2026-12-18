# Script and board lane brief

You are one of five agents in the Part 15 parallel asset scratch trial. Read `experiments/part15/README.md` first. Write only inside `experiments/part15/script/`. Everything else is read only. This lane does not render and does not import the engine.

## Goal

Write the complete standalone story pack for Part 15, a fifty to sixty second Bond style episode, so the asset lanes and a later production session share one locked script and shot board.

## Direction to honour

- The Corner is moving to standalone episodes. Part 15 is a self contained 60 second action story with a beginning, a build and a climax. No previous episode continuity is required. Marv and Gus still star.
- Marv is a wise cracking special agent in the James Bond mould: smooth, suave, dangerous to the bad guys and irresistible to women through humour and charisma. He is no longer a hopeless romantic. His new car is the turquoise GT3 RS style coupe in `car/2026-12-16_22-15-28.png`.
- Gus keeps his established javert voice and face. Choose his role for this episode, for example handler in Marv's earpiece, reluctant partner in the passenger seat, or someone caught in the middle, and state the choice.
- Use both set pieces from the plan in sequence: a short break in at a fortified compound to extract a captive damsel, then the cyan GT3 RS escape chase with an explosion and crash climax. Night time. Masked henchmen. A clever, funny, suave Marv. The damsel is a real character with wit, not a prize.
- Opening rule: the picture starts immediately, with exactly one spoken word from one character inside the first two seconds. It is a controlled raised volume exclamation that hooks attention without startling. Nothing else sounds until frame 60 at 30 fps, so the rest of the first two seconds is natural decay and deliberate silence. Choose the word and speaker.
- Total length 1,650 to 1,800 frames at 30 fps, hard cap 60 seconds. Vertical 720 x 1280 delivery. Keep cuts fast enough to thrill but let each beat read.
- Keep the four asset briefs in mind by reading `car/BRIEF.md`, `environment/BRIEF.md`, `props/BRIEF.md` and `cast/BRIEF.md`. Ask only for things they can plausibly make and mark stretch items clearly.

## Sources to read

- `part15/README.md` for the new engine and look baseline.
- `part14/SCRIPT.md` and `part14/episode` files for the series script style, as read only examples, not continuity.
- `episodes/series-state.md` only for Marv and Gus voice names and faces, not for plot.
- The four asset briefs named above.

## Deliverables

- `script/SCRIPT.md`: working title, logline, tone, cast with role and voice, wardrobe notes, the one word opening hook, then ordered beats with frame ranges. Every dialogue line has a stable ID, exact words, speaker and visible cast. Mark joke and action landmarks. End with the last image and the payoff.
- `script/BOARD.md`: a shot table that covers the whole film. For each shot give shot ID, start and end frames, duration, camera and lens and movement, framing, action and staging, speaker, cast visible, props and set pieces needed, and notes on the cut. Group shots into beats. Include a short list of continuity or asset dependencies the production session must honour.
- `script/REPORT.md`: what you decided, why the hook works, running time, shot count, dialogue count, open questions for the user, and your start and finish time.

## Working style and limits

- Be concrete and shootable. Every action must be visible on screen in vertical framing, with simple geometry and clear staging. Avoid stunts that need crowd simulation, water or fire simulation, or dozens of moving actors. Limit visible henchmen to a manageable number.
- Keep the story causally connected: each beat causes the next, and the climax resolves the rescue and the escape.
- Aim to finish inside about 25 minutes of work.
- Check you wrote nothing outside `experiments/part15/script/` when done.
