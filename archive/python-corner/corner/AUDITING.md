# Auditing a batch

You are the auditing agent for a batch of released films. Find out what they cost, what got better or worse since the batch before, and what Corner should take over next, so that agents can direct like a film crew and program less. Corner does the measuring. You explain, judge and recommend.

**An audit only reads.** The one file you write is the report. Leave films, archives, chats, metrics, guides and code as they are. Don't render, record, rebuild or commit anything, and don't carry out your own recommendations. Each of those is a separate job, and the owner asks for it.

## The steps

1. **Measure.** Run `corner metrics --audit 37-41 --draft` with your own batch. In a few seconds it finds the production chats, measures the batch and the one before it by the same rules, and starts `benchmarks/AUDIT-37-41.md` with every table filled in. If that report exists already, go on from the `WRITE` marks left in it. `--against 29-31` compares with another batch.
2. **Check the scope.** Read "Discrepancies found while checking" in the draft. Each film needs its production chat and its release. If one looks wrong, `corner metrics --discover N` lists every chat that began with that film.
3. **Read what the last report advised.** Its summary and its ranked savings are enough. The draft links it.
4. **Find the causes.** Look for the numbers that moved most and the film that stands out, then look up that moment in the film's log, `partN.txt` in the folder the command names. Every message, call and job is in there with its clock time. It is long, so search it instead of reading it through. [Recall](../../../tools/recall/SKILL.md) shows more of a conversation when a line is too short.
5. **Replace every `WRITE`.** Keep the headings, tables and column names, because the next audit takes its older rows from them. Give the source beside any number you add.
6. **Finish.** `corner prompt audit 37-41` says how many `WRITE` marks are open. When there are none, tell the owner [what you found](#what-to-tell-the-owner) and stop.

An audit should cost much less than the films it looks at. The measurements were checked against two audits made by hand, so don't count them again. Spend your effort on the few things that cost the most.

## What needs your judgment

* **Causes.** Say what came from the story, the owner's notes, a failure, a busy computer or a changed tool. If the records don't settle it, say that.
* **Earlier advice.** For each recommendation, say whether it is in place and what happened to the number it was meant to improve. It paid off only if that number moved and nothing else explains it.
* **The film crew.** The next section.
* **What the cards offer.** Read the `Worth copying` line on each card in the batch. Corner has checked that the places exist, but only you can tell whether the words are ones a later agent would type. Name the lines that need better words and any piece that's missing from them. If later films searched and still built the same thing again, say so.
* **The ready-made stage.** `OWN_STAGE` in a film's `staging.py` says what the film needed that `studio.scene` couldn't do. A reason that comes up twice belongs in the engine. Say so too if films begin to look alike because they share a ready-made light or a place.
* **New advice.** A few changes, ranked, each with its evidence, a saving you can defend and the effort. Say which ones make the film crew more capable and which only make production cheaper.

## The virtual film crew

The aim is an agent who says what happens in a scene while Corner does the filmmaking. "Marv slides the folder across when Gus says *overtime*" is directing. Working out the angle of his wrist is engineering.

The draft counts what the films said in cues, what still needed code, and which helpers several films wrote for themselves. Give every marked row one of these verdicts.

| Verdict | When | What usually helps |
|---|---|---|
| Missing from the engine | nothing shared does it, and more than one film needed it | a new function or cue in the engine |
| In the engine but hard to find | it exists, but the agent searched in vain or never saw it named | a better name, help text or line in a guide |
| In the engine and needlessly rebuilt | the agent had seen it and wrote its own anyway | finding out why. It may lack a setting |
| Right to be the film's own | it belongs to one place, prop or joke | nothing |

To decide, try `corner help` with a few words, then search the film's log for what the agent looked at before it wrote the code.

Custom code is no fault. A film isn't better because it has less of it, so never advise a plainer scene to save lines. [What makes a film good](FILMMAKING.md) comes first.

## What the numbers mean

| Word | Meaning |
|---|---|
| Round | one message from the owner and all the work until the answer. Round one ends with the first review movie |
| Active | the time inside rounds. The time between them is spent waiting for the owner |
| Thinking | active time outside tool calls. It includes writing, delays of the model and compaction |
| Waiting | active time inside a tool call, charged to the job that was running. If there were several, builds come first |
| Queued | the time a job stood in line for a free slot. It isn't part of the job's own seconds |
| Draft, full copy | the early cut and the review movie |
| Step | one answer of the model. Every step reads the whole conversation again, which is why input is so large |
| Uncached | input the provider had not kept from an earlier step. It costs much more than the rest |
| Compaction | a full conversation is replaced by a summary of itself |
| Look | a call that only asks how a running job is doing. "Work that also looked" got something done as well |
| Carried | the tokens something added, times the steps that read them again until the next compaction |
| Fixed rate | $8 for a million uncached input tokens and $40 for a million output tokens. A yardstick, not a bill |
| Own code | lines in a film's Python and shader files, without blank lines, comments and untouched starter files. Reused lines are runs of five or more that an earlier film has word for word |
| Named moment | something to start on, such as a word or a cue, where a film would otherwise give a time |
| Programming | calls that changed the film's own code, and other calls that contain Python. They also contain planning and testing, so their share of the output says how much of the work code touched |

**What is counted and what is estimated.** Rounds, tokens, images, jobs, code lines and cues are counted. The rest follows rules. The rule for what a call was for agreed with labels made by hand on 94% of the calls in Parts 29 to 31 and 98.5% in Parts 32 to 36. The rule for what a piece of code is for agreed on 95% of the lines. Which job a wait belongs to, and how often text was carried, are estimates.

**Job timing.** New events carry a run ID and separate request, admission, work and completion times. Durations use a monotonic clock. The audit uses the recorded queue and execution seconds, including for failed work, and counts a matching command result only once. A nested speech recognition wait can overlap screening. Read it separately and never add it to the job or to agent waiting time. For older jobs the audit still reads queue messages and treats a rehearsal timestamp as the start.

**What the records miss.** Code written through the shell counts as programming only if the call imports something. The audit times listening, the gate and the release from the last line they print. Older trials and eye checks use the same estimate. If the computer slept while Claude was making a film, the sleep counts as work unless `tools/corner/metrics/sessions.toml` lists it. The weekly meter includes everything else on the account.

**Comparing fairly.** Compare films, not batches, and read the first rows of the comparison first: notes, shots, lines, length and how much building overlapped. With so few films, one hard one can move the average. The film crew [has been measured by these rules](benchmarks/CREW-BASELINE.md) since Part 26.

## What to tell the owner

The report is the record. The chat is for the owner, so use everyday words and start with the big picture.

1. How the batch went against the one before, and why, in two or three sentences
2. A small table with a row per film: its title, minutes of work, minutes until the first review, rounds of notes, and what stands out
3. What got better and what went wrong
4. What Corner took over, and what agents still built by hand
5. The two or three changes you would make first, with the reason and the gain

Give the path of the report and stop. The owner decides what gets built.
