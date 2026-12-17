# FILMMAKING.md split (proposal; do not apply in Phase 2)

Current FILMMAKING.md is 42,090 bytes, 249 lines. All sizes below are UTF-8 bytes from 2026-12-14.

| Current section (lines) | Bytes | Move to |
|---|---:|---|
| Start here (1-6) | 1,166 | keep |
| Two separate sessions (7-12) | 941 | keep |
| Release gate (13-38) | 3,330 | trim to ~1,100 here; detail to PRODUCTION_RULES.md |
| Storage and delivery (39-44) | 861 | PRODUCTION_RULES.md |
| Permanent opening rule (45-50) | 945 | keep |
| Production playbook (51-62) | 2,121 | keep |
| Executable map (63-89) | 3,935 | keep (regenerate with repo_map.py) |
| Continuity facts heading + current Part 11 (90-135) | 7,375 | part11/EPISODE.md (15-line card) and episodes/series-state.md |
| Historical Part 10 (136-178) | 6,912 | episodes/FILMMAKING-ARCHIVE.md |
| Reusable production from Part 10 (179-209) | 5,891 | episodes/FILMMAKING-ARCHIVE.md (or merge reusable facts) |
| Historical Part 9 (210-240) | 6,088 | episodes/FILMMAKING-ARCHIVE.md |
| Restoring historical Part 9 (241-244) | 731 | episodes/FILMMAKING-ARCHIVE.md |
| Earlier continuity (245-249) | 1,794 | episodes/FILMMAKING-ARCHIVE.md |

Keep in FILMMAKING.md: start, two sessions, a short release gate (approval is the exact candidate SHA; link
to PRODUCTION_RULES and `release/README.md`), opening rule, playbook, executable map, and a three-line
“Continuity facts” pointing to the latest `partN/EPISODE.md` card and `episodes/series-state.md`.
Estimated result: about 10.6 KB (target <= 12 KB), down from 42.1 KB.

New/updated destinations:
- `PRODUCTION_RULES.md`: the current reusable template section plus moved release-gate detail, storage and
  delivery, waiting/log rules, guide-draft rule and Goose code-mode note (about 10-12 KB, loaded by reference).
- `episodes/FILMMAKING-ARCHIVE.md`: the five moved continuity/historical sections (about 28.8 KB), read only
  when inspecting an old episode.
- `partN/EPISODE.md`: at most 15 factual lines per episode; latest card is the continuity read for planning.
- `episodes/series-state.md`: one short current-state block (latest episode, master SHA, ending, open threads,
  build/restore pointers); planner reads the card first and this file only when needed.
- `FILMMAKING.md` “Continuity facts”: three lines pointing at those files, no duplicate prose.

After applying: run `python3 -B repo_map.py`, `python3 -B repo_map.py --check`, and `corner lint` (F4 should
report FILMMAKING <= 12 KB, PROMPT <= 10 KB, PLAN_NEXT <= 4 KB). Keep the packed copy byte-identical to the live
guide at release.
