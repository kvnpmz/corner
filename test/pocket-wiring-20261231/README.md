# GIA Pocket TTS integration check

This disposable project used three lines with two alternatives per line. The final worker uses pockettts.cpp 0faec46 with the English April 2026 F32 model, `GGML_VULKAN=ON` and `GGML_CPU=OFF`. The active device was Vulkan0 on the Intel Iris Xe. New readings use the approved Closer Marv profile and Gus (`javert`). See [the launcher setup](../../tools/pocket-tts/README.md#gia-auditions-on-vulkan).

| GIA audition | Workers used | New takes | Reused | Nano requests | Elapsed |
|---|---:|---:|---:|---:|---:|
| [Initial run](logs/gpu-first.json) | 3 | 6 | 0 | 6 | 5.84 s |
| [Unchanged](logs/gpu-cached.json) | 0 | 0 | 6 | 0 | 0.41 s |
| [Changed one alternate tag](logs/gpu-updated.json) | 1 | 1 | 5 | 1 | 2.67 s |

These are individual command timings including GIA and local transcription. No picture was rendering in the test project. They do not establish an optimal worker count or predict total film time.

- [Audition choices](studio/gpu/films/33/out/checks/night/options.json) list the six separate audio hashes. [Audition clips](studio/gpu/films/33/out/checks/night/) remain available for listening. Nano transcribed one “ink” as “Inc.” and the other as “Ink.”
- All six [GPU-only recordings](studio/gpu/library/vo/cache/) matched the original three-worker Vulkan run and its [single-worker replay](serial/) byte for byte. Standalone `say` output for both active voices matched the original benchmark WAVs at seed 7919.
- With only a software Vulkan driver, [the changed read failed](logs/gpu-missing.json). The six previous recordings and options stayed intact. Restoring access to the GPU produced just the changed read. The standalone launcher also refused Jean, missing drivers and software Vulkan.
- The [Release build](logs/final-build.log) and [35 focused tests](logs/gpu-verification.log) passed. The [doctor report](logs/gpu-doctor.json) identifies the Pocket and Nano devices. The disposable project has no Git repository.

Generated clips and logs stay local. Large intermediate compiler outputs and temporary runtime copies are disposable.
