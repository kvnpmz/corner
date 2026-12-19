# Extend The Corner CLI before Part 18

Implement, integrate and test this upgrade now. This is a tooling job. Leave the actual Part 18 interview, story and production for my next session. Work autonomously through implementation and verification. I want to start Part 18 the usual way and have the AI use these tools from the first shot without another setup conversation.

## What I want to change

Let the AI write a short set of stage directions for a whole scene, edit a single beat and see the result. For example, “Cut to the windshield three frames before Gus finishes. Marv starts to answer, blinks and thinks better of it. Gus settles back.” The AI can translate plain English into a small structured file. The software should handle the frame calculations, smooth motion and checks. No extra AI service is needed.

## Start safely

- Check Git status and active jobs first. Preserve other work. Use /workspace/corner, its live engine, /workspace/tools/corner and the workspace Python environment. Read the current guides, REPO_MAP.txt, production rules, CLI README and item 12 of the CLI plan. Follow the live paths and code where older notes differ.
- Trace fork, prep, playback, verification and the isolated rebuild before editing. Inspect the archived Part 17 source as a reference. Keep earlier films, archives, shared asset originals, voice locks and the real corner/next untouched. Use an isolated test project with its own outputs, caches and logs. Check resolved paths before running anything that writes.
- Keep existing episodes working. Preserve every verification step, the exact SHA-256 approval gate and release behavior. No release, upload, push, destructive cleanup or unrelated refactor. Keep the renderer and delivery settings unchanged.

## Build the authoring tools

1. Extend the existing Python CLI. Provide short help, worked examples and compact output for listing actions, inspecting a shot or actor, checking a timeline, compiling a scene and previewing a selected beat. Follow the existing JSON, RESULT, dry-run, error and job conventions. Reuse existing build and review commands where practical. One file edit and one command should handle a whole scene.
2. Use a small, versioned, human-readable cue format with stable IDs. Support offsets before or after a line starts or ends, shot boundaries and named actions. Keep explicit frame timing available. Resolve from the locked recordings using the existing 48 kHz clock, 30 fps and exclusive ends. Preserve speech-driven mouth shapes, exact sample timing and captions. Keep speaker, visible cast, action, gaze and camera independent.
3. Ship working, adjustable actions for glances, blinks, head turns, nods, expressions, leaning, settling back and starting to speak then stopping. Include useful camera moves and cuts. Allow eye movement to lead the head, adjustable strength, timing and recovery, and different behavior for each character. Reuse existing rig and motion code. Keep one-off performances, unusual staging and custom Python possible. Document how to add a genuinely reusable action with a test. Keep episode-specific choices local.
4. Catch missing targets, invalid timing, circular references and competing instructions for the same body control. Support intentional blends explicitly. Give a short error pointing to the offending cue and a fix. Failed compilation must leave the last good outputs intact. Never silently fall back to old animation.

## Wire it into normal production

- Make the new path the default for new episodes starting with Part 18. Have corner fork set up the minimal wiring and blank authoring inputs without copying an old story or overwriting work. Keep the planning interview and approval flow intact. Update the reusable production instructions and AI kickoff guidance so a fresh session knows exactly what to write and run.
- Run the compiler as part of normal prep after take selection. Connect its output to playback, previews, workprints, candidate builds and checks. Verify that changing a cue actually changes the rendered performance. Part 17's play.py recomputes shots and cameras, so merely writing JSON can leave a change invisible. Keep one authoritative interpretation of the directions.
- Include all new inputs in dependency tracking, verification, source capture, archiving and isolated rebuilds. Invalidate outdated results when directions, take timing or action definitions change. Check for stale output before an expensive build. Preserve existing independent checks. Keep help and AI-facing instructions short.

## Prove it before calling it ready

1. Run baseline and regression tests, including the Corner CLI suite. Add tests for deterministic output, invalid cues, changed takes, failed writes, old episodes and fresh setup. Verify repeated setup preserves user edits and dry-run writes nothing.
2. In a disposable project, rehearse a fresh fork from Part 17 using the real CLI and default configuration paths redirected safely to the test project. Supply a small test scene. Go through normal prep, preview and verification without hand-patching generated wiring. Demonstrate that one cue edit reaches the picture, with unaffected beats preserved. Test the isolated rebuild path without promoting anything.
3. Recreate the ending of Four Stars from short cues in isolation. Use the actual line ID stop and shot ID peace. The exclusive line end is 1533, the cut is 1530, Marv's silent mouth opening peaks at 1542 and his blink peaks at 1550. Delay the line by six frames in the test. The cut must move to 1536, the mouth peak to 1548 and the blink to 1556 without manually changing any reaction. Check the actual rig and rendered sequence through the windshield, including Gus, lip sync, hands and eye direction. Compare against the original timing and matched frames. Report any visible differences.
4. Measure the effort to author and revise that beat with both approaches. Use actual token counts if available, otherwise label proxies such as author-written characters and tool calls. Exclude machine-generated frame data. Keep creative flexibility and picture quality ahead of a shorter file.

Fix regressions and rerun checks. Finish with a plain-English READY or NOT READY for Part 18, what changed, test evidence, remaining limits, how to undo only this upgrade, and the exact prompt I should use to begin the normal Part 18 planning session. If a required test is blocked, say precisely what remains unverified. Stop before starting Part 18.
