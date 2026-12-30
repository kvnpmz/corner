# The scene checker

`corner check N` opens an episode's scene and tries to break it before you spend time on a render. It draws a few small test frames, moves lines earlier and later, and looks for people, props and sound that stop fitting together. It never makes a movie.

```sh
cd /workspace/archive/python-corner/corner
corner check N            # the normal check
corner check N --deep     # more cases, and a comparison of pictures
corner check N --replay   # repeat the saved failures while you repair them
```

You need locked takes and a finished `prep` first. The early cut and the review movie run the normal and deep checks for you, so use these commands while you work on a problem. The last line says `PASS` or `FAIL`. A failure names the rule and the frame. `--replay` only helps you find the cause and never counts as a pass.

**What it can't tell you.** It looks at small, raw pictures and at numbers. It can't judge the finished movie, the mix, lip sync, readable text, whether a hand looks like it is holding something, or acting. Watch and listen for those.

## Rules of your own

These are optional. Add one when the film depends on something that is easy to break without noticing, such as a cup that changes hands or a click that must land on a frame. Put them in `episodes/partN/preflight.py`:

```python
def inputs():
    return ["episodes/part26/audio/foley.wav"]


def constraints(play, c):
    from board import compose
    from blocking import grip_points, wrist_gap, cup_owner, cup_position, sight, tap_onset

    c.contact("grip", (42, 60), grip_points, tolerance=.003, every=True)
    c.clearance("wrist_table", (36, 60), wrist_gap, minimum=.002)
    c.ownership("cup", [(0, 42, "table"), (42, 60, "A")], cup_owner)
    c.continuity("cup_position", cup_position, max_jump=.025)
    c.eyeline("reply", (70, 90), sight, degrees=8)
    c.foley("tap", 42, tap_onset, tolerance_samples=400)
    c.dialogue("takes", compose, duration_frames=(-2, 4), lines=["offer", "reply"])
```

You write the small functions that measure the scene, here in `blocking.py`. The numbers are examples.

| Rule | Passes when | What your function returns |
|---|---|---|
| `contact` | two points stay within `tolerance` | `grip_points(f)` returns the two points |
| `clearance` | a gap stays at least `minimum` | `wrist_gap(f)` returns the gap. Negative means the surfaces have passed through each other |
| `ownership` | the right hand or place has the prop on every frame | `cup_owner(f)` returns one name. Give "in the air" or "shared" a name too, and make sure two owners at once can't look like one |
| `continuity` | something matches on both sides of a cut | the same fact for any frame, such as a costume, or a position with `max_jump`. It tests every cut unless you list some with `cuts=[51, 58]` |
| `eyeline` | the gaze points at its target within so many degrees | `sight(f)` returns the eye, the direction of the gaze and the target |
| `foley` | a sound starts on its frame | `tap_onset()` returns the sample where the sound really starts, measured in the audio |
| `dialogue` | the edit still works when a line gets shorter or longer | `compose(events)` from `board.py`. If the film keeps its length whatever the line does, add `check=lambda board, events: board["frames"] == play.N` |

Good to know:

* A span such as `(42, 60)` includes frame 42 and leaves out frame 60. `every=True` tests every frame of it. Otherwise the checker samples the span and always includes its ends, its middle and any cuts inside it. `(f, f + 1)` is a single frame.
* Positions are 3D points in the scene's own units.
* Measure the real pose, edit and audio. A function that repeats the number you hoped for proves nothing.
* For a sound, look for the first sample above a threshold in its own stem. The target is the first sample of the frame, plus `offset_samples` if you give one.
* Leave deliberate glances and jumps in time out of eyeline and continuity rules.
* Rule names use letters, digits, dots, underscores and hyphens, and each one is used once.
* List outside files the rules read, such as a stem or a model, in `inputs()`. Rules must only read. They never mix or save.

The pass line then shows `constraints=` and the number of rules. Parts 20 to 24 have real examples, such as [Part 24's wallet and glass](../archive/corner/part24/preflight.py).

### Other tests

The same file can also hold these. The names in the example are made up.

```python
def properties(play, st):
    def pockets(f):
        left, right = sorted(play.pocket_centers(f))
        assert left < 0 < right, (left, right)
    return {"wardrobe.pockets": (st.integers(0, play.N - 1), pockets)}


def frames(play):
    return [play.tie_reveal]


def check_frame(play, f, image):
    if f == play.tie_reveal:
        assert image.crop(play.tie_box).convert("L").getextrema()[1] > 150
```

`properties` tests a rule on many invented values, using [Hypothesis](https://hypothesis.readthedocs.io). `frames` adds frames to look at and `check_frame` tests their pictures. Raise an assertion with a short message, or return False. If a shorter edit leaves a saved built-in frame probe outside the cut, Corner reports its replacement near the new end. The original case stays on file. Invalid frames you request explicitly still fail.

## What it checks without being asked

Every check covers the real edit, the timing of gestures and cameras, the limits of the figures, speech and mouth movement, and the length and format of the mix. It draws the first and last frame, both sides of every cut and a few frames at random. The pass line counts the rest:

| Word | What it counts |
|---|---|
| `scenes` | invented scenes, up to 64 or 256 with `--deep`. They cover silent and spoken shots, voices from outside the picture, camera moves, glances, gestures and mouths |
| `retimed` | timing trials on copies of this film's own lines. Each line is tried one frame longer, and others from two frames shorter to four longer |
| `unfit` | trials that couldn't fit the scene and were set aside. The real edit must still pass. Use a `dialogue` rule for a range that has to work |
| `readback_runs` | with `--deep`, neighbouring frames drawn in both directions and compared |

The normal directed scene check repeats frame zero after seeking to the middle. On sampled frames, `suspect_exposure` reports low brightness variation or too much black or white outside the subtitles. Inspect these warnings before rendering. A solid picture fails here as it would at delivery. The legacy `allow_solid` hook applies only to older scenes without the directed timeline. The finished movie still gets a full decoded check.

## Running it directly

You rarely need this. `corner check N` runs the same thing from the workspace folder:

```sh
/workspace/venv/bin/python3 -B archive/python-corner/tools/video_check.py episodes/partN --force
```

`--force` ignores a saved pass, `--deep` and `--replay` work as above, and `--frames 14 93` adds frames. `--root` names another project folder, and `--legacy` is for films older than the current scene format.

**What it needs from an episode.** The starter files already provide all of this.

* `run` passes Python's arguments on and finds the episode's own code. Importing or drawing never saves a file.
* `play.setup(width, samples)` starts the renderer, `play.data()` prepares the movement and `play.render(f)` returns the picture of any frame, in any order.
* `play.shots` covers the film from frame 0 without gaps, and each shot has its own name. `play.N` is the number of frames.
* `shots.json` and `performance.json` agree with the running scene, at 30 frames and 48,000 samples a second unless they say otherwise. If there is a `board.compose(events)`, it reproduces the edit.

**Saved results.** They live in `~/.cache/video-check/`, separately for each project and part number. The number comes from the first line of `EPISODE.md`. A pass counts only while the checker, scene, prepared data, shared code, shaders, declared inputs and graphics device are the same. Saved failures stay until they are repaired.

**Installing and testing the checker**, from the workspace folder:

```sh
uv pip install --python venv/bin/python -r tools/video_check.requirements.txt
python3 -B -m unittest tools.test_video_check tools.test_video_constraints
```

The shared scene tests are `archive/python-corner/corner/engine/scene_checks.py` and `scene_trials.py`. To run them without an episode, use `/workspace/venv/bin/python3 -B -m unittest discover -s tests -p test_scene_checks.py` from `archive/python-corner/tools/corner`.
