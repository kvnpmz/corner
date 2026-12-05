# Deterministic Scripts: Chunk-Driver Reuse

Scope: documentation only. No code. No change to an existing file.

## Existing chunk driver in Bunker

Bunker already has this file:

`/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/render/render_chunks.py`

The `HARNESS.md` in the same tree records these rules:

- Checkpoint fields: `lookHash`, `engineHash`, `sceneModuleSha`, `done`, per-frame `pngSha256`, exit code and seconds.
- A frame is complete only when the PNG exists and its SHA matches the checkpoint.
- Write each frame to a `.part.png` file first. Then rename it with an atomic rename.
- A changed look hash, engine hash or scene-module SHA causes exit 2 before render.
- `--max-seconds` stops scheduling, saves the checkpoint and returns exit 3.
- Resume evidence is at `render/self_test/resume_evidence.json`.

## Reuse decision

Do not write a duplicate driver for port 7882.
Check other sessions for an existing driver before you add a driver.
Reuse the driver that already exists.
