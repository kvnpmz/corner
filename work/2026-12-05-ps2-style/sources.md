# Sources / provenance

Read-only inputs (never modified). All derived files are under `/workspace/work/2026-12-05-ps2-style/`.

| path | sha256 | size | container duration | note |
|---|---|---|---:|---|
| /workspace/ref/ps2_refstyle.mp4 | 839e986133cc7e2a68f39a367649b8516784a28fe7ab766309cfb545858cff53 | 2952183 | 31.785261 | 31.667s video |
| /workspace/ref/ps2_refstyle2.mp4 | 4c6b8b153e1f7d8475abd4f9c997654ee859580364adb73ed83f5defddaf4f46 | 1982147 | 11.351701 | 11.331s video |
| /workspace/ref/ps2_refstyle3.mp4 | e125b14681f235f91e321cf12abe36bf8dd4684d935474790af2a32c4c16ebfe | 2211972 | 24.552245 | 24.440s video |
| /workspace/ref/ps2_refstyle4.mp4 | d50453c4e10f2f1f451d876d6ca4bede6501197152a316162806ef969a8595dd | 2383264 | 32.899819 | 32.800s video |

## ffprobe (streams)

All four: h264 yuv420p 720x1280 video + AAC 44100 Hz stereo (HE-AAC), no subtitle stream.

| file | fps | nb_frames | video dur | video kb/s | audio kb/s | audio frames | overall kb/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| ps2_refstyle.mp4 | 30/1 | 950 | 31.666667 | 672.7 | 66.0 | 685 | 743.0 |
| ps2_refstyle2.mp4 | 23917/1000 (23.917) | 271 | 11.330853 | 1325.6 | 68.0 | 245 | 1396.9 |
| ps2_refstyle3.mp4 | 25/1 | 611 | 24.440000 | 650.6 | 67.6 | 529 | 720.7 |
| ps2_refstyle4.mp4 | 30/1 | 984 | 32.800000 | 508.9 | 65.3 | 709 | 579.5 |

Original ffprobe JSON: `analysis/probe.json` (regenerate command in `analysis/probe.sh`).

**Same film at different lengths/encodes?** No. Different sha256, fps, frame counts and stories/captions (OCR in `frames/watch*/...`). They are variants of one branded format: the end card at `frames/ps2_refstyle-29.00.png` and `frames/ps2_refstyle4-26.63.png` has normalized 32x32 grayscale L1 distance **0.001** (near-identical), while same-time story frames differ (e.g. `ps2_refstyle-1.00.png` vs `ps2_refstyle4-0.00.png`: 0.158). Evidence in `analysis/measurements.txt`.

## Tool attempts

1. **rea-video decompose — fixed and rerun (2026-12-05).** The original command failed because `/root/.local/bin/rea-video` was a dangling symlink to the deleted `/workspace/rea-video/.venv/bin/rea-video`: `bash: line 1: /root/.local/bin/rea-video: No such file or directory`. Reinstalled pinned upstream commit `966fe40a3ca22bb15d3fab7935f0e24727163e20` entirely under `/workspace/tools/rea-video/`; the wrapper is `/workspace/tools/bin/rea-video`, and `REA_VIDEO_HOME` / `REA_VIDEO_MODELS` keep prefs and model caches in `/workspace/tools/rea-video/home/`. Smoke run on `ps2_refstyle2.mp4` (`analysis/rea_decompose_smoke`) succeeded in 65 s. Full run: `/workspace/tools/bin/rea-video decompose /workspace/ref/ps2_refstyle.mp4 -o /workspace/work/2026-12-05-ps2-style/analysis/rea_decompose --lang en` — 226 s, 12 shots, outputs `breakdown.json`, `VIDEO.md`, `report.html`, `packaging/`, `stems/`, `shots/`; `rea-video summary` works. Shot boundaries agree with `analysis/cuts.txt` on the late cuts (13.2, ~19.5, 20.733, ~21.5, 22.267, 24.7, 26.867, 28.933 s); rea adds four earlier/sub-frame cuts at 3.17/5.80/8.17/21.43 s that ffmpeg's `scene>0.25` missed. Verdict is low-confidence without a VLM (7/12 shots below 0.6), so captions and packaging timings stay cross-checked with watch-skill OCR rather than trusted alone.
2. **Equivalent decompose output:** ffmpeg scene detection with `select='gt(scene,0.25)',showinfo` per file; parsed times saved in `analysis/cuts.txt`; cut-adjacent frames at cut, -0.2 s, +0.2 s under `frames/`; per-shot table in `style.md` §8. `analysis/extract.sh` extracted 204 full-res frames.
3. **watch-skill watch** (exact flags `--detail balanced --max-frames 60 --no-index --out-dir frames/watchN`) succeeded on all four (logs `analysis/watch1.log` … `watch4.log`, frame folders `frames/watchN/frames/`). OCR found text in 14/7/13/15 frames. Local whisper fallback failed: `[watch-skill] local whisper unavailable (transcribe.local_failed)`; no transcript produced. A separate indexed run of file 1 is in `analysis/watch1index.log` and `frames/watch1index/`.
4. **watch-skill ask — vision unavailable.** Command: `watch-skill ask /workspace/ref/ps2_refstyle.mp4 'What visible objects and camera angles appear in this video?'`. Output included `[watch-skill] verify pass unavailable (vision.no_api_key)` and a refusal to guess (`confidence: 0.34`). No visual claim from this tool is used.
5. **glance — vision unavailable.** With `VISION_API_KEY`, `VISION_BASE_URL`, `VISION_MODEL` sourced (not printed) from `/root/.watch-skill/.env`: `glance: Vision API HTTP 400: {"type":"error","error":{"type":"MissingSessionID","message":"Request is missing x-opencode-session and cannot be routed efficiently..."}}`. No secret value is reproduced here.
6. **Substitution:** all visual reading was done directly by the analyst with `read_image` on the extracted frames and contact sheets (`analysis/sheets/*`). OCR text comes only from watch-skill RapidOCR logs and the visual check; no tool quotation is fabricated.
7. **Measurements:** ImageMagick `convert -colors 12 -format %c histogram:info:-` (24 frames), `-crop 40x40+X+Y -resize 1x1 txt:-`, `-colorspace Gray gray:-` percentiles; python3 stdlib k-means/line detection in `analysis/measure.py`; outputs `analysis/palette.txt`, `analysis/measurements.txt`, `analysis/typography*/...`. Audio: `ffmpeg loudnorm=print_format=summary`, `silencedetect=noise=-40dB:d=0.15`, `astats`, `mpdecimate`; outputs in `analysis/audio/`.

## Artefact map

- `frames/<file>-<seconds>.png` — 204 full-resolution 720x1280 samples (1 fps + cut ±0.2 s).
- `frames/watchN/frames/frame_*.jpg` — watch-skill frame folders (kept).
- `analysis/sheets/*.png` — labelled sheets (≤9 frames/sheet), `all_videos.png`.
- `analysis/palette.txt`, `analysis/measurements.txt`, `analysis/typography_refined.txt` — numeric tables.
- `analysis/audio/` — loudnorm summary transcripts, astats RMS windows, silence-detection output.
