# t86 — c08 via video-pass tool (frozen profile, clean kit-t86 worktree)

Profile: /workspace/tools/video-pass/profiles/example-bunker.json
Frozen: glb=715e2600b2f7 renderer=41eec12413ef thresholds ssim=0.812 edge=0.429 two_time=0.833
All output under this worktree's tmp/. No reference frames copied; stills are generated.
(Attempt 0 hit the pre-fix tool's KeyError: 'out'; Root fixed run_pass.py at 00:22,
and both passes below were run with the fixed tool.)

## Step 1 — --top-k 3  (tmp/c08_top3)

rc=1
c08 two_time=0.500  (3/6 checks; threshold 0.833)

PASS profile=bunker-t84-example passes=1 shots=1 rc=1 blocker=none
GATE two_time=0/1 threshold=0.833 (ssim/edge diagnostics only)
WORST c08 0.500
CMD /workspace/venv/bin/python /workspace/tools/video-pass/run_pass.py --profile /workspace/tools/video-pass/profiles/example-bunker.json --work-root /root/.agentcraft/goose/worktrees/workspace/kit-t86 --shots c08 --top-k 3 --outdir /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top3
FREEZE glb=715e2600b2f7 renderer=41eec12413ef tol=[0.01, 0.02, 0.02]
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top3/p1 (generated stills only, no reference frames copied)

## Step 2 — --top-k 0  (tmp/c08_top0)

rc=1
c08 two_time=0.667  (4/6 checks; threshold 0.833)

PASS profile=bunker-t84-example passes=1 shots=1 rc=1 blocker=none
GATE two_time=0/1 threshold=0.833 (ssim/edge diagnostics only)
WORST c08 0.667
CMD /workspace/venv/bin/python /workspace/tools/video-pass/run_pass.py --profile /workspace/tools/video-pass/profiles/example-bunker.json --work-root /root/.agentcraft/goose/worktrees/workspace/kit-t86 --shots c08 --top-k 0 --outdir /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top0
FREEZE glb=715e2600b2f7 renderer=41eec12413ef tol=[0.01, 0.02, 0.02]
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top0/p1 (generated stills only, no reference frames copied)

## Outcome

c08 remains short after both passes (0.500 -> 0.667, gate needs >= 0.833), so the run
stopped as instructed: two runs only, thresholds/profile untouched, no full render, no
publish, no hand-tuning beyond the tool's output.
