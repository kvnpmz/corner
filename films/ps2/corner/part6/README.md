# Bed and Breakfast • The Corner 06

Use Bash from the directory containing `build_part6.sh`. See [FILMMAKING.md](../FILMMAKING.md) for the series entry point.

```sh
bash build_part6.sh voices
bash build_part6.sh prep
bash build_part6.sh turn
W=360 C=4 L=selects bash build_part6.sh preview 0 35 124 352 738 926 1410 1535
bash build_part6.sh clip 1381 1566
bash build_part6.sh fit
bash build_part6.sh workprint
bash build_part6.sh
bash build_part6.sh verify
sh part6/run workflow/smoke.py
sh part6/run workflow/plates.py
bash build_part6.sh pack /tmp/production.zip
python3 workflow/rebuild.py /tmp/production.zip
```

The master build checks inputs, conforms, mixes, exports, uses Blender if installed, encodes to a candidate and verifies before replacing `out/part6.mp4`. No manual approval needed to rebuild. A failed rebuild can replace derived data, so restore in a fresh directory. A full preview uses `out/part6/review.mp4`. The first workprint at `out/part6/workprint.mp4` and its historic `wp_source` are never overwritten. The clip range excludes its final frame. For faster inspection after prep, use `W=288 L=look sh part6/run part6/play.py 20 149 756`. Preview width must yield an even height, e.g. 288 or 360. The optional plates command uses saved internal stills and turn/fit tests. On a fresh extraction run turn and fit before plates. Use the enclosed comparison sheets for historical context.

## Dependencies and restoration

Preserve `Part-6-production.zip`. A Git checkout alone lacks models, textures and approved audio. Extract to a new directory, enter it and run `bash build_part6.sh`. Use `bash` and `sh` explicitly because some ZIP extractors do not retain executable bits. Verify SHA-256 against `input-manifest.json` before rebuilding. `workflow/rebuild.py` does this automatically when run against a built source project. It erases derived files only inside a newly extracted temporary directory, rebuilds and compares hashes, leaving a restoration log there.

Tested on Linux x86-64, Python 3.14.10, FFmpeg and FFprobe 6.1.6 with libx264, AAC and ebur128, Mesa Iris Xe EGL OpenGL 3.3, DejaVu TTF fonts under `/usr/share/fonts/TTF`. See requirements.txt. The archive keeps the existing CPython graphics wheels under `part5/lib`. Install compatible dependencies in a clean environment if moving machines. The wrapper can use uv. Blender 5.3.1 at `/workspace/tools/blender/current/blender` is optional for snapshot checks. Exact GPU and encoder bytes can vary across hosts.

The two moving leads come from the series rigged cast and shared mesh code. Destiny is on the speaker only. The seated extras come from `media/part3`. The booth, props, cook, background, music, atmosphere and effects were built for this episode. The three plaster, wood and concrete images in `media/part5/textures` are Poly Haven CC0. No Polyfork booth geometry or car radio was used. Local reference images are comparison evidence only.

## Editing

- Each pipe-delimited row in SCRIPT.md is ID, character, spoken words, direction. `board.py` defines shot anchors and pauses. Initial diagrams are historic. `cut.py` writes conformed diagrams and both versions of the shot metadata. The full moving lens and gaze tracks are in cameras.json and animation.json. `play.py` owns performances, the hand paths, prop contact and camera offsets. `articulation.json` stores jaw, fricative, rounded and wide responses. Use the board for initial lens setups, then inspect actual animated lenses.
- Voice creation uses the local raea 0.1.14 binary and models only for misses. Keys include exact text, voice, engine version and take label. `voices` writes audition.wav and audition.json under out/part6. Change a take label in cut.py for a new read. Listen before running `bash build_part6.sh approve` to intentionally update the lock. Restore approved files from the archive for reproducibility. Generating the same words again can differ. The separate Mwah fragment is locked in foley.json. Never overwrite an accepted raw recording.
- Stems, float premix and 24-bit mix are under audio/part6. Dialogue, foley, music and atmos sum at unity before limiting. Captions are separate. See out/part6/verification for speech.csv, every frame’s measurements and the page map. Check encoded motion and listen after changes. `verify` rejects stale inputs and outputs. `turn` and `fit` are for inspection, not the film renderer.
