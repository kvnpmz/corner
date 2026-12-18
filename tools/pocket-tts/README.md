# Pocket TTS

Kyutai's official standalone Pocket TTS, set up to speak Marv (`jean`) and Gus (`javert`) without a network connection. `engine/sound.py` in The Corner calls it for those two voices. Every other character uses [Phonon](../phonon/README.md).

```
tools/pocket-tts/say jean "Gus, don't look now." out.wav
```

`say VOICE TEXT OUT.wav [SEED]` writes a 24 kHz mono WAV. Pocket TTS has no seed, so the fourth argument is accepted and ignored, and each run gives a slightly different take. `say --version` prints `pocket-tts 3.3.0`.

| Piece | Source | In git |
|---|---|---|
| `bin/pocket-tts`, `bin/LICENSE` | kyutai-labs/pocket-tts release v4.0.1, `pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz`, SHA-256 `9abff0aa138a804e44052952d8c3bdaae247fb267ca8f4b83fe178897d1a0559` | no |
| `model/model.safetensors` | `kyutai/pocket-tts-without-voice-cloning`, `languages/english_2026-04/model.safetensors` at `d29db7978e464fb90cb3359ee0c69a273b9142cc` | no |
| `model/tokenizer.json` | the same repo, `languages/english_2026-04/tokenizer.json` at `00eac05ed3d16bdc3f6b5d598874019c34a89214` | no |
| `voices/jean.safetensors`, `voices/javert.safetensors` | the same repo, `languages/english_2026-04/embeddings/` at `a3055dcb533cf2ec90458008a01e7cef550bae2a` | no |
| `english_2026-04.yaml` | the binary's built-in `english_2026-04` settings, with the model paths pointed here and the comments taken out | yes |
| `say`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

A missing model file can be downloaded again from `https://huggingface.co/kyutai/pocket-tts-without-voice-cloning/resolve/<revision>/<path>`, with the revision and path from the table. `sha256sum -c SHA256SUMS` checks every downloaded file. The settings file holds absolute paths, so moving this folder means editing its two `_path` lines.

On 2026-12-18 this binary matched Part 16's takes of both voices closely. The comparison is in [test/pocket_tts](../../test/pocket_tts/README.md).
