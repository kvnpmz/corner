# Root authorization required before t13 correction

- Frozen `visual_budget.json` line 13: `still_resolution [720, 1280]`.
- Reference video: 1080x1920 (9:16), 1212 frames. The earlier 1440x1440 reference claim was false.
- Pass 2 rendered 1440x1440 square stills; its scores and verdict are invalid.
- Pass 3/3 at 720x1280 is available, but a corrected decoded-pixel review would be critic round 3/2.
- `ask_user` for explicit Root authorization timed out without an answer on 2026-12-03; no corrected render or review was run.
- Non-render prep completed: renderer/review decoders restored to 720x1280; both t13 metric JSONs moved from `rebuild/look/` to `rebuild2/look/evidence/`.
