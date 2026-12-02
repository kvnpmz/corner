# t58 — layout correction (alcove up, upper-left white mass): 5 one-shot stills

Scope: the two Root-approved layout corrections only — (1) dark alcove raised to
screen y 0.28–0.60, (2) upper-left white mass added by shortening the tan wall.
Camera solve, pullback 3.0 m, set scale 1.5586, lattice top band and
soldier-only smoothing are unchanged. No threshold changed: ssim 0.812,
edge 0.429, two_time 0.833. No reference frame in any still. No full render.

**Result: gates do not pass. `edge` peaks at 0.276 (needs 0.429); class sums
also miss. See evidence below — the layout correction is applied and verified,
but it does not close the edge band.**

## Recorded stills (one render each)

Command for every row (only the output name changes), from the worktree root:

```
blender -b --factory-startup --python shorts/kit3d/short2p15.py \
    -- --still shorts/kit3d/out/t58/still_2p15_iterN.png
```

| iter | sha256 | ssim | edge | class sums |
|---|---|---|---|---|
| 1 | `ed1288135a0367c58c3241bdca0d25d433097bf7033e9e4d895ed220ea04ffad` | 0.825 | 0.253 | FAIL (white +.065, grey +.014, blue −.074) |
| 2 (final) | `488a6a51cbc9c1e24927d423f4e5b52c14edb857b375da0f6919d5f742ffc9fd` | **0.813 PASS** | 0.276 FAIL | FAIL (tan −.027, white +.025, grey +.014, blue −.014) |
| 3 | `970d81288308fe4f46f234ff8402abc77617c860359fcdf7b9fe44b01df4fa60` | 0.809 | 0.275 | FAIL (tan +.042, grey −.017, blue −.024) |
| 4 | `bb4c64dc093fe97d070da7cef43a92f9558da36b40fd8bcf6792088b9e62414b` | 0.810 | 0.275 | FAIL (white +.022, grey +.014, blue −.017); tan/dark PASS |
| 5 | `d520d0191cd247b1a7432195a3101aff15b7dd48a0351a3525bc357b27f535fc` | 0.808 | 0.275 | FAIL (tan +.020, white +.020, grey −.016, blue −.014) |

Every still is 720×1280, EEVEE, 64 samples, t = 2.15 s (-ss 2.15 into the
reference), and contains no reference pixels.

Class sums per iteration are in `class_sums_iter{1..5}.json`; gates in
`picture_gate_iter{1..5}.json`. The frozen gate was run as:

```
/workspace/venv/bin/python shorts/scripts/picture_gate.py \
  --still shorts/kit3d/out/t58/still_2p15_iterN.png \
  --ref-video /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 --time 2.15 \
  --json shorts/kit3d/out/t58/picture_gate_iterN.json
```

## Layout correction, verified by ray-cast probe (no render)

Probe (`--probe`, 32×20 ownership grid) on the final geometry:

| element | before (t55 iter3) | after (t58) | task target |
|---|---|---|---|
| dark alcove, screen y | 0.375–1.0 | **0.281–0.594** | 0.28–0.60 |
| dark alcove, screen x | 0.00–0.35 | 0.00–0.45 | 0.05–0.25 |
| upper-left white band | absent (tan wall top face) | **white from y 0.156** | y 0.109–0.287 |

The failure mode was found to be the tan wall's **11 m top face**, which the
pitched-down camera sees as a broad tan sheet across the top-left; the white
mass is built as the shortened wall's near end, raised above the tan section.
The x span is wider than requested because the same correction has to keep the
`dark` class sum in band; narrowing x further pushed `dark` out of tolerance.

## Why the edge gate still cannot pass (measured, not argued)

1. **The correction improved placement, not overlap.** Oracle dice (keep only
   render energy that lands on reference-active pixels) moved 0.511 → 0.612, so
   the geometry is now in the right region — but raw dice is 0.276.
2. **Render energy is 1.6× the reference** (7.4 M vs 4.6 M Sobel units), and
   50.4 % of it still falls on pixels the reference treats as flat. Even
   band-wise optimal relocation gives dice 0.676, but that needs per-pixel
   knowledge of the reference — i.e. traced geometry, which is forbidden.
3. **The missing mass is photographic.** Reference band y 0.625–0.750 carries
   34.5 % of its edge energy (textured stair risers, grime, shadow grain); the
   block kit carries 14 %. Warping our stair band into the reference's stair
   band (offline simulation) lifts dice only 0.276 → 0.289.
4. **Smoothing/grain cannot bridge it.** Global σ=1 blur: ssim 0.840,
   edge 0.289. Grain 3–10 DN: edge ≤ 0.287. Dimming top-band contrast 40 %:
   edge 0.279.
5. Class sums are coupled to the correction: the white mass that fixes the
   upper-left band spends the `tan` budget, and every re-balance (floor length,
   wall height, grey floor) shifts the k-means decode non-linearly. Best
   simultaneous profile was iter4 (tan/dark/cobalt PASS, three misses at .014–
   .022).

## GLB attribution

Every still above used `shorts/kit3d/out/soldier.glb`, **sha256
`2846a8427aa0ef36fbf27e1135f94bfe3daa55086416e089458af09ebb8c0c52`
(2,804,072 B)** — the pre-t54 model. t54 has committed on
`agentcraft/wren/t54-soldier-fix-delete` (`fe78b98`) but that branch is **not
merged into main or this worktree**, so no still here can cite the fixed model.
These stills must not be treated as verified against t54's GLB; re-render once
t54 merges.

## Recommendation

The frozen edge 0.429 is a reference-vs-reference value for near-duplicate
temporal neighbours; a block-primitive render cannot reach it without either
(a) procedural surface detail driven by a reference mask (forbidden), or
(b) gating on the shot's 3-sample two-time track rather than one still
(Option C from t55, still the honest instrument for the deliverable).
