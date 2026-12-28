# Pocket TTS

Kyutai's official standalone Pocket TTS, set up to speak Marv (`marv`) and Gus (`javert`) without a network connection. `engine/sound.py` in The Corner calls it for those two voices. Every other character uses [Phonon](../phonon/README.md).

```
tools/pocket-tts/say marv "Gus, don't look now." out.wav
```

`say VOICE TEXT OUT.wav [SEED]` writes a 24 kHz mono WAV. Pocket TTS has no seed, so the fourth argument is accepted and ignored, and each run gives a slightly different take. `say --version` prints `pocket-tts 3.3.0`.

| Piece | Source | In git |
|---|---|---|
| `bin/pocket-tts`, `bin/LICENSE` | kyutai-labs/pocket-tts release v4.0.1, `pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz`, SHA-256 `9abff0aa138a804e44052952d8c3bdaae247fb267ca8f4b83fe178897d1a0559` | no |
| `model/model.safetensors` | `kyutai/pocket-tts-without-voice-cloning`, `languages/english_2026-04/model.safetensors` at `d29db7978e464fb90cb3359ee0c69a273b9142cc` | no |
| `model/tokenizer.json` | the same repo, `languages/english_2026-04/tokenizer.json` at `00eac05ed3d16bdc3f6b5d598874019c34a89214` | no |
| `voices/jean.safetensors`, `voices/javert.safetensors` | the same repo, `languages/english_2026-04/embeddings/` at `a3055dcb533cf2ec90458008a01e7cef550bae2a` | no |
| `voices/marv.safetensors` | Cleaner Marv profile, backed up as `test/tts_audition/pocket_voices/cleaner_marv/profile/marv-clean.safetensors` | no |
| `english_2026-04.yaml` | the binary's built-in `english_2026-04` settings, with the model paths pointed here and the comments taken out | yes |
| `say`, `marv.py`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

A missing model file can be downloaded again from `https://huggingface.co/kyutai/pocket-tts-without-voice-cloning/resolve/<revision>/<path>`, with the revision and path from the table. `sha256sum -c SHA256SUMS` checks the installed files. The settings file holds absolute paths, so moving this folder means editing its two `_path` lines.

## Marv

New films use `marv` for M. Use `say marv` to hear the same delivery that Corner records. The voice file supplies the cleaner tone. The launcher runs `marv.py` once to tighten the timing before Corner caches the WAV. Keep `jean` and all earlier cached takes for older films.

Marv's timing uses the workspace Python environment, Corner's silence detection and FFmpeg. It counts words in the delivery text, treating contractions and hyphenated words as single words. It targets 5.5 words per second with a 7% maximum speed increase. FFmpeg's `atempo` preserves pitch. Quick reads pass through unchanged. Adjusted reads get the audition's 300 ms of silence on either side, which Corner trims before scheduling. Gus bypasses this step. If the profile or pacing changes again, update Marv's revision in `sound.takekey` so existing takes stay separate.

The source is `test/tts_audition/pocket_voices/Marv.wav`, a 7.68 s synthetic voice designed from text with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2). The original request is in `test/tts_audition/voice_design/marv/originals/Marv.json`. The cleaner reference has more bass, less ringing near 3 kHz and a 7.5% increase in tempo. That preparation happened once. The encoder received `cleaner_marv/profile/reference.wav` followed by 0.64 s of silence. The original WAV and first profile remain in `test/tts_audition/pocket_voices/`.

The export used [KevinAHM's English 2026-04 ONNX conversion](https://huggingface.co/KevinAHM/pocket-tts-onnx/tree/58a6d00cf13d239b6748cb0769f35c580a8f606c/onnx/english_2026-04) of [Kyutai Pocket TTS](https://huggingface.co/kyutai/pocket-tts) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The saved voice contains the six layers of attention state and their offsets in Pocket TTS format. For everyday recording, `say` loads this file directly and needs no encoder.

Keep the voice file with the local production backups. To restore a missing copy on this machine, run from the workspace root.

```sh
install -D -m 644 test/tts_audition/pocket_voices/cleaner_marv/profile/marv-clean.safetensors tools/pocket-tts/voices/marv.safetensors
cd tools/pocket-tts && sha256sum -c SHA256SUMS
```
