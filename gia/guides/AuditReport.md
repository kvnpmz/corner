# Production audit · {SERIES} {PARTS}

Written {DATE} from local records, with the tables filled in by `gia metrics --audit {RANGE}`. Production ran {WHEN}, local time. {COMPARED} Every measure is defined in [AUDITING.md](../guides/AUDITING.md).

Scope is every production thread of {COUNT}, from each kickoff through the reply that confirmed the release. Planning, helpers, audits and other development are left out. No film, record or metric was changed.

## In short

WRITE: Five to eight bullets, the biggest first, each opening with its finding in bold. What did a film cost against the last batch, what got better, what got worse, what the film crew took over, what to change next.

## The films at a glance

{GLANCE}

{METER}

### Rounds

The gap is the wait for you before the round. Round one ends with the first review.

{ROUNDS}

### Timelines, local time

{TIMELINES}

## Where the active time went

{ACTIVITY}

Thinking is time outside a tool call, including writing, model latency and compaction. Waiting is time inside one, charged to the job it was for, builds first.

**What the calls were for.** Labels come from a rule. On Corner’s two hand-labelled batches it agreed on 94.0% and 98.5% of calls.

{PURPOSES}

### Phases

Active minutes · of them thinking · steps · input.

{PHASES}

### Commands

{COMMANDS}

{CHECKS}

## Top time sinks, with evidence

WRITE: Three to six numbered sinks, the costliest first. Give each its cause, minutes and the film and local time that show it. The tables below and the evidence files are the source.

**Drafts and full copies.** A result in words is the first reason in the job's own log.

{BUILDS}

**First voice jobs.**

{VOICES}

**Thinking before each call.**

{LENGTHS}

## Top token sinks, with evidence

WRITE: Two to four numbered sinks with their size. The two views below describe the same input and must not be added.

{TRIGGERS}

{CARRIED}

{LOOKS}

## The virtual film crew

GIA should let an agent direct, and take the technical filmmaking off its hands. Custom code is no fault in itself. A new place, prop or joke may well need some, and less code never makes up for a weaker film.

WRITE: What did these films say in cues that earlier ones had to program? What did the agents still build by hand, and was it creative or technical? Then a verdict for every row marked below.

**Said in cues.** Counted from each film's saved cues and voices.

{CUES}

**Left to the film.** Counted lines in the functions through which the engine lets a film do more than it does by itself.

{HOOKS}

**Own code.** Lines and copies are counted. The split by purpose is an estimate. On the old films it agreed with hand labels on 95% of lines.

{CODE}

**Writing code.** Counted by the rule used since Part 26. These calls also contain planning, looking and testing, so their share is what programming touched, not what it cost.

{PROGRAMMING}

**Helpers more than one film wrote for itself,** since Part 26. Small ones count as the same when they wrap the same calls, whatever a film named them. Verdicts are *missing from the engine*, *in the engine but hard to find*, *in the engine and needlessly rebuilt*, or *right to be the film's own*.

{RECURRING}

**The largest new pieces that are not scenery.** Same verdicts.

{LARGEST}

## Differences between the films

{DIFFERENCES}

WRITE: Why did the fastest and the slowest differ? Say what came from the story, from your notes, from failures and from the load.

## Against {BEFORE}

Both batches were measured by the same rules. They differ in size, stories, load and tools, so read the last column with the first five rows.

{COMPARISON}

WRITE: Which differences come from the films, their notes or the load on the laptop, and which from changed tools?

### Did the recommended changes land?

{ADVICE}

Changes to the engine, tools and guides between the two batches:

{CHANGES}

## Discrepancies found while checking

{ODD}

WRITE: Anything else that did not add up, or delete this line.

## Baseline for comparing later films

These rows travel from report to report. This batch is in bold.

{BASELINE}

{PACE}

{CREW}

WRITE: The three or four numbers to watch from Part {NEXT} on, each with its present value.

## Method and caveats

* **Sources.** Goose's session database, the backend records below, each film's folder or earlier archive, its card, and Git. All were read, none was written.
* **Counts.** Rounds, steps, tokens, images, compactions, jobs, code lines and cues are read directly. Goose's cost is its own estimate and doubles for long rounds, so the comparison adds one fixed rate.
* **Estimates.** Which job a wait was for, what a call was for, what a block of code is for, and how often text was carried along. [AUDITING.md](../guides/AUDITING.md) gives the known error of each.
* **Limits.** Trials, eye checks, listening, gates and releases are timed from their result lines, because the event log leaves them out. A shell edit without a recorded patch counts as programming if a call imports Python or names a Lua function or module.

{SOURCES}

## Ranked savings

Ranked by what a similar batch would get back, how sure that is, and the effort. The savings overlap, so do not add them.

| # | Change for Parts {NEXT}+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | WRITE | | | |

WRITE: A short paragraph for each row, with suggested wording where a guide should change. Say which rows make the film crew more capable and which only make production cheaper.
