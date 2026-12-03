SWEEP shot=c13 label=c13-smoke candidates=4 workers=4 pass=0/4
GATE two_time best=0.667 (4/6) threshold=0.833 rank1=closer
TIMING total=32.59s render=0.14s cache hits=12 misses=0 (prev total 23.03s cache 12/0)
DET #0 desc_delta=0.000000 ssim=1.0000,1.0000,1.0000 bytes_equal=no ok
FREEZE glb=715e2600b2f7 renderer=55323d0b4204 tol=0.01,0.02,0.02
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/wren-t90/tmp/t90/sweep13 (generated stills only; reference read-only)
CMD tools/video-pass/sweep_shot.py --shot c13 --candidates tmp/t90/c13_cands.json --params tmp/t87/params_t87.json --project tmp/t82/proj --outdir tmp/t90/sweep13 --workers 4 --profile tools/video-pass/profiles/example-bunker.json --glb shorts/kit3d/out/soldier.glb --label c13-smoke
