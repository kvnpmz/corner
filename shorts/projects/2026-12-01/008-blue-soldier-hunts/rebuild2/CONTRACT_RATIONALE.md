# rebuild2 — t12 frozen g2 visual contract + budget rationale (pre-still, no renders)

Scope: NEW port-7882 continuation only. This task freezes the acceptance contract and the
render/critic budget **before any still**. It does not re-litigate g1's frozen v3 contract, does
not edit `measure.py`, gates/thresholds/profiles, t5 camera/layout files, renderer hashes or
publish outputs, and renders nothing. Camera re-solve is t11 (Juniper); bounded stills/review are
t13 (Kit).

## t8-informed root cause (why a new contract is necessary, not a lower bar)

t8's build-only audit (`rebuild/camera/AUDIT.md`) found, for all 14 t5 shots,
`dot(solver_forward_from_shots_json_quaternion, actual_Blender_camera_forward) = -1.0`:
`look_scene.py` wrote a +Z-forward Euler basis into a Blender camera that looks along local −Z.
8/14 shots had zero set vertices in frame; the other 6 had only 10–130 (shots 2/9 had 744/1076
in-frame vertices but still read near-void: shot 2 mean `[8.4,10.1,12.6]`, shot 9 `[22.1,22.4,23.8]`,
edge 0.0). Lights (SUN 3.45, AREA 72/55), non-black procedural materials and 323 set objects were
present and enabled, so the failure is camera pose + primitive/procedural set read, not a missing
scene. g1's measured stills were `overall_ssim 0.2179`, `overall_edge 0.0`, `overall_actor_iou 0.0`,
`per_shot_min_ssim 0.1321`, `per_shot_min_edge 0.0`, `two_time 1.0` (degenerate), HOLD.

Remedy path owned by other tasks: real PolyFork geometry (t9 manifest IDs
`world-war-ii-ba2289`, `concrete-pillbox-ea855a`, `sanctuary-stair-run-0a2120`,
`ammo-crate-ee3ec0`, with per-GLB SHA-256), corrected `to_track_quat('-Z','Y')` camera write and
per-shot staging re-solve (t11), then bounded stills and honest verdict (t13).

## Frozen numeric targets

`targets_g2.json` is copied byte-for-byte in content from the frozen g1 v3 `targets` object
(64 explicit numeric keys). No value was lowered or otherwise changed:

| key | value |
|---|---|
| `overall_ssim` | 0.55 |
| `overall_edge` | 0.8 |
| `per_shot_min_ssim` | 0.45 |
| `per_shot_min_edge` | 0.6 |
| `two_time` | 0.85 |
| `overall_actor_iou` | 0.45 |
| `overall_chroma` | 0.82 |
| `overall_thumbnail` | 0.6 |
| 14 x `shot_NN_ssim_min`, `shot_NN_actor_iou_min`, `shot_NN_thumbnail_min` | v3 per-shot ladder, 0.45–0.48 / 0.45–0.47 / 0.60–0.63 |
| 14 x `shot_NN_edge_agreement_min` | 0.6 |

These are explicit numbers in a NEW contract at a NEW path; g1 v3, `measure.py` and the gate
files remain untouched. `visual_contract.py evaluate` compares these unmodified metrics.

## Frozen render/critic budget (`visual_budget.json`)

- max look/still render passes: **3**
- max generated stills per pass: **14**; max total generated stills: **42**
- max vision/critic review rounds: **2**
- max contact sheets: **3**
- max seconds per command / render chunk / build audit: **330**
- full-film frames allowed: **0**; no publish; generated frames only; no copied/extracted reference pixels
- no re-freeze or threshold/budget/contract edit after the first still
- stop on HOLD with exact scores/SHAs/exit codes; never render 1212 frames of a failing film

Budget SHA-256 is embedded in the contract `note`, so changing the budget without re-freezing the
contract is detectable; `visual_budget.json.sha256` is its standalone sidecar.

## Freeze verification (commands run before any still)

Commands were run from the worktree root with Python 3 stdlib only. Exact stdout/exit codes are
in `freeze_record.json`; the pointer/summary is `CONTRACT_CURRENT.txt`.

- `visual_contract.py init --out .../rebuild2/visual_contract.json --targets .../targets_g2.json
  --preflight .../preflight_g2.json --handoff HANDOFF_BUNKER_REBUILD.md --note <budget+SHA record>`
  → exit **0**, status FROZEN, contract SHA-256
  `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd`, 4 frozen tool hashes,
  7 frozen do-not-edit file hashes. Writes limited to the contract and its sidecar.
- `visual_contract.py check --contract .../rebuild2/visual_contract.json` → exit **0**, status OK,
  `changed_paths=[]`, `missing_paths=[]`, `not_present_at_freeze=[]`, `checked_paths=11`.
- `visual_budget.json` raw-file SHA-256
  `16482e1e741a36e669d368ef5765ab71880f43ec2d497ba8261f589fb73b96af` (`sha256sum -c` OK from
  the `rebuild2` directory); this SHA is embedded in the frozen contract `note`. The contract
  sidecar uses the canonical compact-JSON digest (no trailing newline) required by
  `visual_contract.py`, and was independently recomputed to match.
- `targets_g2.json` SHA-256 `b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1`;
  `preflight_g2.json` SHA-256 `5e06dfa26bffc5a35a900f5cc5b0dc8b228c7b12acd3d5a3448b4b35bef30392`.

No render, still, `bpy.ops.render`, film frame or publish occurred in this task; all commands were
build-only/read-only and far below 330 s.
