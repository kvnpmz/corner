# Nano

Cohere's Transcribe 2.0 Nano speech-to-text, pinned and offline. The Corner lets it write down every take and every line of the finished movie, and takes the moment each word starts from the same answer. `engine/sound.py` in the Corner calls it.

```
tools/nano/hear line.wav other.wav
```

`hear FILE.wav...` prints one JSON line per file, such as `{"file": "line.wav", "text": "Hey, Gus.", "words": [["Hey,", 0.24], ["Gus.", 0.61]]}`. The number is the second at which the word starts, counted from the beginning of the file. `hear --chip` loads the model and names the chip it is on. `hear --version` prints `cohere-transcribe-2.0-nano q8_0, transcribe.cpp 0.6.0`. It runs with the project's Python, `/workspace/venv/bin/python3`, which supplies numpy and scipy.

## Graphics chip or processor

**Nano runs on the graphics chip and never moves to the processor by itself.** If the chip or its driver is missing, `hear` stops with an error. The program that runs the model can be talked into a software driver, which is the processor under another name, and then still reports "vulkan, gpu". So `hear` drops the outside settings that do this (`GGML_*` and `TRANSCRIBE_*`) and checks the chip after loading.

Only `hear --backend cpu` chooses the processor. The Corner passes on `transcribe_backend` from [corner.toml](../corner/corner.toml), which is `"vulkan"` for the graphics chip or `"cpu"`. `corner doctor` loads the model and names the chip it is really on.

Measured on a cool laptop on 29 December 2026, start-up included:

| Twenty takes, 30 s of speech | Waiting | Processor time | Memory |
|---|---|---|---|
| graphics chip | 3.7 s | 1.5 s | 0.25 GB |
| processor | 3.3 s | 24 s | 0.77 GB |

One small step of the model always runs on the processor. The two chips write different words now and then, 8 times in 2,445 answers, so the Corner never uses the saved answer of one for the other.

## What to expect

The comparison with Parakeet in `test/parakeet_vs_cohere/README.md` has the numbers. Nano writes most numbers as words, and the Corner knows that "nine times" is "9 times". It turns a bare "K." into "Okay". A word that begins with a soft "th" or "f" can be placed about three frames late. Recognition alone cannot judge pronunciation, emphasis or delivery.

| Piece | Source | In git |
|---|---|---|
| `model/` | `cohere-transcribe-2.0-nano-Q8_0.gguf` from `handy-computer/cohere-transcribe-2.0-nano-gguf` at `e964315c3683c5c767418452ccce0819f455ac11` (Apache 2.0) | no |
| `vendor/` | `transcribe-cpp` and `transcribe-cpp-native` 0.6.0 from PyPI (MIT) | no |
| `hear`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

A missing model can be downloaded again from `https://huggingface.co/<repo>/resolve/<revision>/<file>` (528 MB). `uv pip install --no-deps --target vendor transcribe-cpp==0.6.0 transcribe-cpp-native==0.6.0` reinstalls `vendor/`, and `sha256sum -c SHA256SUMS` checks everything.

Parakeet did this job until 29 December 2026 and is uninstalled. To go back, restore `tools/parakeet` from commit `2a03b35`, install its programs as its guide says and undo that commit.
