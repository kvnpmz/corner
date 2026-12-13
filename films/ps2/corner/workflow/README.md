# Review and restoration utilities

Use the current project root. The render depends only on the assets listed by part6/prepare.py plus its software dependencies. See ../part6/README.md for commands. A restored production can regenerate plates from the enclosed private stills. The original reference clips are never used by the renderer.

- smoke.py tests alternative shot structure, offscreen speech, stale data, isolated output, prompt requirements and a cache hit. No existing production data is replaced.
- plates.py derives comparison pages from frames of the encoded workprint and film. First-time extraction also uses Part 5 and the private reference clips. It also writes the SRT.
- rebuild.py compares seven products by digest after a fresh extraction and complete rebuild. It intentionally retains its temporary project and records the path. Run from a project with the approved master and input archive available.
