# Parakeet

NVIDIA's Parakeet TDT 0.6B v3 speech-to-text in int8, using the same server build as Goose dictation. The Corner's `engine/soundstage.py` calls it through `engine/sound.py`.

```
tools/parakeet/hear decoded.wav okay.wav look.wav
```

`hear FILE.wav...` starts a private server on a free local port and sends it each file in turn. It prints one JSON line per file, `{"file": ..., "text": ...}`, then stops the server. It never uses the dictation server on port 5095. On this laptop the server takes about 2.5 s to start, and a 50 s soundtrack takes about 7 s. `hear --version` prints `parakeet v0.12.0 tdt-0.6b-v3 int8`.

| Piece | Source | In git |
|---|---|---|
| `parakeet` | achetronic/parakeet v0.12.0, `parakeet-linux-amd64` | no |
| `onnxruntime-linux-x64-1.25.1/` | ONNX Runtime 1.25.1 for Linux x64 | no |
| `models/asr/int8/` | the int8 models from `ghcr.io/achetronic/parakeet-models-asr-int8` | no |
| `hear`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

These pieces were copied from Goose's install in `/root/.local/share/goose/parakeet-server`, and the layout is the same. `/root/.config/goose/speech-layer/install-parakeet.sh /workspace/tools/parakeet` fetches whatever is missing (about 1.4 GB). `sha256sum -c SHA256SUMS` checks the result.

On a whole soundtrack Parakeet can skip a quiet line. On Part 16 it dropped "We're gonna run outta campus" from the full track. Sent alone, the line came back as "Baby. No, we're not a campus.", close but not exact. Corner also transcribes isolated lines and retries mismatches with silent padding. Use `corner review N --speech` for context and clips. Recognition alone cannot establish pronunciation, emphasis or natural delivery.
