# g3 T6 — independent honest VERDICT: DID NOT MEET — STOP

**Verdict: DID NOT MEET — STOP.** The unmodified frozen evaluator did **not** exit 0: `visual_contract.py evaluate` exits **2** with status `HOLD` and **52** frozen-target failures. `measure.py score` also exits **2** (its internal verdict is `HOLD`, 76 internal failures). This is a new, independent g3 judgement from committed generated-frame evidence; no g1/7878 history, gate or verdict was reused. No PASS is claimed.

t22 made **no renders**: it re-decoded the 14 committed 720x1280 PNGs from `rebuild3/final/stills/`, recomputed their SHA-256 values, re-ran the unmodified measure/evaluate commands, and compared decoded pixels against the frozen reference thumbnails (comparison only, never render inputs).

## Frozen-state verification (all independent)

| item | observed | expected | result |
|---|---|---|---|
| `rebuild2/visual_contract.json` canonical SHA-256 | `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd` | same | MATCH |
| raw contract file SHA-256 (trailing newline by design) | `741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef` | freeze record | MATCH |
| `visual_contract.py check` | exit **0**, status `OK`, `changed_paths: []`, checked_paths 11 | exit 0 | MATCH |
| 64 frozen numeric targets / `targets_g2.json` SHA | `b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1` | freeze record | MATCH |
| `rebuild3/visual_budget.json` raw SHA-256 | `f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79` | t18 freeze | MATCH — no re-freeze |
| `sha256sum -c rebuild3/visual_budget.json.sha256` | exit **0**, `...visual_budget.json: OK` | exit 0 | MATCH |
| `rebuild/metrics/measure.py` | `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c` | freeze record | MATCH |
| `shorts/scripts/visual_contract.py` | `9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be` | freeze record | MATCH |
| `shorts/scripts/blender_render.py` | `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` | freeze record | MATCH |
| `shorts/scripts/rebuild_preflight.py` | `02cf2c896490b5029aa78335e3d43e15afc2ff0ad2837ebda127a28a7918285b` | freeze record | MATCH |
| `rebuild2/look/run_measure.py` wrapper | `10ff9d0fc837067195dd0e9641e07ad3ccec105460bbd83527cdf2922adc7e01` | unchanged wrapper | MATCH |
| measure contract `rebuild/visual_contract.v3.json` | `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`; its 64 targets equal the frozen rebuild2 targets | unchanged | MATCH |

The wrapper only mirrors the CLI `--contract` into the frozen measure module's report-display global; it loads `rebuild/metrics/measure.py` from the frozen path and changes no metric, band, target or threshold.

## Still inventory

- `rebuild3/final/stills/`: **14** PNGs, all probed **720x1280**; all 14 SHA-256 values match t21's `score/SCORES.jsonl`.
- `rebuild3/diagnostics/stills/`: **2** PNGs (`f_00521.png` `43ec2217f2a6781861cf25fb1d0d6b6713cb482fbfc67d433f73152e6c931621`, `f_00708.png` `902ae23a587d93434cfb0913e70b2c50098c77c429d10853d6c0e34aedfcf38b`), both matching t19's `diagnostic_pixels.json`.
- **Total generated stills = 16** (2 diagnostic + 14 final), within the frozen ≤16 budget. The 14 1080x1920 `final/score_inputs/` PNGs are frozen-`resize_rgb` scoring surrogates, not renders; contact-sheet tiles/sheets are not generated stills.
- Three contact sheets exist (`final/sheets/overview_14_generated.jpg`, `compare_a.jpg`, `compare_b.jpg`), within the cap of 3.

## Exact scores and stdout/exit codes

| metric | measured | frozen target | result |
|---|---:|---:|---|
| `overall_ssim` | 0.6624079299788521 | 0.55 | PASS |
| `overall_edge` | 0.0 | 0.8 | FAIL |
| `overall_actor_iou` | 0.025692714086643077 | 0.45 | FAIL |
| `overall_chroma` | 0.792013271865766 | 0.82 | FAIL |
| `overall_thumbnail` | 1.4437671208055491 | 0.6 | PASS |
| `per_shot_min_ssim` | 0.43482113699096747 | 0.45 | FAIL |
| `per_shot_min_edge` | 0.0 | 0.6 | FAIL |
| `two_time` | 1.0 | 0.85 | nominal PASS only |

`two_time` is **degenerate**, not real temporal evidence: the score manifest maps all three temporal samples of each shot to the same generated still. Source values: mean SSIM 0.6624079299788521; overall edge-density ratio 2.5893860012961514 (frozen band 0.9–1.2, hence clamped `overall_edge=0`); actor IoU mean 0.025692714086643077; chroma histogram distance 0.20798672813423408 (frozen max 0.18); thumbnail retention 1.4437671208055491; two-time SSIM 1.0.

- `measure.py score` (t21 command, re-run unchanged): exit **2** in t21 and **2** in t22 (116.942 s, <330 s). Captured stdout `rebuild3/final/evidence/measure_score_g3_final_stdout.txt` SHA-256 `e3e60f3503bfe360d631262a944964cdc0be1add88195e483ad77c82a9fb430b`; t22 raw stdout SHA-256 `160e131f60d78d61b4e9bba32c15d13b3ed1176f8900149367c7954a94f19929`. The raw strings differ only in embedded absolute worktree paths (`kit-t21` vs `wren-t22`); after root normalisation the t22 stdout is **identical** to the captured stdout, including all metrics, 76 failures and `measure_sha256`.
- `visual_contract.py evaluate` (t21 command, re-run unchanged): exit **2** in t21 and **2** in t22 (0.081 s). Captured stdout `rebuild3/final/evidence/contract_evaluate_g3_stdout.txt` SHA-256 `0806e82c8a01e13366b358be5bb5db2e4a1925793bfa0f31f2f98b47784dd0fd`; t22 raw stdout SHA-256 `7cd970688b0737f71bef4f852b118bddd470b2e44ff773b930c52b0112db2f5c`. After root normalisation it is **identical** to the captured stdout: `status: HOLD`, 52 failures.
- `visual_contract.py check` t22 stdout SHA-256 `99303358a2e5c3500e45508ebe0a3f0b73f291a1f6109f527a82013e46e29599`; budget `sha256sum -c` t22 stdout SHA-256 `91e2435aa5aa8bcd44ae002e6d926e4ec6e84381859cb2838750419eefaa1b0a`. Complete commands, exit codes, stdout paths/hashes and all 52 exact failure strings are in `rebuild3/score/VERDICT.json`.

## Honest per-shot table — measured vs frozen per-shot minimum

Values are the evaluator's per-shot minima from the unmodified measure/evaluate output (min over the 3 manifest samples); `F` marks a miss. Full PNG SHA-256 values are in `score/VERDICT.json`.

| shot | frame | PNG SHA-256 (full in JSON) | ssim ≥ min | edge ≥ min | actor_iou ≥ min | thumbnail ≥ min |
|---:|---:|---|---|---|---|---|
| 1 | 6 | `999eec044133…` | 0.6167182320492458 ≥ 0.47 P | 0.0 < 0.6 **F** | 0.0 < 0.46 **F** | 0.7889958734525447 ≥ 0.62 P |
| 2 | 130 | `145c8e3cd79d…` | 0.8200880309353257 ≥ 0.45 P | 0.0 < 0.6 **F** | 0.0 < 0.45 **F** | 2.6798679867986794 ≥ 0.6 P |
| 3 | 174 | `a5713ac17fd6…` | 0.49928242819056423 ≥ 0.47 P | 0.0 < 0.6 **F** | 0.11000842956023656 < 0.46 **F** | 1.378352023403218 ≥ 0.62 P |
| 4 | 230 | `a5b674778065…` | 0.7348650991513838 ≥ 0.48 P | 0.0 < 0.6 **F** | 0.0 < 0.47 **F** | 0.6669453734671126 ≥ 0.63 P |
| 5 | 293 | `3e82e1091d17…` | 0.7075208439559751 ≥ 0.47 P | 0.0 < 0.6 **F** | 0.0 < 0.47 **F** | 0.2753157782059516 < 0.62 **F** |
| 6 | 362 | `c674e127b1d4…` | 0.620900435352275 ≥ 0.46 P | 0.0 < 0.6 **F** | 0.0 < 0.45 **F** | 1.061655126937026 ≥ 0.61 P |
| 7 | 521 | `b2ad4bb79ed9…` | 0.6050383246197503 ≥ 0.45 P | 0.0 < 0.6 **F** | 0.0 < 0.45 **F** | 1.2332398674483815 ≥ 0.6 P |
| 8 | 708 | `1662a3c305a6…` | 0.43482113699096747 < 0.46 **F** | 0.0 < 0.6 **F** | 0.0 < 0.46 **F** | 2.6316631130063968 ≥ 0.61 P |
| 9 | 762 | `6bbd1cc0410b…` | 0.6066130415275047 ≥ 0.45 P | 0.0 < 0.6 **F** | 0.0 < 0.45 **F** | 0.8614343707713126 ≥ 0.6 P |
| 10 | 803 | `9d8eb6439eba…` | 0.6400048184841388 ≥ 0.46 P | 0.0 < 0.6 **F** | 0.0 < 0.46 **F** | 0.7555774278215224 ≥ 0.61 P |
| 11 | 882 | `86b4081b4432…` | 0.6643530748274236 ≥ 0.46 P | 0.0 < 0.6 **F** | 0.0 < 0.46 **F** | 0.5459682677678765 < 0.61 **F** |
| 12 | 1013 | `aa882872cfcf…` | 0.564505638777867 ≥ 0.46 P | 0.0 < 0.6 **F** | 0.004314405915028153 < 0.46 **F** | 0.9708659835242113 ≥ 0.62 P |
| 13 | 1104 | `e75b1056f84f…` | 0.7236063537036119 ≥ 0.45 P | 0.0 < 0.6 **F** | 0.0 < 0.45 **F** | 0.5778245192307692 < 0.6 **F** |
| 14 | 1161 | `f6cae0034d91…` | 0.47787723677984745 ≥ 0.47 P | 0.0 < 0.6 **F** | 0.0 < 0.47 **F** | 2.056083881980005 ≥ 0.62 P |

## Independent decoded-pixel vision review (no filename claims)

All 14 generated PNGs and 14 frozen reference thumbnails were re-decoded with `ffmpeg -pix_fmt rgb24`. Y = 0.299R+0.587G+0.114B; detail = mean |neighbouring Y difference| plus strong-edge fraction (>12); actor-like blue/warm and low-saturation mid-luminance set fractions are measured from decoded colour masks; modal fraction measures flatness. Reference thumbnails were used for comparison only.

| shot | gen median Y | gen detail (grad / strong-edge) | actor/set visibility (blue / warm / gray-set / modal) | reference median Y / grad / strong-edge | vision read |
|---:|---:|---:|---:|---:|---|
| 1 | 114.16 | 2.556 / 0.0221 | 0.685 / 0.061 / 0.115 / 0.278 | 117.38 / 6.447 / 0.053 | lit but broad blue field; far less set detail than reference |
| 2 | 114.16 | 1.779 / 0.0131 | 0.873 / 0.018 / 0.053 / 0.356 | 119.16 / 3.853 / 0.017 | nearly uniform blue; warm actor/set colours absent; high thumbnail retention is not structure match |
| 3 | 91.49 | 3.180 / 0.0362 | 0.537 / 0.106 / 0.312 / 0.159 | 120.93 / 5.738 / 0.040 | actor/set visible, darker and differently staged than reference |
| 4 | 114.16 | 1.872 / 0.0123 | 0.755 / 0.036 / 0.185 / 0.297 | 122.93 / 5.908 / 0.051 | blue-dominant, thin detail |
| 5 | 114.16 | 1.267 / 0.0063 | 0.849 / 0.002 / 0.144 / 0.338 | 129.93 / 7.186 / 0.066 | flattest generated frame; little warm/actor read, explains low thumbnail retention |
| 6 | 114.16 | 2.645 / 0.0253 | 0.754 / 0.051 / 0.104 / 0.311 | 78.38 / 5.297 / 0.039 | lit but blue-heavy; reference is darker with more structure |
| 7 | 114.16 | 3.408 / 0.0324 | 0.613 / 0.117 / 0.117 / 0.244 | 105.31 / 6.013 / 0.048 | visible warm/blue split; reduced detail vs reference |
| 8 | 114.07 | 5.750 / 0.0634 | 0.074 / 0.470 / 0.448 / 0.009 | 107.54 / 7.452 / 0.067 | lit and detailed, but warm/set layout and actor placement not the reference's; worst SSIM |
| 9 | 114.16 | 2.529 / 0.0223 | 0.737 / 0.059 / 0.098 / 0.290 | 105.47 / 6.915 / 0.061 | blue-heavy with low edge density relative to reference |
| 10 | 114.16 | 1.797 / 0.0121 | 0.739 / 0.019 / 0.225 / 0.297 | 130.59 / 8.079 / 0.077 | set partially visible but too little detail |
| 11 | 114.16 | 2.064 / 0.0163 | 0.818 / 0.035 / 0.093 / 0.336 | 130.29 / 8.516 / 0.080 | flat blue field; low thumbnail retention |
| 12 | 114.16 | 3.066 / 0.0283 | 0.548 / 0.096 / 0.225 / 0.220 | 84.19 / 8.671 / 0.080 | visible structure, but actor boxes barely overlap reference |
| 13 | 113.86 | 1.460 / 0.0087 | 0.617 / 0.098 / 0.299 / 0.252 | 107.48 / 6.616 / 0.059 | lit but sparse/flat; misses thumbnail minimum |
| 14 | 96.22 | 4.742 / 0.0539 | 0.234 / 0.284 / 0.422 / 0.014 | 119.97 / 7.460 / 0.064 | detailed but wrong colour/actor distribution; edge ratio far above band |

Conclusion: the g2 near-world-colour void (median luminance ~13 in 11/14 shots) is gone — all 14 decoded medians are 91.49–114.16 and show visible blue/warm/set regions. The remaining miss is structural/staging: generated frames are mostly broad blue fields with lower or misplaced detail and misplaced actor-like colours relative to reference thumbnails.

## Exact shortfall list (52 evaluator failures)

`overall_actor_iou` 0.025692714086643077 < 0.45; `overall_chroma` 0.792013271865766 < 0.82; `overall_edge` 0.0 < 0.8; `per_shot_min_edge` 0.0 < 0.6; `per_shot_min_ssim` 0.43482113699096747 < 0.45 (shot 8).

Per-shot edge agreement is 0.0 < 0.6 on **all 14** shots. Actor IoU misses on **all 14** (shots 1,2,4–11,13,14 = 0.0; shot 3 = 0.11000842956023656 < 0.46; shot 12 = 0.004314405915028153 < 0.46). SSIM misses on shot 8 (0.43482113699096747 < 0.46). Thumbnail retention misses on shot 5 (0.2753157782059516 < 0.62), shot 11 (0.5459682677678765 < 0.61) and shot 13 (0.5778245192307692 < 0.6). The machine JSON contains all 52 verbatim failure strings, including the 14 duplicated `per_shot_min_edge` findings.

## Root cause remaining after the fixes

The scene-side SUN/world correction (inverted sun rays identified in the build-only audit) removed the darkness symptom: decoded medians rose to 91.49–114.16. It did not make the frames match the frozen reference structure. Overall edge-density ratio is 2.5893860012961514, far outside the frozen 0.9–1.2 band (and every shot has samples outside its 0.78–1.3 band), so unmodified `measure.py` correctly clamps edge agreement to 0. Actor IoU is essentially zero (13/14 shots exactly 0), chroma distance 0.20798672813423408 exceeds the 0.18 ceiling, shot 8 min SSIM is 0.43482113699096747, and three shots miss thumbnail retention. Decoded pixels show broad blue/flat fields and actor-like colours in the wrong places. Further scene-side fixes would require another render, which the frozen one-final-pass budget forbids. This is a real residual miss, not a threshold or evidence artefact.

## STOP rule confirmation

The frozen targets still fail, so **STOP**. Explicit confirmations: **no fourth diagnostic still** (exactly 2 diagnostics); **no extra final pass** (exactly one 14-still pass); **no 1212-frame/full-film render**; **no publish/deploy** and no old publish output changed; **no threshold, target, gate, profile, budget, contract or script edit** and no re-freeze after the first still; **t7 remains blocked**; **no g1/7878 history or gate** was used as evidence; **no copied/extracted reference frame** was used as a render input. Tracked files were clean before these new verdict/report files were added. No push.

## Artifacts

- This verdict: `rebuild3/VERDICT.md`; machine JSON: `rebuild3/score/VERDICT.json`; short report: `reports/t22-g3-independent-verdict.md`.
- Generated final stills: `rebuild3/final/stills/` (14 PNGs, full SHA-256 values in machine JSON and `score/SCORES.jsonl`).
- Scoring surrogates: `rebuild3/final/score_inputs/`; manifest: `rebuild3/final/score_manifest_g3.json`.
- Captured stdout/exit evidence: `rebuild3/final/evidence/measure_score_g3_final_stdout.txt`, `rebuild3/final/evidence/contract_evaluate_g3_stdout.txt`, `rebuild3/final/evidence/pre_still_verification_t21.json`.
