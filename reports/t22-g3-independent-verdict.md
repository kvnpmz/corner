# t22 — g3 independent honest verdict (no renders)

**Result: DID NOT MEET — STOP.** Independent re-verification of t21's one final 14-still g3 pass confirms the unmodified frozen evaluator exits **2** (`status: HOLD`, **52** failures), not 0. No PASS is claimed and no g1/7878 history or gate was used as evidence.

## What t22 checked independently

- 14 final PNGs exist in `rebuild3/final/stills/`, all 720x1280, all SHA-256 values matching t21's `SCORES.jsonl`. 2 diagnostic stills exist, matching t19 evidence. Total generated stills = 16 (within freeze). The 14 scoring surrogates and contact-sheet tiles are not generated stills.
- Frozen rebuild2 contract canonical SHA-256 `7997a5eb…62a8cd`; `visual_contract.py check` exit 0, `status OK`, no changed paths. `measure.py` (`2e7dfb2a…f351c`) and `visual_contract.py` (`9f47362c…a5e6be`) match freeze-record hashes. All 64 frozen targets unchanged.
- g3 budget raw SHA-256 `f509f475…6a79` still matches t18's freeze; `sha256sum -c` exit 0. No re-freeze.
- Re-ran the exact t21 commands with unmodified scripts: `run_measure.py score` exit **2** (116.9 s; internal HOLD, 76 failures) and `visual_contract.py evaluate` exit **2** (0.081 s; HOLD, 52 failures). t22 stdout is byte-identical to t21's captured stdout after normalising the absolute worktree root path only.
- Re-decoded all 14 final stills and 14 frozen reference thumbnails; reference thumbnails were comparison only. No content was inferred from filenames.

## Exact scores vs frozen targets

Overall SSIM 0.6624079299788521 ≥ 0.55; overall edge **0.0 < 0.8**; overall actor IoU **0.025692714086643077 < 0.45**; overall chroma **0.792013271865766 < 0.82**; overall thumbnail 1.4437671208055491 ≥ 0.6; per-shot minimum SSIM **0.43482113699096747 < 0.45**; per-shot minimum edge **0.0 < 0.6**; two_time 1.0 ≥ 0.85 but degenerate (all 3 temporal samples of each shot map to the same still).

Per-shot edge agreement is 0 on all 14 shots; actor IoU misses on all 14; SSIM misses on shot 8; thumbnail retention misses on shots 5, 11 and 13. Full verbatim 52-failure list, all 14 per-shot values/minima, PNG/script/stdout SHA-256 values and exit codes are in `rebuild3/score/VERDICT.json`; the human-readable per-shot and decoded-pixel tables are in `rebuild3/VERDICT.md`.

## Root cause remaining

The scene-side SUN/world fix removed the near-void darkness: independent decoded median luminance is now 91.49–114.16 on all 14 stills (was ~13 on 11/14 in g2). The residual miss is structural — overall edge-density ratio 2.5894 is outside the frozen 0.9–1.2 band, actors barely overlap reference boxes, chroma distance 0.20799 exceeds 0.18, and decoded pixels show broad blue/flat fields with misplaced warm/set detail. Fixing this would require another render, forbidden by the frozen one-final-pass budget.

## Stop confirmation

No fourth diagnostic, no extra final pass, no 1212-frame render, no publish/deploy, no threshold/target/gate/profile/budget/contract/script edit, no re-freeze, no old publish change; t7 remains blocked. No push.

Artifacts: `rebuild3/VERDICT.md`, `rebuild3/score/VERDICT.json`, this report.
