# Bounded renderer spike report

Contract (explicit v3 path from CONTRACT_CURRENT.txt) check exit code: 0 (see spike/visual_contract_check.json).
Contract: `rebuild/visual_contract.v3.json`, file SHA-256 `da399e8334ed5382074560ca0ed5ba27ee5ee3b0805d57eff808e28b31761ece`, helper canonical hash `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`.
First Cycles attempt failed before any frame (`TypeError: enum "OIDN" not found in ('OPENIMAGEDENOISE')`, Blender 5.0); fixed to `OPENIMAGEDENOISE` and re-ran `--only CYCLES`, so total frames remained exactly 10.
Spike frames: 10 (5 views x 2 engines), 720x1280. No look stills.

| engine | view | frame | s | peak RSS KB | PNG mean | PNG std | exit |
|---|---|---|---:|---:|---:|---:|---:|
| BLENDER_EEVEE | stairs_closeup | 1 | 1.78 | 601224 | 0.574684 | 0.041567 | 0 |
| BLENDER_EEVEE | courtyard | 2 | 1.388 | 612112 | 0.543666 | 0.000827 | 0 |
| BLENDER_EEVEE | roof | 3 | 1.452 | 612112 | 0.780751 | 0.146798 | 0 |
| BLENDER_EEVEE | doorway | 4 | 1.337 | 612112 | 0.629984 | 0.059723 | 0 |
| BLENDER_EEVEE | actor | 5 | 1.346 | 612112 | 0.601007 | 0.058538 | 0 |
| CYCLES | stairs_closeup | 1 | 23.537 | 1098172 | 0.616005 | 0.036256 | 0 |
| CYCLES | courtyard | 2 | 29.793 | 1098556 | 0.500161 | 0.000539 | 0 |
| CYCLES | roof | 3 | 20.036 | 1098556 | 0.787261 | 0.145212 | 0 |
| CYCLES | doorway | 4 | 23.568 | 1098556 | 0.652487 | 0.051395 | 0 |
| CYCLES | actor | 5 | 26.953 | 1098556 | 0.631191 | 0.047621 | 0 |

Chosen engine: **BLENDER_EEVEE**. EEVEE headless completed all 5 views at 1.461 s/frame vs Cycles CPU/OIDN 24.777 s/frame (17.0x faster); both engine commands exited 0 and produced 720x1280 PNGs. Cycles CPU would need ~5005 s even at 6 workers versus ~295 s for EEVEE, so EEVEE is the bounded choice. EEVEE headless was usable; no error text to report.
Full 1212-frame estimate (**PROVISIONAL**, measured on the code-generated spike scene, NOT the real t4 bunker set; t4 must re-measure and update renderer.json): {"workers_4_s": 442.6, "workers_5_s": 354.0, "workers_6_s": 295.0, "measured_seconds_per_frame": 1.461, "frames": 1212}
engine command exit codes: {'CYCLES': 0, 'BLENDER_EEVEE': 0}
spike_report.json sha256: 95a226c49175ce87bec50f4f412bb2055c6388bde370f9790535cccc8f037e4c
