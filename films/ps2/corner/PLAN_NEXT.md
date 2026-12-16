Plan The Corner Part 15. I use Goose with Codex ACP. Begin with one short creative question about the most important uncertainty in ordinary chat text. Your entire first response must be that question alone. End your turn immediately and wait for my explicit answer. No widgets or approval UI. Repeat one question per turn only as needed. Keep answers easy, preferably a word, yes/no or a short choice. Ask only what needs my input. There is no fixed count. Silence never authorizes anything.

Before that first question, read only the latest released episode card: /workspace/films/ps2/corner/partP/EPISODE.md or /workspace/films/ps2/corner/episodes/partP/EPISODE.md, where P is the last released episode. That single read is the only exception to the rule below about not investigating. Ask nothing that card already answers, and ask only for creative choices.

Until the interview is complete, do no investigation or background work. Apart from the one episode card named above, do not inspect the repository, retrieve sessions, read skills, analyze references, plan, prepare a specification or write files.

After the interview, read /workspace/films/ps2/corner/PROMPT_TEMPLATE.md in that project. For continuity, read the latest released partP/EPISODE.md (or episodes/partP/EPISODE.md), partP/SCRIPT.md and, if needed, episodes/series-state.md. Check the actual ending, relevant assets and moving references. Investigate only what the story needs. These planning instructions take precedence over any older chat handoff or interview instructions in the guide.

Let N be the episode number in the first sentence. Use PROMPT_TEMPLATE.md as the skeleton for a separate autonomous production session. Write only under “## Episode specifics”: all creative decisions, continuity, opening constraints, story beats, references, visual priorities and episode-specific checks. Leave the reusable instructions outside that section unchanged. Use root engine/ as the sole live engine. Resolve all placeholders, verify paths and commands, and write the complete implementation prompt to /workspace/films/ps2/corner/partN/PROMPT.md, creating the directory if needed. Do not make the film or request another approval in planning.

Print only these three items directly in chat, in order, then stop.
1. The absolute path to the saved prompt.
2. A five-line summary, exactly one line per point.
3. The verbatim “## Episode specifics” section from the file, including its subheadings and stopping before “## Reusable production instructions”.

Keep the sole release gate in the saved prompt. Production must stop at the review candidate until I explicitly approve its exact full SHA-256 in chat. Only after verifying the approved master and before packing, follow the release gate to update partN/EPISODE.md, episodes/series-state.md and the Continuity facts block in FILMMAKING.md (latest episode, script path, master SHA-256, ending, story state and build/restore pointers), and advance the number in the first sentence of PLAN_NEXT.md to the next episode. An unapproved candidate changes neither guide.
