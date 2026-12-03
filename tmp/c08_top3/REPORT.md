PASS profile=bunker-t84-example passes=1 shots=1 rc=1 blocker=none
GATE two_time=0/1 threshold=0.833 (ssim/edge diagnostics only)
WORST c08 0.500
CMD /workspace/tools/video-pass/run_pass.py --profile /workspace/tools/video-pass/profiles/example-bunker.json --work-root /root/.agentcraft/goose/worktrees/workspace/kit-t86 --shots c08 --top-k 3 --outdir /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top3
FREEZE glb=715e2600b2f7 renderer=41eec12413ef tol=[0.01, 0.02, 0.02]
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t86/tmp/c08_top3/p1 (generated stills only, no reference frames copied)
