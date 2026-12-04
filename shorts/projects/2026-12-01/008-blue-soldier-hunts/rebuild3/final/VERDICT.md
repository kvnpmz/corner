# g3 T5 VERDICT — DID-NOT-MEET (STOP)

Exactly ONE final pass of 14 generated 720x1280 stills was rendered via `rebuild3/scene/render_g3.py` in two resumable chunks of the SAME checkpoint (shots 1-7, 8-14; wrapper repaired before the first successful still; failed starts produced zero PNGs). No second pass, no extra diagnostic, no full-film render, no publish, no frozen-file edit.

Frozen targets are unchanged. Overall SSIM improved from g2 0.2582919190879844 to 0.6624079299788521 (target 0.55), but overall edge agreement remains 0.0 (target 0.8), actor IoU 0.025692714086643077 (target 0.45) and per-shot minimum SSIM 0.43482113699096747 (target 0.45). Evaluate status: HOLD.

## Evidence

- measure.py score (unmodified via run_measure.py) exit 2, stdout SHA-256 e3e60f3503bfe360d631262a944964cdc0be1add88195e483ad77c82a9fb430b.
- visual_contract.py evaluate exit 2, stdout SHA-256 0806e82c8a01e13366b358be5bb5db2e4a1925793bfa0f31f2f98b47784dd0fd.
- evaluate failures: 52.
- contract canonical SHA-256: 7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd.
- measure.py SHA-256: 2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c.
- budget raw SHA-256 f509f475…6a79 verified unchanged before first still.
- gate: 14/14 pass; contract check exit 0; see `rebuild3/final/evidence/pre_still_verification_t21.json`.

## Outputs

- `rebuild3/final/stills/` — 14 PNGs with SHA-256 in `SCORES.jsonl`.
- `rebuild3/final/score_inputs/` — 14 scoring-only 1080x1920 surrogates (unmodified frozen `measure.resize_rgb`).
- `rebuild3/final/SCORES.jsonl`, `SCORES.md`, `VISION_REVIEW.md`.
- contact sheets (3): `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/final/sheets/overview_14_generated.jpg`, `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/final/sheets/compare_a.jpg`, `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/final/sheets/compare_b.jpg`.

Stop rule: targets still fail, so STOP. No fourth diagnostic, no extra final pass, no 1212-frame render, no publish.

Canonical copies: scores/evidence/reports in `rebuild3/score/`, generated PNGs in `rebuild3/final/stills/`, scoring surrogates in `rebuild3/final/score_inputs/`. Duplicates under `rebuild3/final/` are read-only copies.
