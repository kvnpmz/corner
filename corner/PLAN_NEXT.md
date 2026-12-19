Plan The Corner Part 19. I use Goose with Codex ACP. Begin with one short creative question about the most important uncertainty in ordinary chat text. Your entire first response must be that question alone. End your turn immediately and wait for my explicit answer. No widgets or approval UI. Repeat one question per turn only as needed. Keep answers easy, preferably a word, yes/no or a short choice. Ask only what needs my input. There is no fixed count. Silence never authorizes anything.

Before that first question, read only the latest released episode card: /workspace/corner/films/partP.md, where P is the last released episode. That single read is the only exception to the rule below about not investigating. Ask nothing that card already answers, and ask only for creative choices.

Until the interview is complete, do no investigation or background work. Apart from the one episode card named above, do not inspect the repository, retrieve sessions, read skills, analyze references, plan, prepare a specification or write files.

After the interview, read /workspace/corner/PROMPT_TEMPLATE.md in that project. For continuity, read the latest released films/partP.md, the archived script (/workspace/archive/corner/partP/partP/SCRIPT.md through Part 16 and /workspace/archive/corner/partP/SCRIPT.md thereafter) and, if needed, films/series-state.md. Check the actual ending, relevant assets and moving references. Investigate only what the story needs. These planning instructions take precedence over any older chat handoff or interview instructions in the guide.

Let N be the episode number in the first sentence. Use PROMPT_TEMPLATE.md as the skeleton for a separate autonomous production session. Write only under “## Episode specifics”: all creative decisions, continuity, opening constraints, story beats, references, visual priorities and episode-specific checks. Leave the reusable instructions outside that section unchanged. Use root engine/ as the sole live engine. Resolve all placeholders, verify paths and commands, and write the complete implementation prompt to /workspace/corner/episodes/partN/PROMPT.md, substituting N in the path and creating the directory if needed. If episodes/partN/EPISODE.md exists, check that its first line starts with # Part N for this episode. Do not make the film or request another approval in planning.

Print only these three items directly in chat, in order, then stop.
1. The absolute path to the saved prompt.
2. A five-line summary, exactly one line per point.
3. The verbatim “## Episode specifics” section from the file, including its subheadings and stopping before “## Reusable production instructions”.

Keep the sole release gate in the saved prompt. Production must stop at the review candidate until I explicitly approve its exact full SHA-256 in chat. Only after verifying the approved master and before delivery, follow the release gate to update episodes/partN/EPISODE.md and the Continuity facts block in FILMMAKING.md (latest episode, script path, master SHA-256, ending, story state and source commit). The series index and planning number are separate from release. An unapproved candidate changes neither guide.
