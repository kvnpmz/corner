# Pocket TTS

GIA uses the offline Vulkan build of Pocket TTS for Marv (`marv`) and Gus (`javert`). Marv always uses his approved Closer profile. Jean is retired. Keep the older recordings and references for historical projects. Other characters use [Phonon](../phonon/README.md).

```
tools/pocket-tts/say marv "Gus. Don't look now." out.wav
```

`say VOICE TEXT OUT.wav [SEED]` runs one Vulkan worker and writes a 24 kHz mono WAV. Omit the seed for a new variation. `say --version` reports the Pocket engine and model revision. Both the standalone command and GIA require a hardware GPU. The worker is compiled with `GGML_CPU=OFF` and `GGML_VULKAN=ON`.

## GIA auditions on Vulkan

`gia build N voices` uses the `[pocket]` settings in `gia.toml`. With `backend = "vulkan"` and `workers = 3`, each audition uses up to three resident Pocket TTS workers for new Marv and Gus readings. `limits.voice_slots` controls how many auditions may run at once. The studio keeps it at one. Marv’s finishing pass runs on the CPU while the GPU works on subsequent readings. The workers exit before Nano listens.

GIA checks the existing libraries first. GPU takes carry their own engine key and a `-vulkan-` marker. Each delivery and alternate tag gets a stable seed independent of worker order. Give a reading a fresh tag to audition it again. Projects without a `[pocket]` section default to Vulkan and three workers. A CPU setting is rejected for new readings. Previously saved takes and decisions retain their original engine.

`tools/pocket-tts/say --vulkan-check` verifies the model and lead voice checksums, opens the model and reports the device. A failed GPU request stops the audition. GIA passes a JSON array of `voice`, `text` and `seed` values to `say --vulkan-batch WORKERS EMPTY_DIRECTORY` over standard input. Outputs are numbered from zero in request order. GIA validates the complete batch before adding takes to the cache.

### Rebuilding the local Vulkan worker

Use a clean checkout of [pockettts.cpp](https://github.com/ServeurpersoCom/pockettts.cpp/tree/0faec4668fb40dc363685d75343d5f9f5f08c978) at `0faec4668fb40dc363685d75343d5f9f5f08c978` with its pinned ggml submodule. Build on the target machine with a C++17 compiler, CMake, Ninja, Vulkan development files, glslc and SPIR-V headers. From this directory run `./build-vulkan.sh /path/to/pockettts.cpp /path/to/build`. Extra arguments pass through to CMake. It installs `bin/pocket-vulkan` and both licenses.

Place the [English April 2026 F32 conversion](https://huggingface.co/Serveurperso/pocket-tts-GGUF/resolve/b5a0115aee9658c110d747debb03edd548c4b9c7/pocket-tts-english_2026-04-F32.gguf) in `model/english-04-F32.gguf`. The expected SHA-256 is `26a14eff2cc59a2de6c893a745e505110be8ec588f19a3ff0b219cdbf66217d1`. The original model is Kyutai Pocket TTS, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The compiled worker and weights stay local. Run `./say --vulkan-check` after restoring them.

## Voice assets and historical files

The two active embeddings are `voices/marv.safetensors` and `voices/javert.safetensors`. The old standalone binary, tokenizer, YAML, original model and Jean profile below are historical files. Neither GIA nor `say` calls the old binary.

| Piece | Source | In git |
|---|---|---|
| `bin/pocket-tts`, `bin/LICENSE` | kyutai-labs/pocket-tts release v4.0.1, `pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz`, SHA-256 `9abff0aa138a804e44052952d8c3bdaae247fb267ca8f4b83fe178897d1a0559` | no |
| `model/model.safetensors` | `kyutai/pocket-tts-without-voice-cloning`, `languages/english_2026-04/model.safetensors` at `d29db7978e464fb90cb3359ee0c69a273b9142cc` | no |
| `model/tokenizer.json` | the same repo, `languages/english_2026-04/tokenizer.json` at `00eac05ed3d16bdc3f6b5d598874019c34a89214` | no |
| `voices/jean.safetensors`, `voices/javert.safetensors` | the same repo, `languages/english_2026-04/embeddings/` at `a3055dcb533cf2ec90458008a01e7cef550bae2a` | no |
| `voices/marv.safetensors` | Closer Marv profile, backed up as `test/tts_audition/marv_accent/profiles/d-strong-332.clear.safetensors` | no |
| `english_2026-04.yaml` | the binary's built-in `english_2026-04` settings, with the model paths pointed here and the comments taken out | yes |
| `say`, `pocket_batch.py`, `vulkan-worker.cpp`, `build-vulkan.sh`, `marv.py`, `marv_tone.py`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

`sha256sum -c SHA256SUMS` checks the voice files and historical assets. `./say --vulkan-check` checks the active Vulkan installation.

## Marv

Use `say marv` to hear the current voice. The approved example is `test/tts_audition/marv_accent/closer/0-Short-liked-closer-Gus.wav`, where Marv speaks second and Gus third. The launcher applies the timing, pitch and finish of that audition to each new performance.

`marv.py` measures the spoken part using Corner's silence detection. It counts contractions and hyphenated words as single words and targets 5.5 words per second. FFmpeg's `atempo` speeds up slower reads by at most 7%. Quick reads keep their timing. Then `marv_tone.py` uses Praat to lower and narrow the pitch contour. It cuts 4.5 dB above 7.5 kHz, which softens the s sounds, and applies `sound.speech`, the dialogue treatment Corner gives every voice. The launcher adds 300 ms of silence at each end, which Corner trims before scheduling. Gus bypasses this processing.

GIA keeps the `pocket-marv-atlanta-clear-v1-` prefix on finished Marv recordings. The mixer skips the dialogue processing already applied. It also recognizes `pocket-marv-deadpan-tone-v1-` for older films. Preserve those files and all original voice references.

The offline launcher uses FFmpeg and the workspace Python environment with NumPy, SciPy and `praat-parselmouth==0.4.7`. When rebuilding that environment, install the pitch dependency alongside the existing numerical packages with `uv pip install --python /workspace/venv/bin/python praat-parselmouth==0.4.7`. No audition files are required at runtime.

The source is `test/tts_audition/marv_accent/references/originals/d-strong-332.wav`, an 8.5 s synthetic voice designed from text with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2). It uses the seed of the first Marv and a description that opens on a strong Southern Black Atlanta accent. The request is in `test/tts_audition/marv_accent/requests/d-strong-332.json`. `scripts/clear.py` in that folder prepared the reference once. It adds bass and takes out ringing near 3 kHz as before, then lifts the top by 12 dB, lifts the consonants by 10 dB more and cuts the top of the vowels by 18 dB. That contrast is what makes the voice sound close to the microphone. The encoder received `references/prepared/d-strong-332.clear.wav` followed by 0.64 s of silence. The auditions and measurements are in `test/tts_audition/marv_accent/README.md`. The voice before this one is `test/tts_audition/pocket_voices/cleaner_marv/profile/marv-clean.safetensors`, made from `test/tts_audition/pocket_voices/Marv.wav`.

The export used [KevinAHM's English 2026-04 ONNX conversion](https://huggingface.co/KevinAHM/pocket-tts-onnx/tree/58a6d00cf13d239b6748cb0769f35c580a8f606c/onnx/english_2026-04) of [Kyutai Pocket TTS](https://huggingface.co/kyutai/pocket-tts) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The saved voice contains the six layers of attention state and their offsets in Pocket TTS format. For everyday recording, `say` loads this file directly and needs no encoder.

Keep the voice file with the local production backups. To restore a missing copy on this machine, run from the workspace root.

```sh
install -D -m 644 test/tts_audition/marv_accent/profiles/d-strong-332.clear.safetensors tools/pocket-tts/voices/marv.safetensors
cd tools/pocket-tts && sha256sum -c SHA256SUMS
```
