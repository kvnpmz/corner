# context.md — 3D demo video. Setup is ready. Facts measured 2026-11-29.
## Job
Make a 3D animation video with a spoken script, natural voice, captions, to out/demo3d.mp4.
Do not use Blender. It is slow here and this job does not need it.
## Ready now (do not rebuild)
venv/ — python venv with piper-tts and kokoro-onnx installed. pip is PEP 668 locked, use venv/bin/pip.
voices/ — en_US-lessac-medium.onnx (+json), kokoro-v1.0.int8.onnx, voices-v1.0.bin. 176 MB total.
node_modules/ — three 0.187.0 and puppeteer-core 25.19.0 installed. Scripts must live under /workspace to resolve them.
assets/ — CC0 Poly Haven glTF: ArmChair_01, potted_plant_04. assets/fetch_model.py <id> adds more.
scene3d/scene.html — three.js page with an import map for bare "three" imports. Edit render.mjs for your shots.
scene3d/shoot.mjs — puppeteer frame grabber. scene3d/shoot.sh OUT N FPS MODEL_PATH wraps it.
## Proven commands
Voice, fast: venv/bin/piper -m voices/en_US-lessac-medium.onnx -f vo/s1.wav "text" (1.5 s audio in 1.1 s).
Voice, natural: venv/bin/python -c "from kokoro_onnx import Kokoro; ..." voices: af_heart, am_michael, bf_emma.
Render: ./scene3d/shoot.sh scene3d/frames 90 30 /assets/ArmChair_01/ArmChair_01.gltf
Result: 1280x720 WebGL 2.0 frames, 97-105 ms each, textures correct, camera orbits the model.
## Gotchas (each one cost time already)
Headless WebGL needs: --no-sandbox --use-gl=angle --use-angle=gl-egl (in shoot.mjs, keep them).
GLTFLoader fetches over http. Run python3 -m http.server 8123 --bind 127.0.0.1 in /workspace; shoot.sh does this.
Model URLs must be absolute: ?model=/assets/<id>/<id>.gltf. A relative path resolves under scene3d/ and 404s.
GLTFLoader imports bare "three", so scene.html needs the import map. Do not remove it.
Poly Haven needs a User-Agent header. ambientCG returns textures for model queries, so skip it.
## Edit and export
Use apps/filmcraft/usr/bin/filmcraft-cli (extracted, no FUSE). Ticks: 254016000000 per second.
Import frames or an mp4, place on V1/A1, captions.add, then file.exportMedia with burnCaptions.
Export speed: about 1 s of render per 4 s of 720p video. Add the VO on A1 and the captions on C1.
## Pipeline
script.json -> vo/*.wav -> frames/*.png at 30 fps -> filmcraft timeline -> export h264 -> ffprobe check.
30 fps x 60 s is 1800 frames, about 3 min of capture. Keep shots short, reuse frames on holds.
## Pair split
a: script.json, vo/, edit.jsonl, out/. b: scene3d/render.mjs, frames/, subs/. No shared paths.
Build brief: OUT_COLUMNS none, HARNESS none. merge.py accepts the word none (it used to fail).
CHECK: test "$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/demo3d.mp4 | cut -d. -f1)" -ge 60
## Rules
Simplified Technical English. No heredocs: write files with the write tool. Use rg, not grep.
No Blender. Verify every claim with a command. Do not rm outside pilot/.
