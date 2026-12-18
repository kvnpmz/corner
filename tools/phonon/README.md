# Phonon

Gradium's Phonon 31M English text-to-speech, pinned and offline. The Corner uses it for every character except Marv and Gus, who use [Pocket TTS](../pocket-tts/README.md).

```
tools/phonon/say Harper "You know I can hear you, right?" out.wav 7
```

`say VOICE TEXT OUT.wav [SEED]` writes a 24 kHz mono WAV with the q8_0 weights. The seed fixes the delivery, and `engine/sound.py` derives it from each take's cache key. `say --list` lists the voices and `say --version` prints `ptts 0.9.0`. It runs with the project's Python, `/workspace/venv/bin/python3`, which supplies numpy.

| Piece | Source | In git |
|---|---|---|
| `vendor/` | `ptts` 0.9.0 from PyPI (MIT or Apache-2.0), the same wheel `uvx ptts` used in `test/phonon_tts/` | no |
| `model/` | `gradium/phonon-31m-en` at `92741c5b07d085ff840e26fea8ce43110b87852f`: `config.json`, `model.q8.gguf`, `tokenizer.json` and `default-voice.safetensors` (Apache 2.0) | no |
| `voices/` | the 42 English voices of `gradium/phonon-voices` at `48cc4f312168a83651a71485b58640f09ad4bc36`, with their lines of `voices.jsonl` unchanged | no |
| `say`, `README.md`, `SHA256SUMS` | written for this workspace | yes |

A missing file can be downloaded again from `https://huggingface.co/<repo>/resolve/<revision>/<path>`. `uv pip install --no-deps --target vendor ptts==0.9.0` reinstalls `vendor/`, and `sha256sum -c SHA256SUMS` checks everything.

## Voices

Pass the name to `say`.

- American women: Brooklyn, Delia, Everly, Hadley, Harper, Juniper, Marlowe, Zoey
- American men: Easton, Micah, Miles, Preston, Russell, Sterling, Trevor
- British women: Bryony, Elodie-Rose, Freya, Imogen, Lottie, Maeve, Pippa, Tilly
- British men: Alfie, Edwin, Hugh, Reuben, Spencer, Teddy, Toby
- Character voices: Azgorath, Captain Silas Blackwater, Fairy Godmother, Fennick the Young Elf, Grub the Ogre, Master Aldric, Morwenna of the Deep, Old Mortlake, Sir Bramwell, The Snow Queen, The Thing Under the Stairs, Vyrmathrax the Ancient

`voices/voices.jsonl` describes each one. Listening samples are in [test/phonon_tts](../../test/phonon_tts/README.md). Spell out shell commands and similar text in full, because Phonon misreads them.
