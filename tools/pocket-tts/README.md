# Pocket TTS

Kyutai's official standalone Pocket TTS, set up to speak Marv (`marv`) and Gus (`javert`) without a network connection. `engine/sound.py` in The Corner calls it for those two voices. Every other character uses [Phonon](../phonon/README.md).

```
tools/pocket-tts/say marv "Gus. Don't look now." out.wav
```

`say VOICE TEXT OUT.wav [SEED]` writes a 24 kHz mono WAV. Pocket TTS has no seed, so the fourth argument is accepted and ignored, and each run gives a slightly different take. `say --version` prints `pocket-tts 3.3.0`.

| Piece | Source | In git |
|---|---|---|
| `bin/pocket-tts`, `bin/LICENSE` | kyutai-labs/pocket-tts release v4.0.1, `pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz`, SHA-256 `9abff0aa138a804e44052952d8c3bdaae247fb267ca8f4b83fe178897d1a0559` | no |
| `model/model.safetensors` | `kyutai/pocket-tts-without-voice-cloning`, `languages/english_2026-04/model.safetensors` at `d29db7978e464fb90cb3359ee0c69a273b9142cc` | no |
| `model/tokenizer.json` | the same repo, `languages/english_2026-04/tokenizer.json` at `00eac05ed3d16bdc3f6b5d598874019c34a89214` | no |
| `voices/jean.safetensors`, `voices/javert.safetensors` | the same repo, `languages/english_2026-04/embeddings/` at `a3055dcb533cf2ec90458008a01e7cef550bae2a` | no |
| `voices/marv.safetensors` | Closer Marv profile, backed up as `test/tts_audition/marv_accent/profiles/d-strong-332.clear.safetensors` | no |
| `english_2026-04.yaml` | the binary's built-in `english_2026-04` settings, with the model paths pointed here and the comments taken out | yes |
| `say`, `marv.py`, `marv_tone.py`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

A missing model file can be downloaded again from `https://huggingface.co/kyutai/pocket-tts-without-voice-cloning/resolve/<revision>/<path>`, with the revision and path from the table. `sha256sum -c SHA256SUMS` checks the installed files. The settings file holds absolute paths, so moving this folder means editing its two `_path` lines.

## Marv

Use `say marv` to hear what Corner records for M. The approved example is `test/tts_audition/marv_accent/closer/0-Short-liked-closer-Gus.wav`, where this voice speaks second and Gus third. The voice file supplies the speaker, with a stronger Atlanta accent than the voice before it and crisp consonants of its own. The launcher applies the timing, pitch and finish of that audition to each new performance. Choose readings and pause edits for each scene in [the recording workflow](../../archive/python-corner/corner/DIRECTING.md#script-and-voices).

`marv.py` measures the spoken part using Corner's silence detection. It counts contractions and hyphenated words as single words and targets 5.5 words per second. FFmpeg's `atempo` speeds up slower reads by at most 7%. Quick reads keep their timing. Then `marv_tone.py` uses Praat to lower and narrow the pitch contour. It cuts 4.5 dB above 7.5 kHz, which softens the s sounds, and applies `sound.speech`, the dialogue treatment Corner gives every voice. The launcher adds 300 ms of silence at each end, which Corner trims before scheduling. Gus bypasses this processing.

Corner caches the finished recordings under `pocket-marv-atlanta-clear-v1-`. The mixer recognizes that prefix and skips the dialogue processing already applied. Scene levels and effects still work. It also recognizes `pocket-marv-deadpan-tone-v1-`, the finished takes of the voice before this one. Keep `jean` and all earlier takes for older films. Bump `MARV_REVISION` in `archive/python-corner/corner/engine/sound.py` when the profile, timing or tone changes, and add the outgoing prefix to `MARV_FINISHED` so its takes still play through the mixer untouched.

The offline launcher uses FFmpeg and the workspace Python environment with NumPy, SciPy and `praat-parselmouth==0.4.7`. When rebuilding that environment, install the pitch dependency alongside the existing numerical packages with `uv pip install --python /workspace/venv/bin/python praat-parselmouth==0.4.7`. No audition files are required at runtime.

The source is `test/tts_audition/marv_accent/references/originals/d-strong-332.wav`, an 8.5 s synthetic voice designed from text with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2). It uses the seed of the first Marv and a description that opens on a strong Southern Black Atlanta accent. The request is in `test/tts_audition/marv_accent/requests/d-strong-332.json`. `scripts/clear.py` in that folder prepared the reference once. It adds bass and takes out ringing near 3 kHz as before, then lifts the top by 12 dB, lifts the consonants by 10 dB more and cuts the top of the vowels by 18 dB. That contrast is what makes the voice sound close to the microphone. The encoder received `references/prepared/d-strong-332.clear.wav` followed by 0.64 s of silence. The auditions and measurements are in `test/tts_audition/marv_accent/README.md`. The voice before this one is `test/tts_audition/pocket_voices/cleaner_marv/profile/marv-clean.safetensors`, made from `test/tts_audition/pocket_voices/Marv.wav`.

The export used [KevinAHM's English 2026-04 ONNX conversion](https://huggingface.co/KevinAHM/pocket-tts-onnx/tree/58a6d00cf13d239b6748cb0769f35c580a8f606c/onnx/english_2026-04) of [Kyutai Pocket TTS](https://huggingface.co/kyutai/pocket-tts) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The saved voice contains the six layers of attention state and their offsets in Pocket TTS format. For everyday recording, `say` loads this file directly and needs no encoder.

Keep the voice file with the local production backups. To restore a missing copy on this machine, run from the workspace root.

```sh
install -D -m 644 test/tts_audition/marv_accent/profiles/d-strong-332.clear.safetensors tools/pocket-tts/voices/marv.safetensors
cd tools/pocket-tts && sha256sum -c SHA256SUMS
```
