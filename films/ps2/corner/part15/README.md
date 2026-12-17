# Part 15 • Open Channel

Standalone, 58 seconds, 1,740 frames, 35 shots. See [SCRIPT.md](SCRIPT.md) and `PRODUCTION_RULES.md` in the project root.

- The two voice banks are in readings.py. The hash lock in approved.json covers voice selections alone.
- board.py and acting.py give the edit, camera paths and performance. prepare.py conforms them to each recorded line.
- locations.py, characters/formal.py and characters/officer.py implement the three locations, wardrobe and additional cast. The release runs play.py with the engine in `part15/frozen/engine/`. The desk contact hooks are in room.py.
- audio/mix_part15.py builds four 48 kHz stereo stems and the master. The two tongue clicks are locked to the lip shapes in board.CLICKS.
- The approved master is `out/part15.mp4` and the separate captions are `out/part15/captions.srt`. See [EPISODE.md](EPISODE.md) for the approved hash.
- For an offline rebuild, verify the production ZIP, extract into an empty directory and check `input-manifest.json`. Follow the commands under `[rebuild]` in `part15/release.toml` for step 3 of RESTORE.md. The default candidate command is for development only.
- The release configuration includes both take banks, the cast files and a local copy of the checker. The original configuration hashed in `render.json` is preserved in `out/part15/verification/channel/render-release.toml`.
- The previous table test, The Icing, remains in out/part15/verification/v6_study/look/table.mp4. Its source, wrapper and original audio are preserved in out/part15/verification/channel/study.tar.gz, excluding the unchanged runtime. The benchmark and test footage belong to that setup.
