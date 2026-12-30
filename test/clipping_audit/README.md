# Clipping audit on archived Parts 22 to 24

Checks the shared clearance gate against released episodes before it became automatic.

## What is here

* `scripts/demo.py` runs the gate's checker on one archived episode four ways. First with no declarations, then with the pairs that episode would declare, then with a known issue recreated, then with a figure sunk 4 mm into the floor. It writes `results/partN-<run>.json`.
* `scripts/gate_preview.py` runs the real `production.py gates` clearance step and the workprint line on an archived episode, using its own craft.py.
* `scripts/props24.py` and `scripts/rim24.py` split Part 24's hand findings by prop and measure the glass hand against the rim.
* `frames/` holds crops of the released Part 24 video at frames 896 and 897, the glass hand, and 819, 823 and 827, the card hand.
* `results/summary.txt` lists every run's headline and findings from the JSON records. The Part 23 records predate the last wording change, so their headlines print a sole below the floor as a negative height above it.

## Rebuilding the frozen tree

The scripts ran inside a scratch copy whose engine matches the archived direction receipts. It was deleted afterwards to free 1.9 GB. To rebuild it, export the release commit `7389911` with `git archive` for tools/corner, tools/video_check.py, tools/video_check.requirements.txt, corner/engine and corner/kit into `frozen/`. Copy corner/library, then each `archive/corner/partN` into `frozen/corner/episodes/partN` without versions, checks/night, checks/cli or checks/release. Restore `checks/night/options.json` from the receipt inputs and copy `corner/films/partN.md` to `EPISODE.md`. Then run from `frozen/corner`:

    sh episodes/part24/run /workspace/test/clipping_audit/scripts/demo.py

`DEMO_ONLY="automatic declared known sunk"` picks the runs. The scripts load the new mesh_checks, production and render_cut from /workspace/archive/python-corner/corner/engine by path, so the frozen receipts still match.
