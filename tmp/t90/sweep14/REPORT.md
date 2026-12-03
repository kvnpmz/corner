SWEEP shot=c14 label=c14-smoke candidates=3 workers=4 pass=0/3
GATE two_time best=0.500 (3/6) threshold=0.833 rank1=closer
TIMING total=53.92s render=31.32s cache hits=0 misses=9
DET #0 desc_delta=0.000000 ssim=1.0000,1.0000,1.0000 bytes_equal=no ok
FREEZE glb=715e2600b2f7 renderer=55323d0b4204 tol=0.01,0.02,0.02
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/wren-t90/tmp/t90/sweep14 (generated stills only; reference read-only)
CMD tools/video-pass/sweep_shot.py --shot c14 --candidates tmp/t90/c14_cands.json --params tmp/t87/params_t87.json --project tmp/t82/proj --outdir tmp/t90/sweep14 --workers 4 --profile tools/video-pass/profiles/example-bunker.json --glb shorts/kit3d/out/soldier.glb --label c14-smoke
