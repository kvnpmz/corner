# t16 — t13 CORRECTED pass 3: DID NOT MEET — STOP

## Root exception (verbatim)

> Root-approved corrected t13 pass (d557/d559). This is the ONE-TIME ROOT EXCEPTION: exactly ONE corrected 720x1280 still pass (pass 3 of 3) plus ONE third decoded-pixel vision-review round (round 3; normal cap 2). Record the exception verbatim in VERDICT.md and evidence.
>
> STOP after this pass + review: no further passes, no 1212-frame render, no publish. If targets still miss, did-not-meet stands.

Recorded in `rebuild2/look/evidence/root_exception.json` (SHA-256 `934046e3fd13e076147b549b68e3b5ab59fffcfe0e7c83a07e9e8270836b66b2`). This is the one-time exception: pass 3 of 3 stills and review round 3 (normal cap 2). No fourth pass, no film render, no publish.

## Honest verdict

**DID NOT MEET.** The corrected 720x1280 stills are real generated Blender 5.0 renders from the t10 real PolyFork set, t11 corrected cameras and t12 staging, but the frozen g2 numeric targets are still missed. `measure.py score` exits **2**, `visual_contract.py evaluate` returns **`HOLD`/exit 2**. Per the frozen stop rules: STOP. t7 stays blocked; nothing is published.

## What was corrected

- Invalid pass-2 stills/evidence were preserved intact (not deleted) at `rebuild2/look/invalid_pass02/`: 90 files, manifest `rebuild2/look/invalid_pass02_manifest.json` (SHA-256 `509d0c02fc27e09140360458c76a1da1aecfc2e6c526eeaebf0863fcd62e0350`), marked `INVALID / SUPERSEDED` in `rebuild2/look/INVALID_PASS02.md`. Those artifacts are evidence only and were never used as render inputs.
- Corrected pass-3 set: exactly 14 unique PNGs, **720x1280 (9:16)**, at `rebuild2/look/stills_corrected/f_*.png`. The reference video is **1080x1920 (9:16)**. The earlier 1440x1440 claim is false and is not repeated here except as the reason pass 2 was invalidated.
- Inputs are unchanged: `camera/shots2.json` SHA-256 `3e2a09ec42c15bc449a49a84c990182f013e3b6ef9418a47e2fac043e52030b8`, `camera/staging2.json` SHA-256 `1c26f0b4a2b4e72cd2d91d2d7fbf5082f80c9c710536952e211d6b8f5c72b335`, `assets/polyfork_manifest.json` SHA-256 `92b899cbf4de6cdcca8ead9b74a5f35d9f39b49287df4ca4e92ca5a1384812e1`. All 14 camera dot(solved, actual) in [0.999999858, 1.000000149], i.e. the t8 180-degree -Z inversion is fixed.
- No frozen file was edited: `visual_budget.json` SHA-256 `16482e1e741a36e669d368ef5765ab71880f43ec2d497ba8261f589fb73b96af`, frozen contract canonical SHA-256 `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd` (raw-file SHA-256 `741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef` differs only by the trailing newline, as the t12 freeze record documents), `targets_g2.json` SHA-256 `b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1`, unmodified `rebuild/metrics/measure.py` SHA-256 `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c`, frozen v3 contract SHA-256 `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`.

## Commands, evidence and exact exit codes

| step | command (bounded) | child exit | seconds | evidence SHA-256 |
|---|---|---:|---:|---|
| freeze verification | `python3 shorts/scripts/visual_contract.py check --contract rebuild2/visual_contract.json` | 0 | 0.628 | `0260a59e453295aa6b0b891f59c40374cc1c0b9794f22878c39bf6f901662cef` |
| render pass 3, shots 1-7 | `/usr/sbin/blender -b --factory-startup --python rebuild2/look/render_stills.py -- --render-pass 3 --shots 1-7 ... --max-seconds 285` | 0 | 98.578 | `395151d98ef571850ce2fbf2c3c0c9c53aee02cccd0bf7c603052d2eea42c3a5` |
| render pass 3, shots 8-14 | same, `--shots 8-14` | 0 | 39.805 | `42bfd50eca3cdf14e617bf6c68ea4b3cc0106c5a58a5250e2631aea1f49ff6e6` |
| review round 3 + contact sheets | `python3 rebuild2/look/review_stills.py` (final run) | 0 | 12.314 | `36d3cbbb682c4e4fff55520a15036b6bfe1ca15dac123e13a3a4273ad94a3d4f` |
| scoring-input size adaptation | `python3 rebuild2/look/prepare_score_inputs.py` | 0 | 15.278 | `c7d01aaa546d40adf0e5927d728c7b3d19b6c46c40c51756628f4a11b668d2cb` |
| frozen score | `python3 rebuild2/look/run_measure.py score --contract rebuild/visual_contract.v3.json --manifest rebuild2/look/score_manifest_v3_scaled.json` | 2 (HOLD) | 97.17 | `eac26aeca7a8ebb6c42bbe9115202eef2ea2bc60f7001736be7b996e18184589` |
| frozen evaluate | `python3 shorts/scripts/visual_contract.py evaluate --contract rebuild2/visual_contract.json --metrics rebuild2/look/evidence/evaluate_metrics_corrected.json` | 2 (HOLD) | 0.261 | `ebea48e710c14aaeb78c571b89fb41e408ed3ffdb4f0dad336b266e676f3cb19` |

Every final command completed under the frozen 330 s cap; the longest was 97.17 s. `run_measure.py` loads the unmodified frozen `measure.py` bytes and only injects its stale `--contract` display global (same as g1). Report: `rebuild2/look/evidence/measure_report_corrected.json` SHA-256 `eb3d21e36634a4c215c0b2748ed43a477ca191308450f2c50e7850e1fe36191f`; flat metrics: `rebuild2/look/evidence/evaluate_metrics_corrected.json` SHA-256 `f4e178ff3b0401dcce40359ae1cfbaee1aba448343e5cb0c424b7951225c15ae`; evaluator result: `rebuild2/look/evidence/contract_evaluate_result_corrected.json` SHA-256 `f9b8b4d9860b300e3bbf8d7163da534e704a1ef0945fefa1052c3226b6c94fbe`. Scorer failures: 85; evaluator failures: 86.

Scoring disclosure: the frozen scorer decodes generated images at the reference resolution and cannot accept 720x1280 bytes. The scorer's own unmodified `resize_rgb()` (centre-aligned bilinear) was applied in `prepare_score_inputs.py` to create 1080x1920 scoring-only PNGs under `rebuild2/look/evidence/score_inputs/`. No reference pixel entered the renderer, the review classifier or those surrogates; no copied or extracted reference frame was used as a render input. The v3 contract was supplied to the scorer only to reproduce the frozen 14-mid-frame sample/reference definition; acceptance was evaluated against the NEW `rebuild2/visual_contract.json`. Reference: `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`, SHA-256 `25da3f136ba5ccfd60414f03da43babdee8ac78124259ff3d94ea07f315f332b`, 1080x1920. `two_time=1.0` is degenerate (one still per shot reused for the adjacent sample) and is not motion proof.

Non-final failed attempts (retained, not hidden): the first review run exited **1** because it read only the shots 1-7 checkpoint (`rebuild2/look/evidence/review_round3.json`, SHA-256 `7677fd8b34b855c59dcf23e7daa4a7f211a4798fd11a29866ff72d9b2ea86c19`); the first score attempt exited **3** because 720x1280 bytes do not satisfy the frozen decoder's 1080x1920 byte count (`rebuild2/look/evidence/measure_score_corrected.json`, SHA-256 `59b874bbc29e1a4be435938ecbe3b9fd30d25638cc65d9ba339ef3569923b6a7`). Two evaluator capture attempts stalled under the wrapper before producing evidence; the final bounded capture used `rebuild2/look/capture_eval.py` and returned exit 2 from the evaluator. None of these attempts edited a frozen file or produced an extra still pass.

## Corrected stills and per-shot evidence

| shot | frame | PNG (720x1280) | SHA-256 | camera dot | landmark RMS px | median lum | actors seen | set seen | SSIM | edge | actor IoU |
|---:|---:|---|---|---:|---:|---:|:---:|:---:|---:|---:|---:|
| 1 | 6 | `stills_corrected/f_00006.png` | `ef468d6d37b04de3eb59f37d648555a1c4a0c594bf96168ed7c025105bc36156` | 0.999999886 | 6.774 | 13.00 | False | False | 0.181637 | 0.000 | 0.000000 |
| 2 | 130 | `stills_corrected/f_00130.png` | `6659163a4f38a1b69ced21154b4d9ad56c38b5e64b15f7d25e044c4bc3050fdf` | 0.999999925 | 6.591 | 13.00 | False | False | 0.204349 | 0.000 | 0.000000 |
| 3 | 174 | `stills_corrected/f_00174.png` | `f820dafc7485a25f53856efb264478bd0d7ecdb87509dbe8274544c7e7927201` | 1.000000011 | 0.802 | 13.00 | True | False | 0.157060 | 0.000 | 0.021456 |
| 4 | 230 | `stills_corrected/f_00230.png` | `e149094555bbc5d2a4ec78d2fab49e4adecd2f9aa225aa068552a2a174dd7d0c` | 0.999999976 | 7.904 | 13.00 | None | True | 0.286091 | 0.000 | 0.000000 |
| 5 | 293 | `stills_corrected/f_00293.png` | `40264d1cb7f4fc78b0058cdb18945d4619c934493f0a4fa47de032ca57e69cd8` | 1.000000000 | 9.611 | 13.00 | False | False | 0.226997 | 0.000 | 0.000000 |
| 6 | 362 | `stills_corrected/f_00362.png` | `1b62bf93b85f299e70a8415ccabe8d6c63f1692cbd96318b8617ec4114fd826a` | 1.000000015 | 3.765 | 13.00 | True | False | 0.312364 | 0.000 | 0.000000 |
| 7 | 521 | `stills_corrected/f_00521.png` | `14e125793ddef72c562884be1bafc3dc42440ddcc89c94c66b0daf017f795c74` | 0.999999915 | 5.792 | 13.00 | False | False | 0.172355 | 0.000 | 0.000000 |
| 8 | 708 | `stills_corrected/f_00708.png` | `67ccbf396b33d3a00404aa3537cd4453f32ebacb21f64aa2470945cc12f706fa` | 1.000000015 | 6.523 | 36.18 | True | True | 0.355082 | 0.000 | 0.000000 |
| 9 | 762 | `stills_corrected/f_00762.png` | `d42ce1a0b153dd410e37fb1ba0331870dcbaeb78961f2a71d53f6c3ac4470be7` | 0.999999858 | 1.219 | 13.00 | True | False | 0.195399 | 0.000 | 0.000000 |
| 10 | 803 | `stills_corrected/f_00803.png` | `19bee43015e8517c278450eb0842fedc83bfce6c46082e4f6861ee4750c58d3c` | 0.999999870 | 4.546 | 13.00 | True | False | 0.203989 | 0.000 | 0.000000 |
| 11 | 882 | `stills_corrected/f_00882.png` | `428df901a4ba92abac1f198a5526f128a7b359c5d65e7a878ce978a043415d0a` | 1.000000048 | 22.923 | 13.00 | False | False | 0.175943 | 0.000 | 0.000000 |
| 12 | 1013 | `stills_corrected/f_01013.png` | `55b267f11def2a2cfed38b3a891a0187688c0b670f4e1eb8dc00f1cf37b4efd9` | 1.000000026 | 4.825 | 13.00 | False | False | 0.155104 | 0.000 | 0.000000 |
| 13 | 1104 | `stills_corrected/f_01104.png` | `878755762fcb49ef90e0ee710660e775afd343553a1e53740802c3db1b988f38` | 1.000000149 | 1.180 | 13.00 | True | True | 0.332819 | 0.000 | 0.000000 |
| 14 | 1161 | `stills_corrected/f_01161.png` | `0d998f84861519478c8da1a66317040592fc0e707b7c73f861ef5bfef660a42c` | 1.000000015 | 2.260 | 27.17 | True | True | 0.275948 | 0.000 | 0.000000 |

## Round-3 decoded-pixel vision review

`rebuild2/look/review_round_3.json` (SHA-256 `f37555e991e05248788a074dc0b844c3c4a244dab8ec729967aa4b49b351e49e`) contains all 14 per-shot decoded-PNG observations (ffmpeg rawvideo rgb24, ASCII luminance thumbnails, colour counts) — not a claim from filenames. Per-shot sheets `rebuild2/look/sheets_corrected/shot_01.jpg` … `shot_14.jpg` and `rebuild2/look/sheets_corrected/overview.jpg` (15 sheets total) place a generated still beside a reference thumbnail for comparison only.

| shot | mean RGB | lum p10/p50/p90 | actors seen | set seen | concrete | sun/shadow |
|---:|---|---|:---:|:---:|:---:|:---:|
| 1 | [12.7, 15.81, 18.68] | [1.16, 13.0, 14.05] | False | False | False | False |
| 2 | [9.72, 14.57, 19.45] | [10.19, 13.0, 13.89] | False | False | False | False |
| 3 | [13.22, 15.26, 17.88] | [3.23, 13.0, 28.95] | True | False | False | True |
| 4 | [20.61, 23.12, 23.56] | [12.89, 13.0, 64.92] | None | True | False | True |
| 5 | [16.4, 20.07, 22.58] | [12.89, 13.0, 60.74] | False | False | False | True |
| 6 | [18.51, 20.35, 22.1] | [12.89, 13.0, 44.05] | True | False | False | True |
| 7 | [12.44, 15.01, 17.32] | [0.7, 13.0, 14.0] | False | False | False | False |
| 8 | [45.21, 37.57, 27.52] | [13.0, 36.18, 68.84] | True | True | True | True |
| 9 | [10.64, 14.32, 17.94] | [1.16, 13.0, 13.89] | True | False | False | False |
| 10 | [18.58, 21.02, 22.14] | [3.89, 13.0, 64.92] | True | False | False | True |
| 11 | [10.36, 14.73, 19.13] | [3.7, 13.0, 13.89] | False | False | False | False |
| 12 | [10.92, 13.7, 15.8] | [0.7, 13.0, 13.89] | False | False | False | False |
| 13 | [29.67, 28.98, 25.38] | [5.77, 13.0, 87.65] | True | True | False | True |
| 14 | [35.82, 30.78, 25.06] | [4.93, 27.17, 62.96] | True | True | False | True |

The review finds most frames very dark (median luminance 13 in 11/14 shots), with clear set/light reads only in shots 4, 8, 13 and 14 and actor-colour reads in only 6/14 shots. This corroborates the SSIM/edge/IoU miss rather than excusing it.

## Measured vs frozen targets

| metric | measured | target | result |
|---|---:|---:|:---:|
| `overall_ssim` | 0.258292 | 0.550 | FAIL |
| `overall_edge` | 0.000000 | 0.800 | FAIL |
| `overall_actor_iou` | 0.003231 | 0.450 | FAIL |
| `overall_chroma` | 0.880442 | 0.820 | PASS |
| `overall_thumbnail` | 0.570270 | 0.600 | FAIL |
| `per_shot_min_ssim` | 0.155104 | 0.450 | FAIL |
| `per_shot_min_edge` | 0.000000 | 0.600 | FAIL |
| `two_time` | 1.000000 | 0.850 | PASS |

Scorer internal verdict `pass=False` with 85 failures; evaluator `result=HOLD`, `status=HOLD`, `ok=false`, 86 failures. Per-shot SSIM/edge/IoU thresholds all fail. Chroma and the degenerate two_time value meet their numbers but do not change the verdict.

## Final state

One corrected still pass and one exception review round are complete. No fourth pass, no 1212-frame render, no publish, no threshold/budget/contract/renderer-hash edit. **DID NOT MEET — STOP**; t7 remains blocked.
