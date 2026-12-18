# Hand contact · Part 16 study

**Proposed.** Part 15 measured feet, basin, spout, sensor and desk clearances. Its [review](../../../out/part15/verification/review-notes.txt) left some finger contacts unmeasured. Can explicit surface measurements catch a floating grip or a finger passing through a prop while preserving the gesture?

## Inspect the control

From the project directory, list twelve frames and the existing pages without rendering.

```sh
corner review 15 --contacts --events experiments/part16/hand-contact/part15-events.json --dry-run
```

The [event list](part15-events.json) uses [acting keys](../../../part15/acting.py) and the [board](../../../part15/board.py). Use them to review the motion. No defect has been established at these frames.

| Action | Inclusive frame samples | What to check |
|---|---|---|
| [Opening](../../../out/part15/candidate/sequence-urgent.jpg) | 0, 29, 39 | Finger near ear, lift and silhouette before the cut |
| [First sweep](../../../out/part15/candidate/sequence-faucet.jpg) and [second sweep](../../../out/part15/candidate/sequence-again.jpg) | 1068, 1094, 1116 | Hand passes under the tap. Measure clearance here, since the hand should stay off the surface. |
| [Reach](../../../out/part15/candidate/sequence-gus.jpg) and [hold](../../../out/part15/candidate/sequence-ask.jpg) | 1472, 1484, 1494, 1549, 1592, 1619 | Approach, cut continuity, sustained contact, lean and release |

## Test when the Part 16 board exists

1. Choose a visible grip or touch already motivated by the script. If there is none, defer this study. Identify an unaffected gesture and the active shot's approach, hold and release frames.
2. Use actual posed surface points in metres. Record the allowable separation from the prop scale and screen size before tuning the pose. For a hold, measure maximum separation every frame. For a pass, measure minimum signed clearance. Record the worst frame of each.
3. Use the [existing constraint API](../../../../../../tools/video_check.md) in `part16/preflight.py`. Supply `c.contact` for intended contact and `c.clearance` for separation. Include external geometry in `inputs()`. Test a deliberately offset pose in isolation and confirm the rule detects it.
4. Change only the relevant hand target or curl. Retain both checks, hashes and identical camera views in `out/part16/verification/hand-contact/`. Accept only if the intended contact stays within the preset tolerance, the clearance test passes, both views read in motion and the control gesture is unchanged.

**Decision pending.** No Part 16 scene, tolerance, render or improvement is claimed.
