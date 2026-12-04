# g3 T1 freeze evidence — NEW rebuild3 visual budget before any render

Port **7882 only**. Worktree `/root/.agentcraft/bunker-rebuild/worktrees/workspace/wren-t18`, branch `agentcraft/wren/t18-g3-t1-freeze-new`. No render, no still, no `bpy.ops.render` call was made in this task.

## Gates (both exit 0 before any still)

1. Frozen contract check — command:

   ```sh
   python3 shorts/scripts/visual_contract.py check --contract shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/visual_contract.json
   ```

   stdout (exact, one line):

   ```json
   {"changed_paths":[],"checked_paths":11,"contract":"/root/.agentcraft/bunker-rebuild/worktrees/workspace/wren-t18/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/visual_contract.json","contract_sha256":"7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd","missing_paths":[],"not_present_at_freeze":[],"ok":true,"status":"OK","writes":[]}
   ```

   **exit code 0**, `status=OK`, `changed_paths=[]`, `writes=[]`, `checked_paths=11`.

2. NEW g3 budget sidecar check — command (from worktree root):

   ```sh
   sha256sum -c shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/visual_budget.json.sha256
   ```

   stdout (exact): `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/visual_budget.json: OK`

   **exit code 0**. Sidecar content (exact): `f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79  shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/visual_budget.json`

## Exact SHA-256 values

| Item | SHA-256 |
| --- | --- |
| `rebuild3/visual_budget.json` (raw file, 6041 bytes) | `f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79` |
| `rebuild3/visual_budget.json.sha256` (144 bytes) | `29186a5522d666336fee3118c8fc1db9ae901adc72e82b54e639a63017b3b287` |
| Frozen `rebuild2/visual_contract.json` canonical digest (compact sorted JSON) | `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd` |
| Frozen `rebuild2/visual_contract.json` raw file bytes incl. trailing newline | `741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef` |
| `rebuild2/visual_contract.json.sha256` | `243c9fdf4c4adce83a2152f29daf0c85a6444cff9bd96656214921e1cf28c48d` |
| `rebuild2/visual_budget.json` | `16482e1e741a36e669d368ef5765ab71880f43ec2d497ba8261f589fb73b96af` |
| `rebuild2/visual_budget.json.sha256` | `3dc40b45c8dfb8d3240c93c9b624d7eddd212596de4d72812f458ad13a8e42e9` |
| `rebuild2/targets_g2.json` | `b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1` |
| `rebuild2/preflight_g2.json` | `5e06dfa26bffc5a35a900f5cc5b0dc8b228c7b12acd3d5a3448b4b35bef30392` |
| `rebuild/metrics/measure.py` | `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c` |
| `shorts/scripts/visual_contract.py` | `9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be` |
| `shorts/scripts/blender_render.py` | `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` |
| `shorts/scripts/rebuild_preflight.py` | `02cf2c896490b5029aa78335e3d43e15afc2ff0ad2837ebda127a28a7918285b` |

### Raw 741b… vs canonical 7997… newline design

`visual_contract.py` hashes the JSON after loading and re-serialising it with sorted keys and compact separators, giving canonical digest `7997a5eb…62a8cd` (the value stored in the legacy sidecar and verified by `visual_contract.py check`). The file as stored on disk has a trailing newline and hashes to `741b2056…1f91ef` under `sha256sum`. Consequently, running `sha256sum -c` on the legacy `rebuild2/visual_contract.json.sha256` from inside `rebuild2/` prints `visual_contract.json: FAILED` / `visual_budget.json: OK` with **exit code 1 by design**; that is not the gate and does not indicate a frozen-file edit.

## Frozen files byte-identical

Before freeze, `git status --porcelain` was empty. After freeze, the only change is the new untracked `rebuild3/` directory. `git diff --exit-code HEAD -- rebuild2 … measure.py visual_contract.py blender_render.py rebuild_preflight.py publish` returned **exit code 0**. No frozen contract, target, budget, gate, profile, tool hash, publish output or t7 blocked state was edited.

## No still existed at freeze

`rebuild3/` did not exist before this task; it was created only to hold freeze evidence. Scan `find rebuild3 -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.exr' \) | wc -l` returned **0 before and after** budget freeze. Generated still count at freeze: **0**. No full-film frames, diagnostic stills, final-pass stills or contact sheets were produced by t18.

## Budget limits asserted (parsed from `visual_budget.json`, `json.tool` exit 0)

`max_diagnostic_stills=2`, `max_final_passes=1`, `final_pass_stills=14`, `still_resolution=[720,1280]`, `full_film_frames_allowed=0`, `max_seconds_per_command=330`, `max_contact_sheets=3`, `vision_review_rounds=2`, `generated_frames_only=true`, `copied_or_extracted_reference_frames_as_render_inputs=false`, `frozen_before_first_still=true`, `no_refreeze_after_first_still=true`, `port=7882`, schema/name both marked g3, contract path points at frozen `rebuild2/visual_contract.json`. Assertion script exit code **0**. Full stop rules and required evidence are in the budget.

## Exit-code reference

- `visual_contract.py`: `0` OK/PASS, `2` HOLD/targets not met, `3` bad args/invalid targets, `4` checksum mismatch or frozen path changed, `1` internal error.
- `sha256sum -c`: `0` all checksums match, `1` mismatch/unreadable.
- g3 stop rule: if frozen numeric targets still miss after the ONE final pass, report `did-not-meet` and STOP — no 4th diagnostic, no extra final pass, no 1212-frame render, no publish/deploy, no re-freeze and no threshold/budget/contract edits.
